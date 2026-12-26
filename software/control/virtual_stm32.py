"""Virtual STM32 and in-process framed transport used by the Webots controller."""

from collections import deque

from software.communication.protocol import (
    BOOT, MOTION, CommandPacket, CommandType, decode_command,
    decode_telemetry, encode_command, encode_telemetry,
)


HEARTBEAT_PERIOD_MS = 80
HEARTBEAT_TIMEOUT_MS = 300


class VirtualStm32:
    def __init__(self):
        self.boot_id = 0
        self.restart(0, 0.0, reason=0)

    def restart(self, now_ms, measured_deg, reason=2):
        self.boot_id += 1
        self.boot_ms = now_ms
        self.last_sequence = None
        self.last_heartbeat_ms = None
        self.tx_sequence = 0
        self.state = 2 if reason else 0
        self.reason = reason
        self.target_deg = measured_deg
        self.host_inhibited = False

    def heartbeat_fresh(self, now_ms):
        return self.last_heartbeat_ms is not None and now_ms - self.last_heartbeat_ms < HEARTBEAT_TIMEOUT_MS

    def tick(self, now_ms, measured_deg):
        if self.state == 1 and not self.heartbeat_fresh(now_ms):
            self.state, self.reason = 2, 1
            self.target_deg = measured_deg
            return True
        return False

    def receive(self, frame, now_ms, measured_deg):
        self.tick(now_ms, measured_deg)
        try:
            packet = decode_command(frame)
        except ValueError:
            return "Invalid frame"
        if BOOT.unpack_from(packet.payload)[0] != self.boot_id:
            return "Wrong boot ID"
        if self.last_sequence is not None and not 0 < (packet.sequence_id - self.last_sequence) % 65536 < 32768:
            return "Duplicate or old sequence"
        self.last_sequence = packet.sequence_id
        command = packet.command
        if command == CommandType.HEARTBEAT:
            self.last_heartbeat_ms = now_ms
        elif command == CommandType.RESET:
            if self.state != 2 or not self.heartbeat_fresh(now_ms):
                return "Reset requires a latched stop and a fresh heartbeat"
            self.state, self.reason = 0, 0
        elif command == CommandType.ARM:
            if self.state != 0 or not self.heartbeat_fresh(now_ms):
                return "Re-arm requires a reset and a fresh heartbeat"
            self.state = 1
        elif command == CommandType.MOTION_REQUEST:
            if self.state != 1:
                return "Motion inhibited"
            _, angle_mdeg = MOTION.unpack(packet.payload)
            if not 0 <= angle_mdeg <= 38000:
                return "Angle outside simulation limits"
            self.target_deg = angle_mdeg / 1000
            self.host_inhibited = False
        elif command == CommandType.STOP:
            self.state, self.reason = 2, 3
            self.target_deg = measured_deg
        elif command == CommandType.INHIBIT:
            if self.state == 1 and not self.host_inhibited:
                self.target_deg = measured_deg
                self.host_inhibited = True
        return "Accepted"

    def telemetry(self, now_ms, measured_deg):
        age = 65535 if self.last_heartbeat_ms is None else min(now_ms - self.last_heartbeat_ms, 65534)
        frame = encode_telemetry(self.tx_sequence, self.boot_id, self.state, self.reason,
                                 now_ms - self.boot_ms, round(measured_deg * 1000),
                                 round(self.target_deg * 1000), age)
        self.tx_sequence = (self.tx_sequence + 1) % 65536
        return frame


class InProcessStm32Link:
    def __init__(self, controller):
        self.controller = controller
        self.boot_id = None
        self.sequence = 0
        self.last_motion_frame = None

    def status(self, now_ms, measured_deg):
        data = decode_telemetry(self.controller.telemetry(now_ms, measured_deg))
        if data["boot_id"] != self.boot_id:
            self.boot_id = data["boot_id"]
            self.sequence = 0
        return data

    def send(self, command, now_ms, measured_deg, target_deg=0.0):
        if self.boot_id is None:
            raise RuntimeError("Read controller telemetry before transmitting commands")
        payload = (MOTION.pack(self.boot_id, round(target_deg * 1000))
                   if command == CommandType.MOTION_REQUEST else BOOT.pack(self.boot_id))
        frame = encode_command(CommandPacket(command, self.sequence, payload))
        self.sequence = (self.sequence + 1) % 65536
        if command == CommandType.MOTION_REQUEST:
            self.last_motion_frame = frame
        return self.controller.receive(frame, now_ms, measured_deg)


class Stm32Experiment:
    """Inject faults at the transport or virtual controller, never at the EEG source."""

    ACTIONS = {"link_loss", "link_restore", "link_restart", "link_reset", "link_arm"}

    def __init__(self):
        self.mcu = VirtualStm32()
        self.link = InProcessStm32Link(self.mcu)
        self.events = deque(maxlen=24)
        self.pending = None
        self.heartbeat_suppressed = False
        self.next_heartbeat_ms = 0
        self.next_motion_ms = 0
        self.waiting_for_request = False
        self.startup = True
        self.rejected_motion = 0

    def record(self, now_ms, angle, message, **details):
        self.events.append(dict(time_s=now_ms / 1000, knee_deg=angle, message=message, **details))

    def command(self, action, now_ms, angle, host_ready):
        if action in {"link_loss", "link_restart"}:
            if self.mcu.state != 1 or self.pending or not host_ready:
                self.record(now_ms, angle, "Injection rejected. Both controllers must be armed.")
            else:
                self.pending = action
                self.record(now_ms, angle, "Link fault scheduled for the next knee flexion.")
        elif action == "link_restore":
            if self.heartbeat_suppressed:
                self.heartbeat_suppressed = False
                self.next_heartbeat_ms = now_ms
                self.record(now_ms, angle, "Heartbeat transmission restored. Stop remains latched.")
        elif action == "link_reset":
            result = self.link.send(CommandType.RESET, now_ms, angle)
            message = "STM32 reset accepted. Disarmed." if result == "Accepted" else f"STM32 reset rejected. {result}."
            self.record(now_ms, angle, message)
        elif action == "link_arm":
            result = self.link.send(CommandType.ARM, now_ms, angle) if host_ready else "EEG or E-stop interlock active"
            if result == "Accepted":
                self.waiting_for_request = True
                self.record(now_ms, angle, "STM32 re-arm accepted. Waiting for a fresh EEG request.")
                return True
            self.record(now_ms, angle, f"STM32 re-arm rejected. {result}.")
        return False

    def step(self, now_ms, angle, request, host_holding, moving_up):
        if self.startup:
            self.link.status(now_ms, angle)
        if self.pending and request and not host_holding and moving_up and 5 < angle < 13:
            if self.pending == "link_loss":
                self.heartbeat_suppressed = True
                self.record(now_ms, angle, "Heartbeat packets suppressed while motion requests continue.")
            else:
                previous = self.mcu.boot_id
                old_frame = self.link.last_motion_frame
                self.mcu.restart(now_ms, angle)
                self.record(now_ms, angle, "Virtual STM32 restarted", boot_id=self.mcu.boot_id, previous_boot_id=previous,
                            knee_moving=True)
                if old_frame is not None:
                    result = self.mcu.receive(old_frame, now_ms, angle)
                    self.record(now_ms, angle, "Pre-restart motion frame rejected.", frame_result=result)
                self.link.status(now_ms, angle)
                self.next_heartbeat_ms = now_ms
            self.pending = None
        if self.mcu.tick(now_ms, angle):
            self.record(now_ms, angle, "Heartbeat lost", knee_moving=moving_up,
                        heartbeat_age_ms=now_ms - self.mcu.last_heartbeat_ms)
        if not self.heartbeat_suppressed and now_ms >= self.next_heartbeat_ms:
            self.link.send(CommandType.HEARTBEAT, now_ms, angle)
            self.next_heartbeat_ms = now_ms + HEARTBEAT_PERIOD_MS
        if self.startup:
            # Start the pre-existing simulation demo with one explicit host arm.
            self.link.send(CommandType.ARM, now_ms, angle)
            self.startup = False

        if host_holding:
            self.link.send(CommandType.INHIBIT, now_ms, angle)
        elif now_ms >= self.next_motion_ms:
            self.next_motion_ms = now_ms + HEARTBEAT_PERIOD_MS
            if request or not self.waiting_for_request:
                result = self.link.send(CommandType.MOTION_REQUEST, now_ms, angle, 38.0 if request else 0.0)
                if result == "Accepted":
                    self.waiting_for_request = False
                elif request:
                    self.rejected_motion += 1
        return self.link.status(now_ms, angle)
