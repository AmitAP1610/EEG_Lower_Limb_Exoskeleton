# Safety Requirements

This project is a **rehabilitation exoskeleton prototype**. Safety is a non-negotiable architectural constraint.

## Core Safety Rules
1. **No Uncontrolled Motor Movement:** Motors must remain disabled/inhibited at startup, during initialization, and upon any fault condition.
2. **STM32 Is the Final Safety Authority:** Real-time motor control, joint-limit enforcement, over-current protection, and safety stops reside strictly on the STM32 firmware.
3. **AI Cannot Bypass Safety:** EEG classifiers and Python shared-control logic can only emit *movement requests*. They can never override STM32 safety interlocks.
4. **Independent Emergency Stop (E-Stop):** Provide a physical, hardware-wired E-stop and motor-inhibit path independent of both Python and MCU software.
5. **Sensor-Fault & Communication-Loss Handling:** Loss of heartbeat/serial communication, invalid/out-of-range sensor readings, or missing encoder/IMU data must immediately transition the system to a safe inhibited state.
6. **Safe Default Mode:** Software defaults to `simulation` (or safe bench-test) mode. Never auto-enable actuators when the program starts.
7. **Human-Worn Testing Restriction:** Do **not** perform powered human-worn testing without formal engineering safety validation, risk assessment, and qualified clinical supervision.

## Verification Checklist (Before Any Powered Bench Test)
- [ ] Hardware E-stop physically disconnects actuator power.
- [ ] Mechanical hard-stops match configured software/firmware ROM limits.
- [ ] Communication-loss watchdog stops actuation within the defined timeout.
- [ ] Over-current threshold verified with bench power supply current limit enabled.
- [ ] Invalid/corrupted command packets are rejected cleanly by the STM32.
