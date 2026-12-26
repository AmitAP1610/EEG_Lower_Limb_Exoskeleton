"""Version 1 wire format shared by the host and virtual STM32."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import struct
import zlib


class CommandType(str, Enum):
    """High-level command request types sent from PC to STM32."""

    HEARTBEAT = "HEARTBEAT"
    INHIBIT = "INHIBIT"
    STOP = "STOP"
    REQUEST_STATE = "REQUEST_STATE"
    MOTION_REQUEST = "MOTION_REQUEST"
    RESET = "RESET"
    ARM = "ARM"


MESSAGE_IDS = {
    CommandType.HEARTBEAT: 1, CommandType.MOTION_REQUEST: 2,
    CommandType.INHIBIT: 3, CommandType.STOP: 4, CommandType.REQUEST_STATE: 5,
    CommandType.RESET: 6, CommandType.ARM: 7,
}
COMMANDS = {number: kind for kind, number in MESSAGE_IDS.items()}
HEADER = struct.Struct("<2sBBHH")
CRC = struct.Struct("<I")
BOOT = struct.Struct("<I")
MOTION = struct.Struct("<Ii")
TELEMETRY = struct.Struct("<IBBIiiH")
TELEMETRY_ID = 0x80
MAX_PAYLOAD = 64
STATES = ("Disarmed", "Armed", "Stop latched")
REASONS = ("", "Heartbeat lost", "Virtual STM32 restarted", "Host stop")


@dataclass(frozen=True)
class CommandPacket:
    """A command with its transport sequence and encoded payload."""

    command: CommandType
    sequence_id: int
    payload: bytes = b""


def encode_command(packet: CommandPacket) -> bytes:
    return _encode(MESSAGE_IDS[packet.command], packet.sequence_id, packet.payload)


def _encode(kind: int, sequence: int, payload: bytes) -> bytes:
    if not 0 <= sequence <= 65535 or len(payload) > MAX_PAYLOAD:
        raise ValueError("Sequence or payload is outside protocol limits")
    body = HEADER.pack(b"EX", 1, kind, sequence, len(payload)) + payload
    return body + CRC.pack(zlib.crc32(body))


def _decode(frame: bytes) -> tuple[int, int, bytes]:
    if len(frame) < HEADER.size + CRC.size:
        raise ValueError("Incomplete frame")
    magic, version, kind, sequence, length = HEADER.unpack_from(frame)
    if magic != b"EX" or version != 1 or length > MAX_PAYLOAD or len(frame) != HEADER.size + length + CRC.size:
        raise ValueError("Invalid frame header or length")
    body = frame[:-CRC.size]
    if zlib.crc32(body) != CRC.unpack_from(frame, len(body))[0]:
        raise ValueError("Frame CRC mismatch")
    return kind, sequence, body[HEADER.size:]


def decode_command(frame: bytes) -> CommandPacket:
    kind, sequence, payload = _decode(frame)
    if kind not in COMMANDS:
        raise ValueError("Unknown command")
    command = COMMANDS[kind]
    if len(payload) != (MOTION.size if command == CommandType.MOTION_REQUEST else BOOT.size):
        raise ValueError("Incorrect command payload length")
    return CommandPacket(command, sequence, payload)


def encode_telemetry(sequence: int, boot_id: int, state: int, reason: int,
                     uptime_ms: int, angle_mdeg: int, target_mdeg: int, heartbeat_age_ms: int) -> bytes:
    payload = TELEMETRY.pack(boot_id, state, reason, uptime_ms, angle_mdeg, target_mdeg, heartbeat_age_ms)
    return _encode(TELEMETRY_ID, sequence, payload)


def decode_telemetry(raw_frame: bytes) -> dict[str, object]:
    kind, sequence, payload = _decode(raw_frame)
    if kind != TELEMETRY_ID or len(payload) != TELEMETRY.size:
        raise ValueError("Invalid telemetry type or payload")
    boot, state, reason, uptime, angle, target, age = TELEMETRY.unpack(payload)
    if state >= len(STATES) or reason >= len(REASONS):
        raise ValueError("Unknown controller state or reason")
    return {
        "sequence_id": sequence, "boot_id": boot, "state": STATES[state], "reason": REASONS[reason],
        "uptime_ms": uptime, "angle_deg": angle / 1000, "target_deg": target / 1000,
        "heartbeat_age_ms": None if age == 65535 else age,
    }
