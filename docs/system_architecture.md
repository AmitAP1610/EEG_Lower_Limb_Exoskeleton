# System Architecture

## High-Level Layers

The system is partitioned into three strictly separated layers:

1. **High-Level Software Layer (PC — Python 3.11/3.12)**
   - **EEG Processing (`software/eeg_processing/`):** Acquisition, preprocessing, artifact removal, feature extraction, and movement-intention classification.
   - **Gait Analysis (`software/gait_analysis/`):** IMU processing, knee-angle calculation, foot-pressure processing, gait-event detection, and gait metrics.
   - **Communication (`software/communication/`):** USB serial link via PySerial and structured packet protocol.
   - **Shared Control (`software/control/`):** Translates classified intent into high-level *requests*, checks software safety preconditions, and interfaces with the dashboard.
   - **Dashboard (`software/dashboard/`):** Streamlit + Plotly UI for live sensor display, EEG classification, knee-angle plots, gait metrics, and session reports.

2. **Real-Time Embedded Layer (`firmware/stm32_nucleo_f446re/` — C/C++, STM32 HAL)**
   - **Target Controller:** STM32 Nucleo-F446RE (STM32CubeIDE).
   - Executes deterministic sensor acquisition (encoder, IMU, foot pressure, current monitoring), motor control, communication framing/watchdog, and **authoritative real-time safety stops**.

3. **Hardware & Mechanical Layer (`hardware/`)**
   - Structural frame, joint actuation, mechanical hard-stops, power distribution, and independent hardware emergency stop (E-stop).

## Key Architectural Principle
> **Python and AI never bypass STM32 safety.** Every AI prediction is treated as an untrusted *command request* that must pass both software shared-control checks and the STM32's independent real-time safety layer before any actuator output is permitted.

```
[EEG Headset] -> [Python EEG Pipeline] -> [Shared Control]
                                                |
                                          (Command Request)
                                                v
                                     [USB Serial (PySerial)]
                                                |
                                                v
                                 [STM32 Nucleo-F446RE Firmware]
                                  |-- Safety & Watchdog Layer (Authoritative)
                                  |-- Motor Control & Current Monitor
                                  |-- Sensors: Encoder, IMU, Foot Pressure
                                                |
                                                v
                                   [Exoskeleton Actuators / Rig]
```
