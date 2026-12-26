"""Drive the simulated knee and publish a bounded local telemetry snapshot."""

from collections import deque
import json
import math
import os
from pathlib import Path
import sys
import time
from uuid import uuid4

from controller import Supervisor


ROOT = Path(__file__).resolve().parents[4]
OUTPUT = ROOT / "logs" / "webots_eeg_interlock_live.json"
EEG_BUNDLE = ROOT / "data" / "processed" / "webots_recorded_eeg.json"
FLEXION_DEG = 38.0

sys.path.insert(0, str(ROOT))
from software.control.simulated_eeg_interlock import COMMAND_ROOT, EEG_STALE_AFTER_S, SimulatedEegInterlock
from software.control.virtual_stm32 import Stm32Experiment
from software.eeg_processing.classification.recorded_eeg import RecordedReplay


def inclination_deg(imu):
    """Project the IMU's local +Z axis onto the sagittal (Y/Z) plane."""
    x, y, z, w = imu.getQuaternion()
    return math.degrees(math.atan2(2 * (y * z - w * x), 1 - 2 * (x * x + y * y)))


def main():
    robot = Supervisor()
    step_ms = int(robot.getBasicTimeStep())
    motor = robot.getDevice("knee_motor")
    motor.setVelocity(1.0)
    motor.setPosition(0.0)
    try:
        bundle = json.loads(EEG_BUNDLE.read_text(encoding="utf-8"))
        replay = RecordedReplay(bundle)
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(f"Recorded EEG unavailable. Run python -m scripts.prepare_webots_eeg. {error}", file=sys.stderr)
        return
    encoder = robot.getDevice("knee_encoder")
    thigh = robot.getDevice("thigh_imu")
    shank = robot.getDevice("shank_imu")
    heel = robot.getDevice("heel_contact")
    forefoot = robot.getDevice("forefoot_contact")
    for sensor in (encoder, thigh, shank, heel, forefoot):
        sensor.enable(step_ms)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    run_id = uuid4().hex
    inbox = COMMAND_ROOT / run_id
    inbox.mkdir(parents=True, exist_ok=True)
    interlock = SimulatedEegInterlock()
    stm = Stm32Experiment()
    events = deque(maxlen=20)
    previous_angle = 0.0
    source_time = None
    frozen_packet = None
    next_command_check = 0.0
    temporary = OUTPUT.with_suffix(f".{run_id}.tmp")
    samples = deque(maxlen=384)
    next_sample = 0.0
    next_publish = 0.0
    capture_setting = os.environ.get("EXO_WEBOTS_CAPTURE_DIR")
    capture = Path(capture_setting) if capture_setting else None
    if capture:
        capture.mkdir(parents=True, exist_ok=True)
    frame = 0
    capture_start = None
    try:
        while robot.step(step_ms) != -1:
            sim_time = robot.getTime()
            now_ms = round(sim_time * 1000)
            angle = math.degrees(encoder.getValue())
            if sim_time >= next_command_check and math.isfinite(angle):
                next_command_check = sim_time + 0.05
                for command_path in sorted(inbox.glob("*.json")):
                    try:
                        command = json.loads(command_path.read_text(encoding="utf-8"))
                        if not 0 <= time.time() - command["sent_at"] <= 8:
                            continue
                        action = command["action"]
                        if action in stm.ACTIONS:
                            if stm.command(action, now_ms, angle, interlock.armed and interlock.eeg_available):
                                replay.restart_at(sim_time)
                            continue
                        was_available, was_armed = interlock.eeg_available, interlock.armed
                        message = interlock.command(action, angle)
                        if (not was_available and interlock.eeg_available) or (not was_armed and interlock.armed):
                            replay.restart_at(sim_time)
                        if not was_available and interlock.eeg_available:
                            frozen_packet = None
                        events.append({"time_s": sim_time, "knee_deg": angle, "message": message})
                    except (ValueError, TypeError, KeyError):
                        pass
                    finally:
                        command_path.unlink(missing_ok=True)
            eeg = score = recording_time = None
            request_active = False
            if frozen_packet is not None:
                eeg, score, request_active, recording_time = frozen_packet
            elif interlock.eeg_available:
                eeg, score, request_active, recording_time = replay.sample_at(sim_time)
                source_time = sim_time
            moving_up = angle > previous_angle + 0.1
            if interlock.pending_fault and request_active and moving_up:
                if interlock.pending_fault == "estop_on_flexion" and 10 < angle < 30:
                    message = interlock.press_estop(angle)
                    events.append({"time_s": sim_time, "knee_deg": angle, "message": message,
                                   "knee_moving": moving_up})
                elif interlock.pending_fault == "interrupt" and 4 < angle < 34:
                    interlock.stop(angle, "EEG stream interrupted")
                    events.append({"time_s": sim_time, "knee_deg": angle, "message": interlock.stop_reason})
                    eeg = score = recording_time = source_time = None
                elif interlock.pending_fault == "stale" and 4 < angle < 16:
                    interlock.pending_fault = None
                    frozen_packet = (eeg, score, request_active, recording_time)
                    events.append({"time_s": sim_time, "knee_deg": angle, "message": "EEG packets repeating the same sample timestamp."})
            eeg_age = sim_time - source_time if source_time is not None else None
            if interlock.eeg_available and eeg_age is not None and eeg_age >= EEG_STALE_AFTER_S:
                interlock.stop(angle, "Stale EEG data")
                events.append({"time_s": sim_time, "knee_deg": angle, "message": interlock.stop_reason,
                               "eeg_sample_age_s": eeg_age, "knee_moving": moving_up})
            if not interlock.eeg_available:
                request_active = False
            previous_angle = angle
            pc_request = interlock.armed and not interlock.estop_pressed and interlock.eeg_available and request_active
            if pc_request:
                interlock.hold_deg = None
            stm_state = stm.step(now_ms, angle, pc_request,
                                 not interlock.armed or interlock.hold_deg is not None, moving_up)
            target_deg = stm.mcu.target_deg
            accepted = pc_request and stm_state["state"] == "Armed" and target_deg == FLEXION_DEG
            target = math.radians(target_deg)
            motor.setPosition(target)
            if capture and capture_start is None and request_active:
                capture_start = sim_time
            if capture and capture_start is not None and frame < 100 and sim_time >= capture_start + frame * 0.08:
                robot.exportImage(str(capture / f"knee-{frame:03d}.png"), 90)
                frame += 1
            if sim_time >= next_sample:
                next_sample = sim_time + 0.032 - 1e-9
                sample = {
                    "time_s": sim_time,
                    "target_deg": target_deg,
                    "knee_deg": angle,
                    "thigh_deg": inclination_deg(thigh),
                    "shank_deg": inclination_deg(shank),
                    "heel_contact": heel.getValue(),
                    "forefoot_contact": forefoot.getValue(),
                    "eeg_uv": eeg,
                    "eeg_foot_score": score,
                    "recording_time_s": recording_time,
                    "movement_request": int(request_active),
                    "accepted_request": int(accepted),
                    "eeg_available": int(interlock.eeg_available),
                    "armed": int(interlock.armed),
                    "stop_latched": int(interlock.fault_latched),
                    "estop_pressed": int(interlock.estop_pressed),
                    "eeg_packet_received": int(source_time is not None),
                    "eeg_sample_time_s": source_time,
                    "eeg_sample_age_s": eeg_age,
                    "stm32_boot_id": stm_state["boot_id"],
                    "stm32_armed": int(stm_state["state"] == "Armed"),
                    "stm32_heartbeat_age_ms": stm_state["heartbeat_age_ms"],
                    "stm32_rejected_motion": stm.rejected_motion,
                }
                if all(value is None or math.isfinite(value) for value in sample.values()):
                    samples.append(sample)

            now = time.monotonic()
            if samples and now >= next_publish:
                next_publish = now + 0.25
                temporary.write_text(
                    json.dumps({
                        "version": 1,
                        "source": "webots",
                        "run_id": run_id,
                        "recording": replay.recording,
                        "detector": bundle.get("detector", "Recorded EEG baseline"),
                        "stm32": {**stm_state, "pending": stm.pending,
                                  "heartbeat_suppressed": stm.heartbeat_suppressed,
                                  "rejected_motion": stm.rejected_motion, "events": list(stm.events)},
                        "interlock": {
                            "state": interlock.state,
                            "reason": interlock.stop_reason,
                            "estop_pressed": interlock.estop_pressed,
                            "eeg_available": interlock.eeg_available,
                            "interrupt_pending": interlock.pending_fault is not None,
                            "eeg_status": "Fresh" if interlock.eeg_available else ("Stale" if frozen_packet else "Interrupted"),
                            "eeg_sample_age_s": eeg_age,
                            "events": list(events),
                        },
                        "updated_at": time.time(),
                        "samples": list(samples),
                    }, allow_nan=False),
                    encoding="utf-8",
                )
                try:
                    temporary.replace(OUTPUT)
                except PermissionError:
                    # A dashboard read can briefly lock the destination on Windows.
                    pass
    finally:
        temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
