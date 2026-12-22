# Project Overview

## Title
**Design and Development of a Cost-Effective EEG-Controlled Lower-Limb Exoskeleton with AI-Based Gait Analysis for Orthopaedic Rehabilitation.**

## Problem Statement
Orthopaedic rehabilitation for lower-limb injuries and mobility impairments requires consistent, quantifiable, and patient-initiated gait training. Commercial robotic exoskeletons are often prohibitively expensive and provide limited customization for research and accessible clinical settings.

## Objectives
1. Design a cost-effective lower-limb exoskeleton prototype suitable for bench-top and supervised rehabilitation research.
2. Develop an EEG-based movement-intention pipeline (using MNE-Python and Scikit-learn, with optional PyTorch) to classify user intent.
3. Implement AI-assisted gait analysis using IMU, knee-angle, and foot-pressure data to compute objective rehabilitation metrics.
4. Separate high-level Python intelligence and visualisation from real-time STM32 embedded control and independent hardware safety.
5. Provide a Streamlit + Plotly dashboard for live monitoring, telemetry, and session reporting.

## Scope (Current Phase)
- Repository architecture, modular folder hierarchy, documentation, and scaffolded Python/firmware interfaces.
- Default operating mode is **simulation / safe bench-test**.
- No unvalidated powered human-worn testing is in scope.
