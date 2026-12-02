# LED Blink

## Description

A basic Arduino Uno project. The sketch reads the digital input state on pin 2 and forwards that state to the LED output on pin 13. It does not implement timed blinking. The supplied reference image shows the pin 13 LED and resistor circuit; it does not show the pin 2 input.

## Components

- Arduino Uno
- External LED
- Resistor
- Breadboard
- Jumper wires
- Button or other digital input source for pin 2 (not shown in the reference image)

## What I learned

- Basic Arduino sketch structure.
- Reading a digital input and using a digital output pin.
- Controlling an LED with HIGH and LOW signals.
- The purpose of a resistor in an LED circuit.

## Files

- `LED_Arduino.ino` reads pin 2 and writes its state to pin 13.
- `led_circuit_reference.png` shows a Learn Arduino Red Arduino Uno LED circuit.

## Image attribution

Reference image sourced from [Learn Arduino Red](https://learn-arduino-red.vercel.app/) and included with permission. The creator credit visible in the image is Dilum Sanjaya. The image is not my original work.

![Arduino Uno LED circuit reference](led_circuit_reference.png)
