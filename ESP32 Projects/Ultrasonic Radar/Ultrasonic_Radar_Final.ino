#include <SPI.h>
#include <Adafruit_GFX.h>
#include <Adafruit_ST7789.h>
#include <ESP32Servo.h>
#include <math.h>

// ============================================================
// ULTRASONIC RADAR - ESP32 WROOM + HC-SR04 + ST7789 + SERVO
// ============================================================
// Wiring is unchanged from the previous working setup.
// This sketch uses a room-background map, median-of-3 ranging,
// adjacent-angle clustering, and one persistent tracked marker.

// ---------------------------- PINS ---------------------------
constexpr int TFT_CS_PIN   = -1;
constexpr int TFT_DC_PIN   = 21;
constexpr int TFT_RST_PIN  = 22;
constexpr int TFT_SCLK_PIN = 18;
constexpr int TFT_MOSI_PIN = 23;

constexpr int TRIG_PIN  = 5;
constexpr int ECHO_PIN  = 27;   // Must remain behind the 1k/2k divider.
constexpr int SERVO_PIN = 25;

// ------------------------- SCAN SETTINGS ---------------------
constexpr int MIN_ANGLE = 15;
constexpr int MAX_ANGLE = 165;
constexpr int ANGLE_STEP = 10;
constexpr int NUM_BINS = ((MAX_ANGLE - MIN_ANGLE) / ANGLE_STEP) + 1;

constexpr int MAX_RANGE_CM = 300;
constexpr int MIN_RANGE_CM = 2;
constexpr int PINGS_PER_READING = 3;
constexpr uint32_t PING_INTERVAL_MS = 65; // HC-SR04 guidance: >60 ms.
constexpr uint32_t ECHO_TIMEOUT_US = (MAX_RANGE_CM * 58UL) + 1000UL;
constexpr uint32_t SERVO_SETTLE_MS = 35;

// A nearer return must be this much closer than the calibrated room
// background. A single-bin contact needs a larger difference.
constexpr float DETECT_DELTA_CM = 10.0f;
constexpr float SINGLE_BIN_DELTA_CM = 22.0f;

// --------------------------- DISPLAY ------------------------
constexpr int SCREEN_W = 240;
constexpr int SCREEN_H = 240;
constexpr int RADAR_TOP = 75;
constexpr int RADAR_H = SCREEN_H - RADAR_TOP;
constexpr int RADAR_CX = 120;
constexpr int RADAR_CY = 140;  // Local canvas coordinates.
constexpr int RADAR_R = 120;

// RGB565 palette: restrained green-on-black with one red contact.
constexpr uint16_t C_BLACK      = 0x0000;
constexpr uint16_t C_WHITE      = 0xFFFF;
constexpr uint16_t C_GREEN      = 0x07E0;
constexpr uint16_t C_BRIGHT     = 0x5FE0;
constexpr uint16_t C_DARK_GREEN = 0x0320;
constexpr uint16_t C_DIM_GREEN  = 0x0240;
constexpr uint16_t C_GREY       = 0x7BEF;
constexpr uint16_t C_RED        = 0xF800;

Adafruit_ST7789 tft(TFT_CS_PIN, TFT_DC_PIN, TFT_RST_PIN);
Servo radarServo;
GFXcanvas16 radarCanvas(SCREEN_W, RADAR_H);

// ------------------------- SCAN DATA -------------------------
float backgroundCm[NUM_BINS];
float measuredCm[NUM_BINS];
float deltaCm[NUM_BINS];
bool contactBin[NUM_BINS];

int scanAngle = MIN_ANGLE;
int scanDirection = 1;
uint32_t lastPingMs = 0;

// Only one contact is retained on-screen. It is replaced only after
// a valid contact cluster is found on a later sweep.
bool targetValid = false;
float targetAngle = 90.0f;
float targetDistanceCm = 0.0f;
uint32_t targetUpdatedAtMs = 0;

struct ContactCluster {
  float angle;
  float distanceCm;
  float averageDeltaCm;
  int points;
};

// ============================================================
// LOW-LEVEL DISTANCE MEASUREMENT
// ============================================================

float readOneDistanceCm() {
  // Enforce a >60 ms start-to-start measurement interval.
  if (lastPingMs != 0) {
    while ((uint32_t)(millis() - lastPingMs) < PING_INTERVAL_MS) {
      delay(1);
    }
  }

  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(3);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);

  lastPingMs = millis();
  unsigned long echoUs = pulseIn(ECHO_PIN, HIGH, ECHO_TIMEOUT_US);

  if (echoUs == 0) {
    return -1.0f;
  }

  // HC-SR04 conversion: approximately echo microseconds / 58 = cm.
  float distance = (float)echoUs / 58.0f;
  if (distance < MIN_RANGE_CM || distance > MAX_RANGE_CM) {
    return -1.0f;
  }

  return distance;
}

float readFilteredDistanceCm() {
  float samples[PINGS_PER_READING];
  int validCount = 0;

  for (int i = 0; i < PINGS_PER_READING; i++) {
    float value = readOneDistanceCm();
    if (value > 0.0f) {
      samples[validCount++] = value;
    }
  }

  // Require at least two usable echoes; one isolated echo is too weak
  // to trust for a contact decision.
  if (validCount < 2) {
    return -1.0f;
  }

  // Sort the two or three valid samples.
  for (int i = 0; i < validCount - 1; i++) {
    for (int j = i + 1; j < validCount; j++) {
      if (samples[j] < samples[i]) {
        float temporary = samples[i];
        samples[i] = samples[j];
        samples[j] = temporary;
      }
    }
  }

  if (validCount == 2) {
    return (samples[0] + samples[1]) * 0.5f;
  }

  return samples[1]; // Median of three.
}

// ============================================================
// START-UP BACKGROUND CALIBRATION
// ============================================================

void drawCalibrationScreen(int completed, const char* message) {
  tft.fillScreen(C_BLACK);
  tft.setTextColor(C_GREEN);
  tft.setTextSize(2);
  tft.setCursor(8, 12);
  tft.print("ULTRASONIC RADAR");

  tft.drawFastHLine(8, 38, 224, C_DARK_GREEN);
  tft.setTextSize(1);
  tft.setTextColor(C_WHITE);
  tft.setCursor(8, 54);
  tft.print(message);

  tft.setTextColor(C_GREY);
  tft.setCursor(8, 78);
  tft.print("Keep the scan area clear.");
  tft.setCursor(8, 93);
  tft.print("Mapping stationary surroundings...");

  tft.drawRect(8, 120, 224, 12, C_DARK_GREEN);
  int barWidth = (completed * 220) / NUM_BINS;
  if (barWidth > 0) {
    tft.fillRect(10, 122, barWidth, 8, C_GREEN);
  }

  tft.setTextColor(C_GREEN);
  tft.setCursor(8, 145);
  tft.print(completed);
  tft.print(" / ");
  tft.print(NUM_BINS);
  tft.print(" angles");
}

void calibrateRoomBackground() {
  drawCalibrationScreen(0, "CALIBRATING");

  for (int i = 0; i < NUM_BINS; i++) {
    int angle = MIN_ANGLE + (i * ANGLE_STEP);
    radarServo.write(angle);
    delay(SERVO_SETTLE_MS + 35);

    backgroundCm[i] = readFilteredDistanceCm();
    measuredCm[i] = -1.0f;
    deltaCm[i] = 0.0f;
    contactBin[i] = false;

    drawCalibrationScreen(i + 1, "CALIBRATING");
  }

  radarServo.write(MIN_ANGLE);
  delay(300);
}

// ============================================================
// POLAR COORDINATES AND RADAR GRAPHICS
// ============================================================

void polarToScreen(float angleDegrees, float distanceCm, int &x, int &y) {
  float clampedDistance = distanceCm;
  if (clampedDistance < 0.0f) clampedDistance = 0.0f;
  if (clampedDistance > MAX_RANGE_CM) clampedDistance = MAX_RANGE_CM;

  float radius = (clampedDistance / (float)MAX_RANGE_CM) * RADAR_R;
  float radians = angleDegrees * PI / 180.0f;

  // Servo 15 degrees is left; 90 is forward; 165 is right.
  x = RADAR_CX - (int)lroundf(cosf(radians) * radius);
  y = RADAR_CY - (int)lroundf(sinf(radians) * radius);
}

void drawSemicircle(int radius, uint16_t colour) {
  for (int degree = 0; degree < 180; degree += 2) {
    float a1 = degree * PI / 180.0f;
    float a2 = (degree + 2) * PI / 180.0f;

    int x1 = RADAR_CX - (int)lroundf(cosf(a1) * radius);
    int y1 = RADAR_CY - (int)lroundf(sinf(a1) * radius);
    int x2 = RADAR_CX - (int)lroundf(cosf(a2) * radius);
    int y2 = RADAR_CY - (int)lroundf(sinf(a2) * radius);

    radarCanvas.drawLine(x1, y1, x2, y2, colour);
  }
}

void drawRadarGrid() {
  radarCanvas.fillScreen(C_BLACK);

  drawSemicircle(RADAR_R / 3, C_DIM_GREEN);
  drawSemicircle((RADAR_R * 2) / 3, C_DARK_GREEN);
  drawSemicircle(RADAR_R, C_GREEN);

  // Baseline and angle spokes.
  radarCanvas.drawFastHLine(0, RADAR_CY, SCREEN_W, C_DARK_GREEN);
  for (int angle = 30; angle <= 150; angle += 30) {
    int x, y;
    polarToScreen((float)angle, (float)MAX_RANGE_CM, x, y);
    radarCanvas.drawLine(RADAR_CX, RADAR_CY, x, y, C_DIM_GREEN);
  }

  // Range labels are useful scale markers, not live sensor readings.
  radarCanvas.setTextSize(1);
  radarCanvas.setTextColor(C_GREY);
  radarCanvas.setCursor(5, RADAR_CY - (RADAR_R / 3) - 4);
  radarCanvas.print("100");
  radarCanvas.setCursor(5, RADAR_CY - ((RADAR_R * 2) / 3) - 4);
  radarCanvas.print("200");
  radarCanvas.setCursor(5, RADAR_CY - RADAR_R - 4);
  radarCanvas.print("300cm");

  // Center mark.
  radarCanvas.fillCircle(RADAR_CX, RADAR_CY, 2, C_GREEN);
}

void drawLastContact() {
  if (!targetValid) return;

  int x, y;
  polarToScreen(targetAngle, targetDistanceCm, x, y);

  // One persistent red contact marker, replaced only on a new valid hit.
  radarCanvas.drawCircle(x, y, 7, C_RED);
  radarCanvas.fillCircle(x, y, 3, C_RED);
}

void drawSweepBeam() {
  int x, y;
  polarToScreen((float)scanAngle, (float)MAX_RANGE_CM, x, y);
  radarCanvas.drawLine(RADAR_CX, RADAR_CY, x, y, C_BRIGHT);
  radarCanvas.fillCircle(x, y, 2, C_BRIGHT);
}

// ============================================================
// DISPLAY HEADER
// ============================================================

void printAge() {
  if (!targetValid) {
    tft.print("--:--");
    return;
  }

  uint32_t ageSeconds = (uint32_t)(millis() - targetUpdatedAtMs) / 1000UL;
  uint32_t minutes = ageSeconds / 60UL;
  uint32_t seconds = ageSeconds % 60UL;

  if (minutes > 99UL) minutes = 99UL;
  if (minutes < 10UL) tft.print('0');
  tft.print(minutes);
  tft.print(':');
  if (seconds < 10UL) tft.print('0');
  tft.print(seconds);
}

void drawHeader() {
  tft.fillRect(0, 0, SCREEN_W, RADAR_TOP, C_BLACK);

  tft.setTextSize(2);
  tft.setTextColor(C_GREEN);
  tft.setCursor(8, 4);
  tft.print("ULTRASONIC RADAR");
  tft.drawFastHLine(8, 25, 224, C_DARK_GREEN);

  bool recentContact = targetValid &&
    ((uint32_t)(millis() - targetUpdatedAtMs) < 1800UL);

  tft.setTextSize(1);
  tft.setCursor(8, 33);
  tft.setTextColor(recentContact ? C_RED : C_GREEN);
  tft.print(recentContact ? "CONTACT" : "SEARCHING");

  tft.setTextColor(C_GREY);
  tft.setCursor(144, 33);
  tft.print("SCAN ");
  if (scanAngle < 100) tft.print('0');
  if (scanAngle < 10) tft.print('0');
  tft.print(scanAngle);
  tft.print((char)247);

  tft.setTextColor(C_GREY);
  tft.setCursor(8, 48);
  tft.print("LAST");
  tft.setTextColor(targetValid ? C_RED : C_WHITE);
  tft.setCursor(42, 48);
  if (targetValid) {
    tft.print(targetDistanceCm, 0);
    tft.print(" cm");
  } else {
    tft.print("-- cm");
  }

  tft.setTextColor(C_GREY);
  tft.setCursor(144, 48);
  tft.print("BRG ");
  if (targetValid) {
    if (targetAngle < 100.0f) tft.print('0');
    tft.print(targetAngle, 0);
    tft.print((char)247);
  } else {
    tft.print("---");
  }

  tft.setTextColor(C_GREY);
  tft.setCursor(8, 63);
  tft.print("SEEN ");
  tft.setTextColor(C_WHITE);
  printAge();

  tft.setTextColor(C_GREY);
  tft.setCursor(144, 63);
  tft.print("RANGE 3.0m");
}

void updateDisplay() {
  drawHeader();
  drawRadarGrid();
  drawSweepBeam();
  drawLastContact();

  // Single framebuffer transfer avoids the repeated full-screen clears
  // that caused flicker in earlier versions.
  tft.drawRGBBitmap(0, RADAR_TOP, radarCanvas.getBuffer(), SCREEN_W, RADAR_H);
}

// ============================================================
// DETECTION AND ONE-TARGET TRACKING
// ============================================================

void classifyCurrentSweep() {
  for (int i = 0; i < NUM_BINS; i++) {
    contactBin[i] = false;
    deltaCm[i] = 0.0f;

    if (measuredCm[i] <= 0.0f) continue;

    if (backgroundCm[i] <= 0.0f) {
      // No stable background echo at this angle; a repeatable current
      // echo is a possible new contact.
      deltaCm[i] = 999.0f;
      contactBin[i] = true;
    } else {
      deltaCm[i] = backgroundCm[i] - measuredCm[i];
      contactBin[i] = (deltaCm[i] >= DETECT_DELTA_CM);
    }
  }
}

int buildClusters(ContactCluster clusters[]) {
  int clusterCount = 0;
  int i = 0;

  while (i < NUM_BINS) {
    if (!contactBin[i]) {
      i++;
      continue;
    }

    float angleSum = 0.0f;
    float distanceSum = 0.0f;
    float deltaSum = 0.0f;
    int points = 0;

    while (i < NUM_BINS && contactBin[i]) {
      angleSum += (float)(MIN_ANGLE + i * ANGLE_STEP);
      distanceSum += measuredCm[i];
      deltaSum += deltaCm[i];
      points++;
      i++;
    }

    float averageDelta = deltaSum / (float)points;

    // A one-bin contact is accepted only with a stronger background
    // difference. Two or more neighboring angle bins are stronger evidence.
    if (points >= 2 || averageDelta >= SINGLE_BIN_DELTA_CM) {
      clusters[clusterCount].angle = angleSum / (float)points;
      clusters[clusterCount].distanceCm = distanceSum / (float)points;
      clusters[clusterCount].averageDeltaCm = averageDelta;
      clusters[clusterCount].points = points;
      clusterCount++;
    }
  }

  return clusterCount;
}

int selectBestCluster(ContactCluster clusters[], int count) {
  if (count <= 0) return -1;

  // First try to associate a new cluster with the previous contact.
  // This discourages jumping between unrelated objects in the room.
  if (targetValid) {
    int bestMatch = -1;
    float bestMetric = 1000000.0f;

    for (int i = 0; i < count; i++) {
      float angleDifference = fabsf(clusters[i].angle - targetAngle);
      float distanceDifference = fabsf(clusters[i].distanceCm - targetDistanceCm);

      if (angleDifference <= 45.0f && distanceDifference <= 120.0f) {
        float metric = (angleDifference * 2.0f) +
                       (distanceDifference * 0.1f) -
                       (clusters[i].points * 3.0f);
        if (metric < bestMetric) {
          bestMetric = metric;
          bestMatch = i;
        }
      }
    }

    if (bestMatch >= 0) return bestMatch;
  }

  // With no matching previous contact, prefer the cluster supported by
  // the most neighboring angles; use the larger range difference as tie-break.
  int best = 0;
  for (int i = 1; i < count; i++) {
    if (clusters[i].points > clusters[best].points ||
        (clusters[i].points == clusters[best].points &&
         clusters[i].averageDeltaCm > clusters[best].averageDeltaCm)) {
      best = i;
    }
  }

  return best;
}

void finishSweepAndUpdateContact() {
  classifyCurrentSweep();

  ContactCluster clusters[NUM_BINS];
  int count = buildClusters(clusters);
  int selected = selectBestCluster(clusters, count);

  if (selected >= 0) {
    targetAngle = clusters[selected].angle;
    targetDistanceCm = clusters[selected].distanceCm;
    targetUpdatedAtMs = millis();
    targetValid = true;

    Serial.print("CONTACT,");
    Serial.print(targetAngle, 1);
    Serial.print(',');
    Serial.println(targetDistanceCm, 1);
  } else {
    Serial.println("SEARCHING,NO_NEW_CONTACT");
    // Deliberately retain the previous target and its red marker.
  }
}

// ============================================================
// MAIN SCAN LOOP
// ============================================================

void setup() {
  Serial.begin(115200);

  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  digitalWrite(TRIG_PIN, LOW);

  SPI.begin(TFT_SCLK_PIN, -1, TFT_MOSI_PIN, -1);
  tft.init(240, 240, SPI_MODE3);
  tft.setRotation(0);
  tft.fillScreen(C_BLACK);

  if (radarCanvas.getBuffer() == nullptr) {
    tft.setTextColor(C_RED);
    tft.setTextSize(1);
    tft.setCursor(8, 20);
    tft.print("RADAR DISPLAY MEMORY ERROR");
    while (true) delay(1000);
  }

  for (int i = 0; i < NUM_BINS; i++) {
    backgroundCm[i] = -1.0f;
    measuredCm[i] = -1.0f;
    deltaCm[i] = 0.0f;
    contactBin[i] = false;
  }

  radarServo.setPeriodHertz(50);
  radarServo.attach(SERVO_PIN, 500, 2400);
  radarServo.write(90);
  delay(400);

  calibrateRoomBackground();

  scanAngle = MIN_ANGLE;
  scanDirection = 1;
  radarServo.write(scanAngle);
  delay(250);
  updateDisplay();

  Serial.println("RADAR_READY");
}

void loop() {
  int index = (scanAngle - MIN_ANGLE) / ANGLE_STEP;

  radarServo.write(scanAngle);
  delay(SERVO_SETTLE_MS);

  float reading = readFilteredDistanceCm();
  if (index >= 0 && index < NUM_BINS) {
    measuredCm[index] = reading;
  }

  Serial.print("SCAN,");
  Serial.print(scanAngle);
  Serial.print(',');
  Serial.println(reading, 1);

  updateDisplay();

  // At each end of the sweep, analyze all angles from that pass.
  if (scanDirection > 0 && scanAngle >= MAX_ANGLE) {
    finishSweepAndUpdateContact();
    scanDirection = -1;
    scanAngle = MAX_ANGLE - ANGLE_STEP;
  } else if (scanDirection < 0 && scanAngle <= MIN_ANGLE) {
    finishSweepAndUpdateContact();
    scanDirection = 1;
    scanAngle = MIN_ANGLE + ANGLE_STEP;
  } else {
    scanAngle += scanDirection * ANGLE_STEP;
  }
}
