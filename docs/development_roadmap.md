# First prototype development plan

**Target:** the [₹1,00,000 single-knee bench build](one_lakh_bench_build.md). The powered mechanism is fixed to a rigid stand. A person may wear the separate battery-powered EEG electrodes, but no person is attached to the powered knee mechanism. The ₹12,000 reserve stays available for shipping, replacements, and quote variation.

**Current state:** the laptop dashboard now generates synthetic EEG-like, knee-angle, IMU, and foot-contact data; shows calculated sample gait metrics; simulates safety faults; and downloads/replays CSV sessions. The Python EEG classifier, real EEG acquisition, real sensor acquisition, STM32 firmware, CAD, and powered hardware are not implemented. Simulation cannot validate physical safety or sensor/EEG performance.

## Stage 1 — Start on your laptop: setup and baseline

**Where:** open `D:\PROJECT\Exoskeleton\EEG-Controlled Lower-Limb Exoskeleton` in VS Code. Run the commands below in a PowerShell terminal opened at that folder. Work in `software/`, `tests/`, and `docs/`. No electronic parts are needed for this stage.

**Needed:** your existing Windows laptop, VS Code, Git, and a Python virtual environment. This laptop's `.venv` is running Python **3.13.11**, and the dashboard has launched successfully there. Python 3.12 remains the version specified by the original repository setup notes. Python's [virtual environment documentation](https://docs.python.org/3.12/library/venv.html) explains why the project uses `.venv`.

This setup has already been completed on this laptop. To recreate it later with the currently working interpreter, run each line as written, without a trailing backslash:

```powershell
cd 'D:\PROJECT\Exoskeleton\EEG-Controlled Lower-Limb Exoskeleton'
python --version
python -m venv .venv
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe -m software.main
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m streamlit run software/dashboard/app.py
```

Open the local address printed by Streamlit in your browser. It now shows generated sample signals, metrics, fault simulation, and CSV controls. Use `.venv\Scripts\python.exe` for project commands after setup so commands run under the environment's interpreter.

**Status:** complete on this laptop; `software.main` starts in simulation mode and the dashboard opens. This checks software setup, not EEG recognition or motor control.

## Stage 2 — Build a working laptop-only simulation

**Where:** `software/dashboard/app.py` for generated signals, plots, fault controls, and CSV download/replay; `software/gait_analysis/metrics/gait_metrics.py` for cadence, stride time, knee range of motion, and stance ratio. The current dashboard keeps the sample generator in its app module; extract it into a simulation module when adding more simulation sources.

**Needed:** Stage 1 working. No hardware purchase. Use the packages already listed in `requirements.txt`.

**Implemented:** reproducible synthetic signals, a dashboard refresh control, fault-state selector (communication loss, invalid data, joint limit, over-current, E-stop), basic gait metrics, CSV download, and replay of CSVs with required telemetry columns. The demo classifier is explicitly unconnected. Keep motion as a *request*; never implement direct PC control of motor PWM. Define units and message fields before connecting real sensors.

**Status:** dashboard simulation features are implemented. Automated verification for every fault, malformed replay files, and metric edge cases remains a software task. Simulated signals cannot establish real EEG accuracy, sensor accuracy, or physical stopping performance.

## Stage 3 — Finish drawings and confirm the complete hardware set

**Where:** the [Stage 3 design brief](stage3_design_inputs.md) lists required measurements, exact part-rating questions, review gates, and file outputs. A [concept architecture diagram](../hardware/electronics/power_and_signal_architecture.svg), [pin schedule template](../hardware/electronics/wiring_pin_schedule.csv), and [BOM template](../hardware/bom/verified_bom.csv) are in place. The [Blender scene generator](../hardware/cad/create_blender_bench_design.py) uses visible placeholder dimensions. The earlier FreeCAD STEP is also a concept layout. The [budget build](one_lakh_bench_build.md) remains a planning reference.

**Needed:** CAD tool, dimensions and datasheets for the chosen motor, driver, sensor boards, power supplies, E-stop, contactor, and stand; local fabrication quote. No assembly is required to make the drawings.

**Build:** one-knee stand CAD with rigid travel stops and guards; a wiring diagram separating EEG, low-voltage control, and 24 V motor wiring; STM32 pin assignments; fuse, cable, and connector schedule. Confirm motor stall current, driver capability, contactor coil and DC ratings, and the fabrication ceiling **before** buying the motor/power combination. Keep the ₹12,000 reserve visible in the bill of materials.

**Status:** design brief, conceptual architecture, and fill-in templates are ready; preliminary FreeCAD/STEP geometry and a Blender scene-generation script are available. A dimensioned, fabrication-ready assembly and wiring pinout remain blocked on measured bench space, exact motor mounting drawings, sensor/module datasheets, and engineering review. Do not treat concept geometry, diagram, or draft budget as approved fabrication or wiring instructions.

## Stage 4 — Connect sensing and EEG, without powered motion

**Where:** `software/eeg_processing/` for acquisition, filtering, signal-quality checks, labelled trials, features, and classifier; `firmware/stm32_nucleo_f446re/` for STM32 sensor drivers and the serial protocol; `software/communication/` for PC reception; `software/gait_analysis/` for real sensor values.

**Needed:** NPG Lite Beast and electrodes/paste, NUCLEO-F446RE, two MPU-6050 boards, AS5600 and magnet, two FlexiForce foot sensors, ADS1115, limit switches, current-sensor module, wiring, and a USB Mini-B data cable. Use the EEG device on battery power as specified by its vendor. No powered knee motion in this stage.

**Build:** collect and label rest versus attempted-movement EEG, measure signal quality and subject-specific classifier results on held-out recordings, and read actual sensor data through the STM32. Log missing, stale, and out-of-range data as faults. Do not claim a target accuracy until it is measured.

**Done when:** the laptop shows real EEG and sensor streams with timestamps, and recorded sessions can be replayed to reproduce analysis results.

## Stage 5 — Assemble and verify the powered bench mechanism

**Where:** `hardware/` for assembly records and wiring; `firmware/stm32_nucleo_f446re/` for authoritative safety state machine, heartbeat watchdog, limits, and closed-loop joint control; `docs/` and `reports/` for verification records.

**Needed:** completed stand and mechanical stops, 24 V motor and MD30C driver, motor/control power supplies, fuse, contactor, physical latching E-stop, manual-reset parts, enclosure, meter, and access to a current-limited lab supply. Inspect wiring and ratings before first power-up.

**Build:** first verify the physical E-stop removes motor power, then test startup inhibit, limit stops, current limit, corrupted requests, sensor faults, and lost USB heartbeat on the unloaded stand. Only after these checks, allow bounded movement requests from the laptop. The STM32 decides whether motion is allowed; the hardwired E-stop cuts motor power independently.

**Done when:** every fault test has a recorded result, the knee moves only within the bench rig's verified limits, and a deliberate reset plus separate arm action is needed after a stop. This is a bench demonstration, not clearance for powered human-worn use.

## Stage 6 — Demonstrate and report the first prototype

**Where:** `reports/sessions/` for recordings and plots; `docs/` for the final wiring/CAD revisions and a test summary.

**Needed:** the complete bench setup from Stage 5.

**Demonstrate:** EEG recording and intent estimate on the laptop; live knee-angle/IMU/foot-sensor display; a bounded request accepted only when the bench rig is armed and healthy; physical E-stop and fault inhibition; saved results with observed classifier performance and limitations. Report the final cost against the ₹1,00,000 cap and reserve.

**Done when:** another person can reproduce the bench demonstration from the drawings, software instructions, and recorded tests.

## Next task

Collect the Stage 3 measurement and supplier inputs in [stage3_design_inputs.md](stage3_design_inputs.md), then create and review the dimensioned bench assembly in CAD. Finish software verification for Stage 2 (gait metric edge cases, CSV replay errors, and all simulated inhibit conditions) before relying on those software features. Do not buy the motor/power combination until stall current and regenerative-energy handling are confirmed. Real EEG acquisition and gait sensing need the Stage 4 hardware.
