import pytest

from software.communication.protocol import BOOT, CommandPacket, CommandType, decode_command, encode_command
from software.control.virtual_stm32 import InProcessStm32Link, VirtualStm32


def test_command_fixture_and_corrupt_crc():
    frame = encode_command(CommandPacket(CommandType.HEARTBEAT, 0x1234, BOOT.pack(1)))
    assert frame[:12] == bytes.fromhex("45 58 01 01 34 12 04 00 01 00 00 00")
    assert decode_command(frame).sequence_id == 0x1234
    with pytest.raises(ValueError, match="CRC"):
        decode_command(frame[:-1] + bytes([frame[-1] ^ 1]))
    with pytest.raises(ValueError, match="length"):
        decode_command(frame[:-1])


def armed_link():
    controller = VirtualStm32()
    link = InProcessStm32Link(controller)
    assert link.status(0, 0)["state"] == "Disarmed"
    assert link.send(CommandType.HEARTBEAT, 0, 0) == "Accepted"
    assert link.send(CommandType.ARM, 0, 0) == "Accepted"
    return controller, link


def test_motion_packets_do_not_refresh_watchdog():
    controller, link = armed_link()
    assert link.send(CommandType.MOTION_REQUEST, 100, 2, 38) == "Accepted"
    assert controller.receive(link.last_motion_frame, 101, 2) == "Duplicate or old sequence"
    assert link.send(CommandType.MOTION_REQUEST, 299, 15, 38) == "Accepted"
    assert controller.tick(300, 16)
    assert link.status(300, 16)["reason"] == "Heartbeat lost"
    assert link.send(CommandType.MOTION_REQUEST, 301, 16, 38) == "Motion inhibited"
    assert link.send(CommandType.HEARTBEAT, 302, 16) == "Accepted"
    assert link.send(CommandType.ARM, 303, 16) != "Accepted"
    assert link.send(CommandType.RESET, 304, 16) == "Accepted"
    assert link.status(304, 16)["state"] == "Disarmed"
    assert link.send(CommandType.ARM, 305, 16) == "Accepted"


def test_restart_rejects_previous_boot_frames():
    controller, link = armed_link()
    assert link.send(CommandType.MOTION_REQUEST, 1, 0, 38) == "Accepted"
    previous_frame = link.last_motion_frame
    controller.restart(2, 6.125)
    assert controller.receive(previous_frame, 2, 6.125) == "Wrong boot ID"
    state = link.status(2, 6.125)
    assert state["boot_id"] == 2 and state["heartbeat_age_ms"] is None
    assert state["target_deg"] == 6.125 and state["reason"] == "Virtual STM32 restarted"
    assert link.send(CommandType.RESET, 3, 6.125) != "Accepted"
    assert link.send(CommandType.HEARTBEAT, 4, 6.125) == "Accepted"
    assert link.send(CommandType.RESET, 5, 6.125) == "Accepted"
    assert link.send(CommandType.MOTION_REQUEST, 6, 6.125, 38) == "Motion inhibited"
    assert link.send(CommandType.ARM, 7, 6.125) == "Accepted"
    assert link.send(CommandType.MOTION_REQUEST, 8, 6.125, 39) == "Angle outside simulation limits"
