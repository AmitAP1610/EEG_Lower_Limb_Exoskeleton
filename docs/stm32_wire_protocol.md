# Python to STM32 serial protocol v1

The virtual STM32 and Python host exchange these binary frames in Webots through an in-process link. The planned transport is USB serial at 115200 baud, 8 data bits, no parity and 1 stop bit. The physical serial transport, STM32 firmware and motor shutdown path still need implementation and bench validation.

## Frame layout

| Offset | Size | Field |
| --- | ---: | --- |
| 0 | 2 | Magic bytes `45 58` (ASCII EX) |
| 2 | 1 | Protocol version, currently 1 |
| 3 | 1 | Message type |
| 4 | 2 | Sequence number, unsigned little-endian |
| 6 | 2 | Payload length, unsigned little-endian, 0–64 bytes |
| 8 | Variable | Payload, little-endian integers |
| 8 + length | 4 | CRC-32/ISO-HDLC, little-endian, over the header and payload |

The receiver expects one complete frame. A future UART parser must buffer partial reads and resynchronize on the magic bytes, then verify length and CRC before passing the frame for use. CRC detects accidental transmission errors. This format does not authenticate a sender.

## Host commands

Every host command begins with the controller's current unsigned **32-bit boot ID**. For a given boot, the controller accepts forward sequence advances of 1 through 32767 modulo 65536. The host numbers commands starting at 0 when it sees a new boot ID.

| Type | Command | Additional payload and behavior |
| --- | --- | --- |
| 0x01 | Heartbeat | No additional payload. Refreshes the watchdog. |
| 0x02 | Motion request | Signed 32-bit knee target in millidegrees. Virtual controller range is 0–38000. Requires armed state and a fresh heartbeat. |
| 0x03 | Inhibit | No additional payload. Hold the measured angle in the simulation until a new motion request is accepted. |
| 0x04 | Stop | No additional payload. Latch a host stop. |
| 0x05 | Request state | No additional payload. In Webots, telemetry is already returned each step. |
| 0x06 | Reset | No additional payload. Clear a latched stop with a fresh heartbeat and stay disarmed. |
| 0x07 | Arm | No additional payload. Requires disarmed state and a fresh heartbeat. |

## Controller telemetry

Message 0x80 uses the following fields in order. Its frame sequence is independent from host sequences.

| Field | Type | Unit or values |
| --- | --- | --- |
| Boot ID | u32 | Boot counter within one Webots run |
| State | u8 | 0 disarmed, 1 armed, 2 stop latched |
| Stop reason | u8 | 0 none, 1 heartbeat lost, 2 controller restart, 3 host stop |
| Controller uptime | u32 | Milliseconds since boot |
| Measured knee angle | i32 | Millidegrees |
| Active target | i32 | Millidegrees |
| Heartbeat age | u16 | Milliseconds, with 65535 meaning no heartbeat received |

Webots sends a heartbeat about every 80 ms and latches a stop at an age of 300 ms on the simulation clock. Motion packets do not refresh that timer. A restart changes the boot ID and clears the old command sequence and watchdog state. The virtual joint holds its measured position through recovery. Restoring heartbeats cannot re-arm the controller. Recovery requires reset, a separate arm, and a new EEG request. The initial Webots demo sends one explicit arm after the first heartbeat. It sends no such automatic arm after a simulated restart.

The physical firmware needs its own boot identity strategy, watchdog timing review, and power shutdown behavior. The Webots hold is a position command to a simulated motor.
