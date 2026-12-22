# Development Roadmap

## Phase 1: Architecture & Setup (Current)
- [x] Establish modular project directory structure.
- [x] Create documentation, `.gitignore`, `.env.example`, and `requirements.txt`.
- [x] Create placeholder Python modules and STM32 firmware module layout.
- [ ] Review and approve folder architecture and hardware specifications.

## Phase 2: Hardware Specification & Mechanical Design
- [ ] Finalize actuator, driver, sensor, power, and EEG hardware selections.
- [ ] Complete CAD design with mechanical joint range-of-motion hard-stops.
- [ ] Confirm STM32 Nucleo-F446RE pinout and wiring diagrams.

## Phase 3: Embedded Firmware (Bench-Test First)
- [ ] Implement STM32 serial protocol parser and heartbeat watchdog.
- [ ] Implement sensor drivers (encoder, IMU, foot pressure, current monitor).
- [ ] Implement independent safety state machine and motor-inhibit logic.
- [ ] Implement closed-loop motor control on an unloaded bench rig.

## Phase 4: Python Software & AI Pipeline
- [ ] Implement communication layer and simulated telemetry source.
- [ ] Implement EEG preprocessing, artifact removal, and baseline classifier.
- [ ] Implement gait-event detection and metrics calculation.
- [ ] Integrate Streamlit + Plotly dashboard in simulation mode.

## Phase 5: Integration, Verification & Safety Validation
- [ ] Run Pytest unit and integration suites.
- [ ] Validate fault handling (sensor fault, comm loss, over-current, E-stop).
- [ ] Conduct documented bench-top verification before any supervised evaluation.
