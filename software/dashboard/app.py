"""Simulation dashboard for the first laptop-only prototype stage."""

from __future__ import annotations

import json
from pathlib import Path
import time

import numpy as np
import pandas as pd
import streamlit as st

from software.control.simulated_eeg_interlock import ESTOP_REASON, send_fault_command
from software.gait_analysis.metrics.gait_metrics import calculate_gait_metrics
from software.gait_analysis.metrics.gait_metrics import GaitMetricsSummary


TELEMETRY_COLUMNS = {
    "Time (s)",
    "Knee angle (deg)",
    "Thigh IMU (deg)",
    "Shank IMU (deg)",
    "Heel pressure (a.u.)",
    "Forefoot pressure (a.u.)",
    "EEG sample (a.u.)",
}

PROJECT_ROOT = Path(__file__).resolve().parents[2]
WEBOTS_FILE = PROJECT_ROOT / "logs" / "webots_eeg_interlock_live.json"
EEG_COMPARISON_FILE = PROJECT_ROOT / "data" / "processed" / "webots_eeg_comparison.json"
WEBOTS_FIELDS = {
    "time_s": "Simulation time (s)",
    "target_deg": "Knee target (deg)",
    "knee_deg": "Measured knee angle (deg)",
    "thigh_deg": "Thigh inclination (deg)",
    "shank_deg": "Shank inclination (deg)",
    "heel_contact": "Heel contact",
    "forefoot_contact": "Forefoot contact",
}
WEBOTS_EEG_FIELDS = {
    "eeg_uv": "Recorded Cz EEG (µV)",
    "eeg_foot_score": "Feet imagery score",
    "recording_time_s": "Recording time (s)",
    "movement_request": "Movement request (0/1)",
}
WEBOTS_FAULT_FIELDS = {
    "accepted_request": "Accepted movement request (0/1)",
    "eeg_available": "EEG available (0/1)",
    "armed": "Controller armed (0/1)",
    "stop_latched": "Stop latched (0/1)",
}
WEBOTS_FRESHNESS_FIELDS = {
    "eeg_packet_received": "EEG packet received (0/1)",
    "eeg_sample_time_s": "EEG sample timestamp (s)",
    "eeg_sample_age_s": "EEG sample age (s)",
}
WEBOTS_STM32_FIELDS = {
    "stm32_boot_id": "STM32 boot ID",
    "stm32_armed": "STM32 armed (0/1)",
    "stm32_heartbeat_age_ms": "STM32 heartbeat age (ms)",
    "stm32_rejected_motion": "Rejected STM32 movement requests",
}


def render_virtual_stm32(snapshot, stale: bool) -> None:
    stm = snapshot.get("stm32")
    if stm is None:
        return
    st.subheader("Virtual STM32 link tests")
    age = stm["heartbeat_age_ms"]
    heartbeat = "Waiting" if age is None else f"{age} ms since the last heartbeat"
    st.write(f"Controller **{stm['state']}** · Boot **{stm['boot_id']}** · {heartbeat}")
    if stm["reason"]:
        st.warning(f"STM32 stop reason: {stm['reason']}")
    if stm["pending"]:
        st.info("Waiting for the next knee flexion to trigger the link test.")
    if stm["heartbeat_suppressed"]:
        st.write("Host heartbeat transmission is paused.")
    controls = (
        ("link_loss", "Lose heartbeat on flexion"), ("link_restore", "Restore heartbeat"),
        ("link_restart", "Restart STM32 on flexion"), ("link_reset", "Reset STM32 stop"),
        ("link_arm", "Re-arm STM32"),
    )
    for column, (action, label) in zip(st.columns(len(controls)), controls):
        if column.button(label, key=f"webots_{action}", disabled=stale):
            try:
                send_fault_command(snapshot["run_id"], action)
            except (OSError, ValueError) as error:
                st.error(f"Could not send simulation command. {error}")
    if stm["events"]:
        last = stm["events"][-1]
        st.write(f"Latest STM32 event at **{last['time_s']:.2f} s** · {last['message']}")
        with st.expander("STM32 test history", expanded=True):
            for event in reversed(stm["events"]):
                st.write(f"{event['time_s']:.2f} s · {event['knee_deg']:.1f}° · {event['message']}")


def render_webots_fault_controls(snapshot, stale: bool) -> None:
    interlock = snapshot.get("interlock")
    if interlock is None:
        return
    st.subheader("EEG fault tests")
    status = interlock.get("eeg_status", "Fresh" if interlock["eeg_available"] else "Interrupted")
    age = interlock.get("eeg_sample_age_s")
    age_text = f" · sample age **{age * 1000:.0f} ms**" if age is not None else ""
    st.write(f"Controller **{interlock['state']}** · EEG **{status}**{age_text}")
    if interlock["reason"]:
        st.warning(f"Stop reason: {interlock['reason']}")
    if interlock["interrupt_pending"]:
        st.info("Waiting for the next knee flexion to trigger the scheduled stop test.")
    controls = (
        ("interrupt", "Interrupt on next flexion"),
        ("stale", "Freeze EEG on next flexion"),
        ("restore", "Restore EEG"),
        ("reset", "Reset stop"),
        ("arm", "Re-arm"),
    )
    if "estop_pressed" in interlock:
        st.write(f"Simulated E-stop **{'Pressed' if interlock['estop_pressed'] else 'Released'}**")
        controls += (
            ("estop", "Press E-stop now"),
            ("estop_on_flexion", "E-stop on next flexion"),
            ("release_estop", "Release E-stop"),
        )
    columns = [*st.columns(5), *st.columns(3)] if len(controls) > 5 else st.columns(5)
    for column, (action, label) in zip(columns, controls):
        if column.button(label, key=f"webots_{action}", disabled=stale):
            try:
                send_fault_command(snapshot["run_id"], action)
            except (OSError, ValueError) as error:
                st.error(f"Could not send simulation command. {error}")
    if interlock["events"]:
        event = interlock["events"][-1]
        st.write(f"Latest event at **{event['time_s']:.2f} s** · {event['message']}")
        last_stop = next((item for item in reversed(interlock["events"])
                          if item["message"] in {"Stale EEG data", "EEG stream interrupted", ESTOP_REASON}), None)
        if last_stop and not interlock["reason"]:
            st.caption(f"Last stop reason: {last_stop['message']} at {last_stop['time_s']:.2f} s")
        with st.expander("EEG fault test history"):
            for event in reversed(interlock["events"]):
                st.write(f"{event['time_s']:.2f} s · {event['knee_deg']:.1f}° · {event['message']}")


def render_webots_telemetry() -> None:
    """Read one complete simulator snapshot and show its age and recent samples."""
    try:
        snapshot = json.loads(WEBOTS_FILE.read_text(encoding="utf-8"))
        if snapshot["version"] != 1 or snapshot["source"] != "webots":
            raise ValueError("Incompatible telemetry format")
        age = time.time() - float(snapshot["updated_at"])
        stream = pd.DataFrame(snapshot["samples"])
        has_eeg = set(WEBOTS_EEG_FIELDS) <= set(stream.columns)
        has_fault = set(WEBOTS_FAULT_FIELDS) <= set(stream.columns)
        has_freshness = set(WEBOTS_FRESHNESS_FIELDS) <= set(stream.columns)
        has_stm32 = set(WEBOTS_STM32_FIELDS) <= set(stream.columns)
        fields = WEBOTS_FIELDS | WEBOTS_EEG_FIELDS if has_eeg else WEBOTS_FIELDS
        if has_fault:
            fields = fields | WEBOTS_FAULT_FIELDS
        if has_freshness:
            fields = fields | WEBOTS_FRESHNESS_FIELDS
        if has_stm32:
            fields = fields | WEBOTS_STM32_FIELDS
        if "estop_pressed" in stream.columns:
            fields = fields | {"estop_pressed": "E-stop pressed (0/1)"}
        stream = stream[list(fields)]
        stream = stream.apply(pd.to_numeric, errors="raise")
        gap_fields = ["eeg_uv", "eeg_foot_score", "recording_time_s"] if has_eeg and has_fault else []
        freshness_gaps = ["eeg_sample_time_s", "eeg_sample_age_s"] if has_freshness else []
        optional_age = ["stm32_heartbeat_age_ms"] if has_stm32 else []
        required = stream.drop(columns=gap_fields + freshness_gaps + optional_age)
        if stream.empty or not np.isfinite(required.to_numpy()).all() or not np.isfinite(age):
            raise ValueError("Invalid telemetry samples")
        if gap_fields and not np.isfinite(stream.loc[stream["eeg_available"] == 1, gap_fields].to_numpy()).all():
            raise ValueError("Available EEG samples must be finite")
        if freshness_gaps and not np.isfinite(stream.loc[stream["eeg_packet_received"] == 1, freshness_gaps].to_numpy()).all():
            raise ValueError("Received EEG packets must have a finite timestamp and age")
    except FileNotFoundError:
        st.info("Waiting for Webots. Open wearable_knee.wbt and press Play.")
        return
    except PermissionError:
        st.info("Refreshing the Webots telemetry snapshot.")
        return
    except (OSError, ValueError, TypeError, KeyError) as error:
        st.error(f"Could not read Webots telemetry. {error}")
        return

    stream = stream.rename(columns=fields)
    latest = stream.iloc[-1]
    if age > 3:
        st.warning("Webots telemetry is stale. The charts show the last received values.")
    else:
        st.success(f"Receiving Webots telemetry · simulation time {latest['Simulation time (s)']:.2f} s")
    render_virtual_stm32(snapshot, stale=age > 3)
    render_webots_fault_controls(snapshot, stale=age > 3)
    knee, thigh, shank = st.columns(3)
    knee.metric("Measured knee angle", f"{latest['Measured knee angle (deg)']:.1f}°")
    thigh.metric("Thigh inclination", f"{latest['Thigh inclination (deg)']:.1f}°")
    shank.metric("Shank inclination", f"{latest['Shank inclination (deg)']:.1f}°")
    st.write(
        f"Heel contact **{'Yes' if latest['Heel contact'] else 'No'}** · "
        f"Forefoot contact **{'Yes' if latest['Forefoot contact'] else 'No'}**"
    )
    if has_eeg:
        request = bool(latest["Movement request (0/1)"])
        eeg_available = not has_fault or bool(latest["EEG available (0/1)"])
        position_label = f"recording time {latest['Recording time (s)']:.2f} s" if eeg_available else "recording signal unavailable"
        st.caption(
            f"{snapshot.get('recording', 'Recorded EEG')} · "
            f"{position_label}"
        )
        st.caption(snapshot.get("detector", "Recorded EEG detector"))
        request_label = ("Detected" if request else "Idle") if eeg_available else "Unavailable"
        st.write(f"EEG movement request **{request_label}**")
        waveform, decision = st.columns(2)
        with waveform:
            st.line_chart(
                stream, x="Simulation time (s)", y="Recorded Cz EEG (µV)",
                height=220, alt="Recorded Cz EEG waveform during replay",
            )
        with decision:
            decision_series = ["Feet imagery score", "Movement request (0/1)"]
            if has_fault:
                decision_series.append("Accepted movement request (0/1)")
            st.line_chart(
                stream, x="Simulation time (s)", y=decision_series,
                height=220, alt="Classifier score, detected requests, and requests accepted by Webots",
            )
    else:
        st.info("Recorded EEG telemetry is unavailable in this run. Reload Webots with the prepared EEG recording.")
    st.line_chart(
        stream, x="Simulation time (s)", y=list(WEBOTS_FIELDS.values())[1:5],
        alt="Knee target, measured joint angle, and virtual thigh and shank inclinations",
    )
    st.line_chart(
        stream, x="Simulation time (s)", y=["Heel contact", "Forefoot contact"],
        height=180, alt="Virtual heel and forefoot contacts, where one means contact",
    )
    st.download_button(
        "Download Webots window as CSV",
        stream.to_csv(index=False).encode("utf-8"), "webots_knee_telemetry.csv", "text/csv",
        key="download_webots",
    )


def render_eeg_comparison() -> None:
    """Show held-out evaluation separately from the live replay."""
    try:
        report = json.loads(EEG_COMPARISON_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return
    except (OSError, ValueError):
        st.warning("The saved EEG comparison could not be read.")
        return
    with st.expander("Held-out EEG evaluation", expanded=True):
        st.caption(
            "Four participants, one held-out run each. Each person's model uses two separate "
            "calibration runs. False request starts are new requests that begin during a labelled non-feet period."
        )
        groups = {"All held-out runs": report["pooled"], **report["participants"]}
        rows = [
            {
                "Recording group": group,
                "Detector": label.title(),
                "Balanced accuracy": f"{result['balanced_accuracy']:.1%}",
                "False-positive windows": result["fp"],
                "False-positive rate": f"{result['false_positive_rate']:.1%}",
                "False request starts": result.get("false_request_onsets"),
                "Missed feet windows": result["fn"],
            }
            for group, results in groups.items()
            for label, result in results.items()
        ]
        st.dataframe(
            pd.DataFrame(rows), hide_index=True,
            alt="Baseline and candidate accuracy, false positives, and misses by held-out recording group",
        )


def make_sample_stream(sample_id: int) -> pd.DataFrame:
    """Create repeatable synthetic signals for UI and software development."""
    time_s = np.linspace(0.0, 5.0, 101)
    phase = sample_id * 0.35
    gait_cycle = 2 * np.pi * time_s / 2.0 + phase
    knee_angle = 30.0 + 25.0 * np.sin(gait_cycle)
    return pd.DataFrame(
        {
            "Time (s)": time_s,
            "Knee angle (deg)": knee_angle,
            "Thigh IMU (deg)": 12.0 * np.sin(gait_cycle - 0.45),
            "Shank IMU (deg)": 18.0 * np.sin(gait_cycle + 0.35),
            "Heel pressure (a.u.)": (np.sin(gait_cycle + 0.6) > 0.25).astype(float),
            "Forefoot pressure (a.u.)": (np.sin(gait_cycle - 0.7) > 0.2).astype(float),
            "EEG sample (a.u.)": 0.45 * np.sin(2 * np.pi * 1.2 * time_s + phase)
            + 0.12 * np.sin(2 * np.pi * 3.1 * time_s),
        }
    )


def metrics_from_stream(stream: pd.DataFrame) -> GaitMetricsSummary:
    """Detect simple contact transitions and summarize a telemetry sample."""
    events: list[dict[str, object]] = []
    heel = stream["Heel pressure (a.u.)"].to_numpy() > 0.5
    time_s = stream["Time (s)"].to_numpy()
    for index, contact in enumerate(heel):
        previous = heel[index - 1] if index else False
        if contact and not previous:
            events.append({"type": "heel_strike", "time_sec": float(time_s[index])})
        elif previous and not contact:
            events.append({"type": "toe_off", "time_sec": float(time_s[index])})
        events.append(
            {
                "type": "knee_angle",
                "time_sec": float(time_s[index]),
                "angle_deg": float(stream["Knee angle (deg)"].iloc[index]),
            }
        )
    return calculate_gait_metrics(events)


def render_dashboard() -> None:
    """Render synthetic telemetry and simulated fault gating."""
    st.set_page_config(
        page_title="EEG Lower-Limb Exoskeleton Dashboard",
        layout="wide",
    )
    st.title("EEG-Controlled Lower-Limb Exoskeleton")
    source = st.sidebar.radio(
        "Telemetry source",
        ["Synthetic or CSV replay", "Webots live"],
        index=1 if st.query_params.get("source") == "webots" else 0,
        key="telemetry_source",
    )
    if source == "Webots live":
        st.caption("Virtual knee encoder, thigh and shank IMUs, and binary insole contact sensors.")
        st.caption("The Python controller classifies replayed EEG windows and requests virtual knee flexion.")
        st.fragment(run_every=0.5)(render_webots_telemetry)()
        render_eeg_comparison()
        return

    st.caption(
        "Laptop simulation | Sample signals only; no physical sensors or motor are connected"
    )

    st.warning(
        "Simulation only. Values below are generated examples, not measured EEG or gait data. "
        "This page cannot control a motor."
    )

    if "sample_id" not in st.session_state:
        st.session_state.sample_id = 0

    with st.sidebar:
        st.header("Simulation controls")
        fault_case = st.selectbox(
            "Simulated system condition",
            [
                "Healthy sample",
                "Communication lost",
                "Invalid sensor data",
                "Joint limit reached",
                "Over-current detected",
                "E-stop active",
            ],
            key="fault_case",
        )
        if st.button("Generate next sample", key="next_sample"):
            st.session_state.sample_id += 1
        st.caption(f"Sample number: {st.session_state.sample_id + 1}")
        uploaded = st.file_uploader("Replay a saved simulation CSV", type=["csv"])

    stream = make_sample_stream(st.session_state.sample_id)
    if uploaded is not None:
        try:
            replay = pd.read_csv(uploaded)
            missing = TELEMETRY_COLUMNS - set(replay.columns)
            if missing:
                st.error("Replay file is missing required columns: " + ", ".join(sorted(missing)))
            elif replay.empty or not replay[list(TELEMETRY_COLUMNS)].apply(
                lambda column: pd.to_numeric(column, errors="coerce")
            ).notna().all().all():
                st.error("Replay CSV must contain numeric telemetry values and at least one row.")
            else:
                stream = replay
                st.info(f"Replaying uploaded simulation: {uploaded.name}")
        except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError) as error:
            st.error(f"Could not read this CSV: {error}")

    metrics = metrics_from_stream(stream)
    comms_ok = fault_case != "Communication lost"
    sensors_valid = fault_case != "Invalid sensor data"
    stm32_ready = fault_case == "Healthy sample"
    estop_active = fault_case == "E-stop active"
    safe = comms_ok and sensors_valid and stm32_ready and not estop_active

    if safe:
        st.success("Simulated software checks pass. No motor is connected or enabled.")
    else:
        st.error(f"Simulated safety state: INHIBITED — {fault_case}.")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.subheader("Sample sensor values")
        st.metric("Knee angle", f"{stream['Knee angle (deg)'].iloc[-1]:.1f}°")
        st.metric("Heel contact", "Yes" if stream["Heel pressure (a.u.)"].iloc[-1] else "No")
        st.metric("Forefoot contact", "Yes" if stream["Forefoot pressure (a.u.)"].iloc[-1] else "No")
    with col2:
        st.subheader("EEG demo signal")
        st.line_chart(
            stream,
            x="Time (s)",
            y="EEG sample (a.u.)",
            height=190,
            alt="Synthetic EEG-like demonstration signal over five seconds",
        )
        st.info("Classifier: not connected. This generated signal has no intent prediction.")
    with col3:
        st.subheader("Simulated gait summary")
        st.metric(
            "Cadence",
            f"{metrics.cadence_spm:.1f} steps/min"
            if metrics.cadence_spm is not None
            else "Not available",
        )
        st.metric(
            "Stride time",
            f"{metrics.stride_time_sec:.2f} s"
            if metrics.stride_time_sec is not None
            else "Not available",
        )
        st.metric(
            "Knee range of motion",
            f"{metrics.knee_rom_deg:.1f}°"
            if metrics.knee_rom_deg is not None
            else "Not available",
        )
        st.metric(
            "Stance ratio",
            f"{metrics.stance_ratio:.2f}"
            if metrics.stance_ratio is not None
            else "Not available",
        )

    st.subheader("Software safety inputs")
    safety_col1, safety_col2 = st.columns(2)
    with safety_col1:
        st.write(f"Communication available: **{'Yes' if comms_ok else 'No'}**")
        st.write(f"Sample sensors valid: **{'Yes' if sensors_valid else 'No'}**")
        st.write(f"Simulated controller ready: **{'Yes' if stm32_ready else 'No'}**")
        st.write(f"Simulated E-stop active: **{'Yes' if estop_active else 'No'}**")
    with safety_col2:
        st.metric("Software request state", "INHIBIT" if not safe else "NO REQUEST")

    st.subheader("Simulated knee and IMU signals")
    st.line_chart(
        stream,
        x="Time (s)",
        y=["Knee angle (deg)", "Thigh IMU (deg)", "Shank IMU (deg)"],
        height=320,
        alt="Synthetic knee angle and thigh and shank IMU angles over five seconds",
    )
    st.subheader("Simulated foot contact")
    st.line_chart(
        stream,
        x="Time (s)",
        y=["Heel pressure (a.u.)", "Forefoot pressure (a.u.)"],
        height=200,
        alt="Synthetic heel and forefoot contact indicators over five seconds",
    )
    st.download_button(
        "Save this sample as CSV",
        data=stream.to_csv(index=False).encode("utf-8"),
        file_name=f"simulated_exoskeleton_session_{st.session_state.sample_id + 1:03d}.csv",
        mime="text/csv",
        help="Downloads the currently displayed synthetic sample to your laptop.",
    )
    st.caption(
        "Use this page to develop display and fault-state behavior. Synthetic traces do not "
        "measure device accuracy or validate physical safety."
    )


if __name__ == "__main__":
    render_dashboard()
