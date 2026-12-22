"""Communication protocol definitions between PC software and STM32 firmware.

Defines structured command and telemetry message schemas, framing, and
checksum/CRC helpers.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class CommandType(str, Enum):
    """High-level command request types sent from PC to STM32."""

    HEARTBEAT = "HEARTBEAT"
    INHIBIT = "INHIBIT"
    STOP = "STOP"
    REQUEST_STATE = "REQUEST_STATE"
    MOTION_REQUEST = "MOTION_REQUEST"


@dataclass(frozen=True)
class CommandPacket:
    """Placeholder container for a command request sent to the STM32."""

    command: CommandType
    sequence_id: int
    payload: bytes = b""


def encode_command(packet: CommandPacket) -> bytes:
    """Encode a CommandPacket into wire bytes."""
    # TODO: Implement binary/framed protocol with header, length, sequence ID, and CRC.
    raise NotImplementedError("Protocol encoding is not yet implemented.")


def decode_telemetry(raw_frame: bytes) -> dict[str, object]:
    """Decode a raw telemetry frame received from the STM32."""
    # TODO: Verify framing and CRC; raise ValueError on invalid/corrupted frames.
    raise NotImplementedError("Protocol decoding is not yet implemented.")
