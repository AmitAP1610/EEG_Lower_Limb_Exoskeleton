"""Exercise the live Webots fault controls through the local Streamlit Agent API."""

import argparse
import csv
import json
from pathlib import Path
import time
from urllib.request import Request, urlopen


LOGS = Path(__file__).resolve().parents[1] / "logs"
TELEMETRY = LOGS / "webots_eeg_interlock_live.json"
HOLD_TOLERANCE_DEG = 1.0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8768)
    parser.add_argument("--fault", choices=("interrupt", "stale", "estop"), default="interrupt")
    args = parser.parse_args()
    endpoint = f"http://127.0.0.1:{args.port}/_stcore/agent/interact"
    trace = {}
    run_id = None

    def interact(payload, expected=None):
        request = Request(endpoint, json.dumps(payload).encode(), {"Content-Type": "application/json"})
        with urlopen(request, timeout=15) as response:
            result = json.load(response)
        if result["status"] != "ready":
            raise RuntimeError(str(result)[:3000])
        if expected and expected not in json.dumps(result, ensure_ascii=False):
            raise AssertionError(f"Dashboard did not show: {expected}")
        return result

    def observe():
        nonlocal run_id
        snapshot = json.loads(TELEMETRY.read_text(encoding="utf-8"))
        if not snapshot.get("interlock") or time.time() - snapshot["updated_at"] > 3:
            raise AssertionError("Waiting for fresh telemetry from the interlock controller")
        if run_id is None:
            run_id = snapshot["run_id"]
        elif snapshot["run_id"] != run_id:
            raise RuntimeError("The simulation restarted during the verification")
        trace.update((row["time_s"], row) for row in snapshot["samples"])
        return snapshot

    def wait_for(description, predicate, timeout=45):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            try:
                current = observe()
                if predicate(current):
                    print(f"Verified {description} at {current['samples'][-1]['time_s']:.2f} s", flush=True)
                    return current
            except (OSError, AssertionError, json.JSONDecodeError):
                pass
            time.sleep(.15)
        raise TimeoutError(description)

    def saw(snapshot, message):
        return any(message in event["message"] for event in snapshot["interlock"]["events"])

    start = wait_for("fresh armed simulation", lambda s: s["interlock"]["state"] == "Armed")
    if start["interlock"]["events"]:
        raise RuntimeError("Reload the Webots world to start a fresh verification")
    session = interact({"query_params": {"source": ["webots"]}}, "EEG fault tests")["session_id"]

    def click(action):
        interact({"session_id": session, "trigger": {"key": f"webots_{action}"}})

    reason = {"interrupt": "EEG stream interrupted", "stale": "Stale EEG data", "estop": "Emergency stop pressed"}[args.fault]
    click("estop_on_flexion" if args.fault == "estop" else args.fault)
    fault = wait_for("EEG fault during flexion", lambda s: s["interlock"]["reason"] == reason)
    fault_event = next(event for event in fault["interlock"]["events"] if event["message"] == reason)
    fault_time, held = fault_event["time_s"], fault_event["knee_deg"]
    assert 4 < held < 34
    interact({"session_id": session}, f"Stop reason: {reason}")
    if args.fault == "stale":
        assert fault_event["knee_moving"]
        assert .25 <= fault_event["eeg_sample_age_s"] < .28
        assert fault["interlock"]["eeg_status"] == "Stale"
        stale_samples = [r for r in fault["samples"] if r["time_s"] >= fault_time]
        assert stale_samples and all(r["eeg_packet_received"] for r in stale_samples)
        assert len({r["eeg_sample_time_s"] for r in stale_samples}) == 1
    if args.fault == "estop":
        assert fault_event["knee_moving"] and fault["interlock"]["estop_pressed"] and fault["interlock"]["eeg_available"]
        click("reset")
        wait_for("reset rejected while E-stop is pressed", lambda s: saw(s, "Reset rejected. Release the emergency stop first."))
        click("arm")
        wait_for("re-arm rejected while E-stop is pressed", lambda s: saw(s, "Re-arm rejected. Release the emergency stop"))
        click("release_estop")
        restored = wait_for("released E-stop still latched",
                            lambda s: not s["interlock"]["estop_pressed"] and s["interlock"]["state"] == "Stop latched")
        arm_rejected = "Re-arm rejected. Reset the emergency stop latch first."
    else:
        click("reset")
        wait_for("reset rejected while EEG is unavailable", lambda s: saw(s, "Reset rejected. Restore EEG first."))
        click("restore")
        restored = wait_for("restored EEG still latched", lambda s: s["interlock"]["eeg_available"] and s["interlock"]["state"] == "Stop latched")
        arm_rejected = "Re-arm rejected. Restore EEG and reset"
    interact({"session_id": session}, f"Stop reason: {reason}")
    click("arm")
    wait_for("re-arm rejected before reset", lambda s: saw(s, arm_rejected))
    wait_for(
        "an EEG request blocked after release or restoration",
        lambda s: any(r["time_s"] >= restored["samples"][-1]["time_s"]
                      and r["movement_request"] and not r["accepted_request"]
                      for r in s["samples"]),
    )
    click("reset")
    reset = wait_for("reset leaves controller disarmed", lambda s: s["interlock"]["state"] == "Disarmed")
    interact({"session_id": session}, "Stop reason: Reset complete. Re-arm required.")
    wait_for("knee still held after reset", lambda s: s["samples"][-1]["time_s"] >= reset["samples"][-1]["time_s"] + 2)
    click("arm")
    rearmed = wait_for("separate re-arm accepted", lambda s: saw(s, "Re-arm accepted."))
    arm_event = next(event for event in rearmed["interlock"]["events"] if "Re-arm accepted." in event["message"])
    arm_time = arm_event["time_s"]
    end = wait_for(
        "fresh request drives motion after re-arm",
        lambda s: any(r["time_s"] >= arm_time and r["accepted_request"]
                      and r["knee_deg"] > held + 5 for r in s["samples"]),
        timeout=75,
    )
    interact({"session_id": session}, "Re-arm accepted.")

    rows = [trace[key] for key in sorted(trace)]
    stopped = [row for row in rows if fault_time <= row["time_s"] < arm_time]
    assert stopped and all(row["accepted_request"] == 0 for row in stopped)
    drift = max(abs(row["knee_deg"] - held) for row in stopped)
    assert drift <= HOLD_TOLERANCE_DEG, f"Knee moved {drift:.2f}° while inhibited"
    stem = {"interrupt": "webots_eeg_fault", "stale": "webots_stale_eeg", "estop": "webots_estop"}[args.fault]
    with (LOGS / f"{stem}_trace.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = {"held_angle_deg": held, "max_inhibited_angle_change_deg": drift,
               "events": end["interlock"]["events"], "verified_dashboard_port": args.port}
    (LOGS / f"{stem}_result.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"PASS. Knee held at {held:.2f} degrees (max change {drift:.3f} degrees) until reset and re-arm.", flush=True)


if __name__ == "__main__":
    main()
