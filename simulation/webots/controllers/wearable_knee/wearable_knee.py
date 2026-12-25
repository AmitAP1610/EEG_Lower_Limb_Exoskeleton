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
OUTPUT = ROOT / "logs" / "webots_eeg_comparison_live.json"
EEG_BUNDLE = ROOT / "data" / "processed" / "webots_recorded_eeg.json"
FLEXION_DEG = 38.0

sys.path.insert(0, str(ROOT))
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
            eeg, score, request_active, recording_time = replay.sample_at(sim_time)
            target_deg = FLEXION_DEG if request_active else 0.0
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
                    "knee_deg": math.degrees(encoder.getValue()),
                    "thigh_deg": inclination_deg(thigh),
                    "shank_deg": inclination_deg(shank),
                    "heel_contact": heel.getValue(),
                    "forefoot_contact": forefoot.getValue(),
                    "eeg_uv": eeg,
                    "eeg_foot_score": score,
                    "recording_time_s": recording_time,
                    "movement_request": int(request_active),
                }
                if all(math.isfinite(value) for value in sample.values()):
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
