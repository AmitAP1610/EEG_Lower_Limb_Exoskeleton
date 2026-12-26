"""Run the two virtual STM32 link tests through a local Streamlit dashboard."""

import argparse
import csv
import json
from pathlib import Path
import time
from urllib.request import Request, urlopen


LOGS = Path(__file__).resolve().parents[1] / "logs"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8772)
    args = parser.parse_args()
    url = f"http://127.0.0.1:{args.port}/_stcore/agent/interact"
    path = LOGS / "webots_eeg_interlock_live.json"
    trace = {}
    run_id = None

    def dashboard(payload, expected):
        request = Request(url, json.dumps(payload).encode(), {"Content-Type": "application/json"})
        with urlopen(request, timeout=20) as response:
            result = json.load(response)
        if result.get("status") != "ready" or (expected and expected not in json.dumps(result)):
            raise AssertionError(f"Dashboard did not show {expected!r}")
        return result

    def observe():
        nonlocal run_id
        data = json.loads(path.read_text(encoding="utf-8"))
        if "stm32" not in data or time.time() - data["updated_at"] > 3:
            return None
        run_id = run_id or data["run_id"]
        if run_id != data["run_id"]:
            raise RuntimeError("Webots restarted during the test")
        trace.update((row["time_s"], row) for row in data["samples"])
        return data["stm32"], data["samples"][-1]["time_s"]

    def wait(label, condition, timeout=70):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            try:
                current = observe()
                if current and condition(*current):
                    print(f"{label}: {current[1]:.2f} s", flush=True)
                    return current
            except (FileNotFoundError, PermissionError):
                pass
            time.sleep(.15)
        raise TimeoutError(label)

    def event_at(state, message, after):
        return next((e for e in state["events"] if e["time_s"] > after and message in e["message"]), None)

    start, _ = wait("Virtual STM32 running", lambda s, t: s["state"] == "Armed")
    session = dashboard({"query_params": {"source": ["webots"]}}, "Virtual STM32 link tests")["session_id"]

    def click(action):
        dashboard({"session_id": session, "trigger": {"key": f"webots_{action}"}}, None)

    def run_case(action, reason):
        initial, baseline_time = wait("Ready to inject the next fault", lambda s, t: s["state"] == "Armed")
        click(action)
        fault, _ = wait(reason, lambda s, t: s["reason"] == reason and bool(event_at(s, reason, baseline_time)))
        event = event_at(fault, reason, baseline_time)
        assert event["knee_moving"]
        dashboard({"session_id": session}, f"STM32 stop reason: {reason}")
        fault_time = event["time_s"]
        if action == "link_loss":
            assert 300 <= event["heartbeat_age_ms"] <= 316 and fault["boot_id"] == initial["boot_id"]
            wait("Motion frames rejected with heartbeat missing",
                 lambda s, t: s["rejected_motion"] > initial["rejected_motion"])
            click("link_reset")
            wait("Reset rejected before heartbeat recovery", lambda s, t: bool(event_at(s, "STM32 reset rejected", fault_time)))
            click("link_restore")
            wait("Heartbeat restored but stop still latched",
                 lambda s, t: s["state"] == "Stop latched" and s["heartbeat_age_ms"] is not None
                 and s["heartbeat_age_ms"] < 80 and not s["heartbeat_suppressed"])
        else:
            assert fault["boot_id"] == initial["boot_id"] + 1
            _, _ = wait("Old motion frame rejected by new boot ID",
                        lambda s, t: (event_at(s, "Pre-restart motion frame rejected", fault_time - .001) or {}).get("frame_result") == "Wrong boot ID")
        click("link_arm")
        wait("Re-arm rejected before reset", lambda s, t: bool(event_at(s, "STM32 re-arm rejected", fault_time)))
        click("link_reset")
        _, reset_seen = wait("Reset leaves the STM32 disarmed",
                             lambda s, t: s["state"] == "Disarmed" and bool(event_at(s, "STM32 reset accepted", fault_time)))
        wait("Knee remains held after reset", lambda s, t: s["state"] == "Disarmed" and t >= reset_seen + 1)
        click("link_arm")
        armed, _ = wait("Separate re-arm accepted", lambda s, t: bool(event_at(s, "STM32 re-arm accepted", fault_time)))
        arm_time = event_at(armed, "STM32 re-arm accepted", fault_time)["time_s"]
        held = event["knee_deg"]
        _, motion_seen = wait("Fresh EEG request drives motion",
                              lambda s, t: any(r["time_s"] >= arm_time and r["accepted_request"]
                                               and r["knee_deg"] > held + 4 for r in trace.values()))
        rows = [r for t, r in trace.items() if fault_time <= t < arm_time]
        assert rows and not any(r["accepted_request"] or r["stm32_armed"] for r in rows)
        drift = max(abs(r["knee_deg"] - held) for r in rows)
        assert drift <= 1, f"Unexpected movement during hold: {drift:.3f} degrees"
        print(f"PASS {reason}: held {held:.2f}°, maximum inhibited change {drift:.3f}°", flush=True)
        return dict(reason=reason, held_deg=held, max_hold_change_deg=drift, fault=event,
                    rearm_s=arm_time, movement_seen_s=motion_seen, boot_before=initial["boot_id"], boot_after=fault["boot_id"])

    results = [run_case("link_loss", "Heartbeat lost"), run_case("link_restart", "Virtual STM32 restarted")]
    rows = [trace[t] for t in sorted(trace)]
    with (LOGS / "webots_stm32_trace.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (LOGS / "webots_stm32_result.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    dashboard({"session_id": session}, "Virtual STM32 restarted")


if __name__ == "__main__":
    main()
