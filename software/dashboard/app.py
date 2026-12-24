"""Simulation dashboard for the first laptop-only prototype stage."""

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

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
