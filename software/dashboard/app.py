"""Streamlit dashboard entry point for the Lower-Limb Exoskeleton.

Displays system mode, live sensor telemetry placeholders, EEG classification
output, knee-angle plot placeholder, gait metrics, and session reports.
"""

from __future__ import annotations

import streamlit as st


def render_dashboard() -> None:
    """Render the main Streamlit dashboard scaffold."""
    st.set_page_config(
        page_title="EEG Lower-Limb Exoskeleton Dashboard",
        layout="wide",
    )
    st.title("EEG-Controlled Lower-Limb Exoskeleton")
    st.caption(
        "AI-Based Gait Analysis for Orthopaedic Rehabilitation | "
        "Default Mode: Simulation / Safe Bench-Test"
    )

    st.warning(
        "Scaffold Mode: Hardware actuation is disabled. Real-time motor "
        "control and final safety stops reside exclusively on the STM32."
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        st.subheader("Live Sensors")
        st.info("TODO: Connect simulated or STM32 IMU, encoder, and foot-pressure streams.")
    with col2:
        st.subheader("EEG Classification")
        st.info("TODO: Display movement-intention class and confidence.")
    with col3:
        st.subheader("Gait Metrics")
        st.info("TODO: Display cadence, stride time, knee ROM, and stance ratio.")

    st.subheader("Knee-Angle Graph")
    st.info("TODO: Render interactive Plotly knee-angle time-series chart.")


if __name__ == "__main__":
    render_dashboard()
