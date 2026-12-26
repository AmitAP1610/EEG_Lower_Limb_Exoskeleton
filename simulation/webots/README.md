# Wearable knee simulation

1. Download files `S001R06.edf`, `S001R10.edf`, and `S001R14.edf` from [PhysioNet EEGMMIDB S001](https://physionet.org/content/eegmmidb/1.0.0/S001/) into `data/raw/eeg/eegmmidb/S001/`. From the repository root run `.\.venv\Scripts\python.exe -m scripts.prepare_webots_eeg`. It trains on runs 06 and 10 and prepares run 14 for playback.
2. In Webots R2025a or newer, open `worlds/wearable_knee.wbt` and press **Play**. Webots must be configured to find a Python interpreter in **Tools → Preferences → General → Python command**. The controller uses only the Webots Python API and the standard library.
3. In PowerShell at the repository root, start the existing dashboard:

   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run software/dashboard/app.py
   ```

4. Open the local Streamlit address and set **Telemetry source → Webots live**. The dashboard refreshes every half second. Pausing or closing the simulator leaves the last snapshot visible with a stale notice.

The controller classifies trailing two-second windows of recorded EEG every 250 ms. It derives log bandpower features from nine central and nearby electrodes and uses a logistic regression model trained to distinguish rest, fist imagery, and feet imagery. Two successive feet scores at or above 0.65 request 38° of simulated knee flexion. Two successive scores below 0.50 return the target to 0°. The replay bundle excludes cue labels. The dashboard shows the filtered Cz waveform, feet imagery score, request state, and knee angle. The held-out evaluation JSON reports window-level results for this participant.

The controller publishes telemetry to `logs/webots_eeg_interlock_live.json` without ROS. The virtual heel and forefoot bumpers report binary contact, and the IMUs report the fixed thigh and moving shank inclinations.

Under **EEG fault tests**, choose **Interrupt on next flexion** to drop packets or **Freeze EEG on next flexion** to keep delivering a packet with an unchanged sample timestamp. Webots latches **Stale EEG data** when the timestamp is at least 250 ms old on the simulation clock. Either fault holds the simulated knee at the measured angle. **Restore EEG** resumes fresh samples, **Reset stop** clears the latch while keeping the controller disarmed, and **Re-arm** allows a fresh request after a new classifier window. The dashboard displays packet age, the stop reason, and the event history. The hold uses the virtual position controller and applies only during the current simulation run.

Choose **Press E-stop now** to activate the simulated emergency stop immediately or **E-stop on next flexion** to test it during motion. Webots holds the measured knee angle and blocks movement requests while EEG remains live. Recovery requires **Release E-stop**, **Reset stop**, and **Re-arm** in that order. This checks the simulated stop and reset logic within a Webots run. Physical power interruption requires a hardware test.

Under **Virtual STM32 link tests**, use **Lose heartbeat on flexion** to suppress heartbeat frames while movement commands continue, or **Restart STM32 on flexion** to boot the virtual controller again during motion. The dashboard shows the boot ID, heartbeat age, latched reason, and recovery history. The host and virtual controller exchange the [v1 framed protocol](../../docs/stm32_wire_protocol.md) within Webots. No ROS or USB device is required.

To reproduce the detector comparison, download runs 06, 10, and 14 for participants S001–S007 from [PhysioNet EEGMMIDB](https://doi.org/10.13026/C28G6P). Place each participant's EDF files in its own directory under `data/raw/eeg/eegmmidb/` and run `.\.venv\Scripts\python.exe -m scripts.evaluate_webots_eeg`. S001–S003 tune the gate on run 10 after calibration on run 06. For S004–S007, runs 06 and 10 calibrate each participant's detector and run 14 is held out for the comparison. The command saves per-participant results and configures the S004 replay by default. Reload the world after preparing a new bundle. The live dashboard displays the saved comparison below the telemetry.

The two OBJ/MTL pairs are exported from the existing Blender model. To refresh them after editing the Blender scene, open `hardware/cad/wearable_knee_concept.blend`, open `hardware/cad/export_wearable_webots.py` in Blender’s Text Editor, and choose **Run Script**. If the knee pivot geometry changes, update the hinge anchor, shank offset, and sensor positions in the world together.
