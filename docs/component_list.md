# Component List (Draft — Hardware Specifications TBD)

> **Important:** Do **not** invent final pin assignments, motor ratings, or sensor models until confirmed by the hardware design team. Update this table with verified part numbers and datasheets before firmware implementation.

| Subsystem | Proposed Component / Class | Status | Specifications to Confirm |
| --- | --- | --- | --- |
| Main Microcontroller | STM32 Nucleo-F446RE | Proposed | Pinout, timer/ADC/UART/I2C/SPI assignments |
| Actuators (Hip/Knee) | TBD | Pending | Motor type (BLDC/DC/servo), torque, speed, gear ratio, voltage |
| Motor Drivers | TBD | Pending | Current rating, PWM interface, fault/inhibit pins, brake support |
| Joint Encoders | TBD | Pending | Incremental vs. absolute, resolution (CPR/bits), interface |
| IMU Sensors | TBD | Pending | Model, axis count (6/9-DOF), interface (I2C/SPI), sampling rate |
| Foot-Pressure Sensors | TBD | Pending | FSR / load cell count, placement, conditioning circuit, ADC range |
| Current Monitoring | TBD | Pending | Shunt / Hall sensor model, scaling factor, over-current threshold |
| EEG Acquisition Device | TBD | Pending | Channel count, sampling rate, montage, SDK/LSL/serial interface |
| Power Supply & Battery | TBD | Pending | Nominal voltage, capacity, BMS, fusing, regulator rails |
| Emergency Stop (E-Stop) | Hardware physical E-stop | Mandatory | Hardwired motor-power disconnect independent of MCU and PC |
| Mechanical Frame | SolidWorks / Fusion 360 | Pending | Materials, joint ROM mechanical hard-stops, user weight limit |
