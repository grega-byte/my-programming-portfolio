# ESP32 Ultrasonic Radar Prototype

A room-scanning electronics project using an ESP32-WROOM, an HC-SR04 ultrasonic sensor on a servo, and a 240 × 240 ST7789 display. The sketch sweeps the sensor, compares measured echoes with a startup background map, and plots an approximate possible contact on a radar-style screen.

![Radar display showing the running prototype](images/IMG_5331-radar-display.jpeg)

*The display shows the scan sweep and the most recently accepted possible contact.*

## Features

- Sweeps from 15° to 165° and back in 10° steps.
- Takes three ultrasonic readings at each angle. It requires at least two valid echoes, averages two valid readings, and uses the median when all three are valid.
- Records a room-background distance at each scan angle during startup calibration.
- Marks a nearer echo as a possible contact when it differs enough from that angle's background reading.
- Groups hits at adjacent scan angles and keeps one contact marker on screen. The previous marker remains while the scanner searches and is replaced when another valid contact cluster is accepted.
- Displays approximate range, bearing, scan position, and time since the last accepted contact.
- Provides scan and contact status over Serial at 115200 baud.

The contact marker represents an ultrasonic return that passed the sketch's thresholds. It does not identify a person, determine what an object is, or reliably separate multiple objects.

## Hardware overview

- ESP32-WROOM development board (Arduino IDE board selection: **ESP32 Dev Module**)
- HC-SR04 ultrasonic sensor
- Servo motor (the sketch does not specify a servo model)
- 240 × 240 ST7789 TFT display
- 1 kΩ and 2 kΩ resistors for the HC-SR04 ECHO voltage divider
- Breadboard and jumper wires
- Regulated external 5 V supply for the servo

## Hardware setup

![Overall radar hardware assembly](images/IMG_5330-hardware-overview.jpeg)

*Overall assembly showing the ESP32, display, sensor, servo, breadboard, and wiring.*

![Close-up of the ultrasonic sensor and servo mount](images/IMG_5329-sensor-closeup.jpeg)

*Sensor and servo mounting close-up.*

## Pin assignments and wiring

| Component | Pin or connection | ESP32 / supply connection |
| --- | --- | --- |
| ST7789 display | SCL / SCK | GPIO 18 |
| ST7789 display | SDA / MOSI | GPIO 23 |
| ST7789 display | RES | GPIO 22 |
| ST7789 display | DC | GPIO 21 |
| ST7789 display | CS | Not connected; sketch configures CS as `-1` |
| ST7789 display | VCC | 3V3 |
| ST7789 display | BLK | 3V3 |
| ST7789 display | GND | Common GND |
| HC-SR04 | TRIG | GPIO 5 |
| HC-SR04 | ECHO | GPIO 27 through the existing 1 kΩ / 2 kΩ voltage divider |
| HC-SR04 | VCC | VIN / 5 V |
| HC-SR04 | GND | Common GND |
| Servo | Signal | GPIO 25 |
| Servo | Red power lead | External regulated 5 V |
| Servo | Black/brown ground lead | Common GND shared with the ESP32 |

**ECHO level warning:** Keep the voltage divider between the HC-SR04 ECHO output and ESP32 GPIO 27. Do not connect ECHO directly to the ESP32. Connect the external servo supply ground to ESP32 ground so the signal has a shared reference.

For the listed 1 kΩ / 2 kΩ divider, connect HC-SR04 ECHO through the 1 kΩ resistor to the GPIO 27 node, then connect a 2 kΩ resistor from that node to common GND.

## Software requirements

- Arduino IDE with Espressif ESP32 board support installed.
- Board: **ESP32 Dev Module**.
- Libraries: **Adafruit GFX Library**, **Adafruit ST7735 and ST7789 Library**, and **ESP32Servo**.
- `SPI` and `math` are included with the Arduino/ESP32 toolchain; they are not additional third-party libraries for this sketch.

The sketch initializes the display in `SPI_MODE3`. No library version numbers are specified in the source project.

## Install and upload

1. Assemble the wiring using the table above. Check the ECHO voltage divider and shared ground before powering the circuit.
2. Install Arduino IDE and the ESP32 board support package if they are not already installed.
3. Install the three listed libraries through Arduino IDE's Library Manager.
4. Open `Ultrasonic_Radar_Final.ino` in Arduino IDE.
5. Select **ESP32 Dev Module**, choose the serial port for the board, and upload the sketch.
6. On startup, keep the scan area clear while the background calibration runs. The display shows its progress. The Serial Monitor can be opened at **115200 baud** to view scan and contact messages.

## BORG background calibration

Here, **BORG (Background Object Reference Grid)** describes the sketch's startup reference map. The sketch stores it in the `backgroundCm` array: one distance reading for each of the 16 scan angles from 15° through 165°.

At startup, the servo moves to each angle, waits for the mechanism to settle, and records a filtered HC-SR04 reading for the stationary surroundings. Keep the area clear of objects you want the system to detect during this pass. The grid is held in memory and is measured again after the board restarts; it is not saved as a persistent file.

During later sweeps, a valid reading is compared with the stored distance for the same angle. A reading at least 10 cm closer than the background marks that angle as a candidate contact. A single-angle candidate needs a 22 cm or greater difference; two or more neighboring candidate angles can form a cluster. If calibration did not obtain a valid background echo at an angle, a valid later reading at that angle can be considered a candidate.

## Scanning, ranging, and contact selection

The servo moves in 10° increments over the configured 15°–165° arc. At each position, the sketch sends three HC-SR04 trigger pulses, with more than 60 ms between ping starts. It converts valid echo duration to an approximate distance using the HC-SR04 convention of about 58 microseconds per centimetre. Readings outside 2–300 cm or with no echo are treated as invalid.

Two valid readings are averaged; three valid readings are sorted and the middle value is used. At the end of each pass, the sketch classifies nearer-than-background readings and groups consecutive angle bins. The cluster angle and distance are averages across its bins. If a previous contact exists, the code first looks for a cluster within 45° and 120 cm of it; otherwise it prefers a cluster with more supporting angle bins, then the larger average background difference.

The display plots one selected cluster as a red marker. When a full sweep produces no accepted cluster, the previous marker and its last range and bearing remain displayed. “CONTACT” is shown briefly after a new marker is accepted; the screen then returns to “SEARCHING” while still retaining that marker.

## Limitations

- This is approximate ultrasonic target detection, not human or object identification.
- The HC-SR04 has a broad acoustic beam. The reported bearing is an estimate based on servo angle, not a precise direction measurement.
- The one-time background pass treats stationary surroundings as the reference. Furniture present during calibration becomes part of that reference, while later changes to the room can affect comparisons.
- Ultrasonic reflections depend on distance, target size, surface angle and shape, room reflections, power stability, and mounting. A nearer surface can hide a farther one from the sensor.
- The sketch retains one contact marker. It does not provide reliable multi-object tracking, and the marker remains until a newer valid cluster replaces it.
- This prototype is not a safety, security, or occupancy-monitoring system.

## Possible future improvements

- Make the detection thresholds and scan range configurable.
- Evaluate repeated background calibration and controlled adaptation to slow room changes.
- Improve tracking and display of multiple candidate clusters.
- Test detection repeatability across different surfaces, angles, distances, and room layouts.

These are ideas for future work; they are not features in the current sketch.

## Ongoing project

This is an ongoing personal electronics and embedded systems project. The repository records the current working prototype and its documentation as the hardware and software develop.
