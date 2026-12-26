# STM32 Nucleo-F446RE Firmware

Separate embedded firmware project for the **STM32 Nucleo-F446RE** using **STM32CubeIDE**, **STM32 HAL**, and **C/C++**.

The [v1 Python-to-STM32 wire format](../../docs/stm32_wire_protocol.md) is exercised by the Webots virtual controller. The C firmware and hardware serial transport are pending.

> **Safety Rule:** Real-time motor control, joint-limit enforcement, over-current protection, communication watchdogs, and final safety stops reside exclusively here. Do **not** rely on Python or AI to stop the motor.

## Module Layout
- `Core/Inc/`, `Core/Src/`: STM32CubeIDE-generated entry point and peripheral initialization (no pin assignments invented yet).
- `Modules/motor_control/`: Closed-loop actuator control (kept disabled at startup).
- `Modules/sensor_interface/`: Unified sensor aggregation and fault-flagging interface.
- `Modules/encoder/`: Joint encoder reading and angle conversion.
- `Modules/imu/`: IMU communication and data validation.
- `Modules/foot_pressure/`: Foot-pressure acquisition and filtering.
- `Modules/current_monitoring/`: Motor current sensing and over-current cutoff.
- `Modules/communication/`: Serial protocol framing, parsing, and heartbeat watchdog.
- `Modules/safety/`: Authoritative safety state machine, motor-inhibit, and E-stop handling.
- `Config/`: Compile-time limits and configuration headers (TBD after hardware sign-off).
- `Docs/`: Firmware architecture notes and pinout sheets (once confirmed).
