# DESIGN AND DEVELOPMENT OF A COST-EFFECTIVE EEG-CONTROLLED LOWER-LIMB EXOSKELETON WITH AI-BASED GAIT ANALYSIS FOR ORTHOPAEDIC REHABILITATION

**Detailed Technical Project Report**

**Project Type:** Biomedical Engineering / Robotics / Artificial Intelligence  
**Prototype:** Single-leg, motorised knee rehabilitation exoskeleton  
**Main Controller:** ESP32-S3  
**AI Platform:** Python  
**Application:** Orthopaedic rehabilitation and gait analysis

---

## 1. ABSTRACT

Orthopaedic injuries and conditions affecting the lower limbs can significantly reduce a person's ability to walk and perform everyday activities. Rehabilitation is essential for restoring joint mobility, muscle function and walking stability. However, conventional rehabilitation methods often require continuous therapist assistance and may not provide detailed quantitative measurements of patient movement.

This project proposes the design and development of a cost-effective EEG-controlled lower-limb exoskeleton integrated with artificial intelligence-based gait analysis.

The proposed system consists of a lightweight mechanical knee-support structure, an electric actuation mechanism, an EEG-based brain-computer interface, movement sensors and an embedded control system based on the ESP32-S3 microcontroller.

The EEG system captures brain electrical activity and uses machine learning to identify movement intention. An array of sensors, including inertial measurement units, knee-angle sensors and foot-pressure sensors, collects movement information. The AI software analyses these signals to estimate gait parameters and monitor knee movement.

The ESP32-S3 coordinates sensor acquisition and motor-control commands. A controlled assistance mechanism is designed to support knee flexion and extension within predefined mechanical and electronic limits.

The main objective is to develop an affordable, modular and expandable rehabilitation prototype that combines human movement intention, robotic assistance and intelligent gait monitoring.

---

## 2. INTRODUCTION

Rehabilitation plays an important role in recovering mobility after orthopaedic injuries, surgeries and other conditions affecting the lower limbs.

Examples include:

- Knee ligament injuries and reconstruction.
- Total knee replacement.
- Reduced knee joint mobility.
- Muscle weakness following immobilisation.
- Difficulty maintaining normal walking patterns.

Traditional rehabilitation generally involves exercises performed under the supervision of physiotherapists.

Although effective, conventional rehabilitation can have limitations:

1. Continuous manual assistance may be required.
2. Repetitive exercises can be physically demanding for therapists.
3. Movement measurements may be intermittent.
4. It can be difficult to quantify small changes in gait performance.
5. Exercise intensity and assistance may not always be adjusted automatically.

Robotic rehabilitation systems offer a possible solution by providing controlled and repeatable joint assistance.

This project aims to combine robotic knee assistance with EEG-based movement intention recognition and AI-based gait analysis.

---

## 3. PROBLEM STATEMENT

Existing rehabilitation systems may be expensive, mechanically complicated and difficult to customise.

Some robotic systems follow predefined movement trajectories without directly considering the user's intended movement.

Furthermore, conventional rehabilitation may not provide continuous information about knee angles, gait phases, movement timing and walking performance.

Therefore, there is a need for an affordable and modular rehabilitation system capable of:

- Detecting movement intention through EEG signals.
- Measuring lower-limb movement using sensors.
- Providing controlled knee assistance.
- Analysing gait parameters using AI.
- Monitoring movement performance in real time.
- Applying independent safety restrictions during operation.

---

## 4. PROJECT OBJECTIVES

The major objectives are:

1. Design a lightweight and adjustable knee exoskeleton structure.
2. Develop a motorised knee mechanism for controlled flexion and extension.
3. Integrate an EEG acquisition system for movement intention recognition.
4. Develop an AI-based EEG signal-processing and classification pipeline.
5. Integrate IMUs, knee-angle sensors and foot-pressure sensors.
6. Develop gait-analysis algorithms to estimate gait phases and movement parameters.
7. Use an ESP32-S3 microcontroller for embedded control and sensor communication.
8. Develop a Python-based monitoring dashboard.
9. Implement independent electrical, mechanical and software safety mechanisms.
10. Evaluate the prototype through controlled laboratory testing.

---

## 5. PROPOSED SYSTEM

The proposed prototype is a single-leg motorised knee rehabilitation exoskeleton. It is divided into six main subsystems.

### 5.1 Mechanical Subsystem

Provides physical support to the thigh and shank and contains the knee hinge mechanism.

### 5.2 Actuation Subsystem

Uses an electric motor and transmission mechanism to generate controlled knee movement.

### 5.3 EEG Subsystem

Acquires brain electrical activity and identifies movement intention.

### 5.4 Gait-Analysis Subsystem

Measures leg movement, knee angle and foot contact.

### 5.5 Embedded Control Subsystem

Uses ESP32-S3 to acquire sensor information, manage control commands and monitor safety conditions.

### 5.6 AI and Software Subsystem

Uses Python-based signal processing, machine learning and a dashboard to analyse and display system information.

---

## 6. HARDWARE COMPONENTS

### 6.1 Main Controller

**ESP32-S3 Development Board** — Quantity: 1

Purpose:
- Main embedded controller.
- Reads sensor information.
- Communicates with the Python application.
- Generates motor-control signals.
- Monitors operating conditions.

Interfaces:
- I2C for compatible sensors.
- GPIO for digital signals.
- ADC for analogue sensor signals.
- PWM for motor-driver commands.
- UART or USB serial for communication.

The ESP32-S3 is selected because of its low cost, processing capability and communication options.

### 6.2 EEG Acquisition System

Main components:
- EEG headset or electrode cap.
- EEG electrodes.
- EEG signal amplifier.
- Electrode connecting wires.
- Reference and ground electrodes.
- Conductive gel, if required.

Purpose: To acquire raw EEG signals and identify patterns associated with movement intention.

> **Note:** The headset must provide raw EEG access and a documented communication interface. Devices that provide only attention or meditation scores are not sufficient for the proposed research.

### 6.3 Gait Sensors

- **Thigh IMU (1 unit):** Measures acceleration and angular velocity of the thigh.
- **Shank IMU (1 unit):** Measures acceleration and angular velocity of the lower leg.
- **Knee-angle sensor (1 unit):** A magnetic rotary angle sensor such as AS5600 can be evaluated for measuring hinge rotation.
- **Heel pressure sensor (1 unit):** Detects heel contact.
- **Forefoot pressure sensor (1 unit):** Detects forefoot loading.
- **Motor encoder (1 unit):** Measures motor shaft position and rotational speed.

These sensors provide information about knee movement, leg orientation and gait events.

### 6.4 Motor and Actuation System

Proposed components:
- DC geared motor with encoder.
- Compatible gearbox.
- Motor driver.
- Motor coupling.
- Motor mounting bracket.
- Current sensor.
- Mechanical transmission.

Purpose: To provide controlled assistance to knee flexion and extension.

The final motor and driver must be selected after calculating the required torque, angular speed, transmission ratio and maximum current. A low-cost motor driver module must not automatically be assumed suitable for a human-worn rehabilitation device.

### 6.5 Mechanical Structure

Proposed materials and components:
- Aluminium 6061 structural members.
- Thigh support frame.
- Shank support frame.
- Mechanical knee hinge.
- Bearings.
- Adjustable straps.
- EVA foam padding.
- Mechanical range-of-motion stops.
- Bolts, nuts and washers.
- Protective covers.

The frame must provide adjustability, structural strength, comfortable contact and appropriate joint alignment.

### 6.6 Power and Electrical Protection

Components:
- Regulated DC power supply.
- Compatible battery pack for a future portable version.
- Battery management system, if using a rechargeable battery.
- DC-DC buck converter.
- Fuse and fuse holder.
- Main power switch.
- Emergency stop.
- Terminal blocks.
- Electrical wires and connectors.

The motor and controller should have appropriately designed power distribution. Motor supply noise must not interfere with sensitive EEG acquisition.

---

## 7. SOFTWARE AND TECHNOLOGY STACK

### 7.1 Embedded Development

- **Platform:** ESP32-S3
- **Development environment:** ESP-IDF or Arduino IDE
- **Programming language:** C/C++

Responsibilities:
- Sensor reading.
- Motor-control signal generation.
- Serial communication.
- Fault monitoring.
- Emergency shutdown logic.

### 7.2 AI and Signal Processing

- **Programming language:** Python 3.11 or 3.12

| Library | Purpose |
| --- | --- |
| MNE-Python | EEG signal processing |
| NumPy | Numerical operations |
| SciPy | Digital filtering and signal processing |
| Pandas | Dataset management |
| Scikit-learn | Machine learning |
| PyTorch | Optional deep learning |
| PySerial | Communication with ESP32 |

### 7.3 Dashboard

- **Framework:** Streamlit
- **Visualisation:** Plotly

Dashboard functions:
- EEG signal display.
- Movement-intention classification results.
- Knee-angle monitoring.
- Gait-phase display.
- Sensor status.
- Motor operating information.
- Data logging and session reports.

### 7.4 Mechanical Design

Recommended software: SolidWorks or Autodesk Fusion 360.

Used for CAD modelling, joint mechanism design, component dimensions, assembly modelling, structural analysis and manufacturing drawings.

### 7.5 Version Control

- **Platform:** Git and GitHub.

Used for code management, team collaboration, version tracking, documentation and project backup.

---

## 8. SYSTEM ARCHITECTURE

The proposed architecture follows a layered approach:

- **Layer 1 – Human movement intention:** The EEG headset acquires brain electrical activity.
- **Layer 2 – AI processing:** The Python application filters and analyses EEG data and estimates the user's movement intention.
- **Layer 3 – Embedded controller:** The ESP32-S3 receives movement commands and sensor feedback.
- **Layer 4 – Gait sensing:** The IMUs, knee-angle sensor and foot-pressure sensors measure lower-limb movement.
- **Layer 5 – Shared-control system:** The controller evaluates the requested movement, gait state, joint position and safety conditions before allowing an assistance command.
- **Layer 6 – Actuation:** The motor driver operates the selected actuator according to permitted control commands.
- **Layer 7 – Monitoring:** The Python dashboard displays movement, sensor and system information.

> The AI model is **not** the final safety authority. Independent safety logic must always be able to inhibit motor operation.

---

## 9. COMPLETE WORKING PRINCIPLE

1. **EEG signal acquisition:** The EEG headset records brain electrical activity through scalp electrodes and transfers the signal to the Python application.
2. **EEG preprocessing:** Filters, checks channel quality and handles artefacts caused by eye movements, muscle activity, electrical interference, electrode movement or poor contact.
3. **Feature extraction:** Calculates band-power, time-domain, frequency-domain and (where appropriate) common spatial pattern features.
4. **Movement-intention classification:** A machine learning model classifies intent (initially: Rest, Movement intention, Knee extension intention, Knee flexion intention, Stop or inhibit).
5. **Gait-data acquisition:** IMUs, knee-angle sensor and foot-pressure sensors are sampled by the ESP32-S3 and transmitted for monitoring and analysis.
6. **Gait analysis:** Estimates knee range of motion, gait events, gait phases, movement timing, cadence and (when bilateral data is available) left-right symmetry.
7. **Shared-control decision:** Combines EEG classification confidence, knee joint position, gait phase, sensor status, motor feedback and safety conditions so only permitted commands are forwarded.
8. **Motor assistance:** The motor driver operates the actuator within predefined operating limits.
9. **Feedback and monitoring:** Continuously monitors measurements, displays telemetry on the dashboard, logs session data and inhibits actuation on any fault or unsafe condition.

---

## 10. AI-BASED EEG PROCESSING

### 10.1 Data Collection

Record EEG channels, sampling frequency, event markers, trial labels, recording conditions and signal-quality metadata using a documented protocol.

### 10.2 Preprocessing

1. Remove unsuitable channels.
2. Apply suitable band-pass filtering.
3. Apply power-line interference filtering if required.
4. Detect or reject artefacts.
5. Segment data into labelled epochs.
6. Normalise features using training data only.

### 10.3 Feature Extraction

Candidate features include power spectral density, band-power features, statistical features, time-frequency features and sensorimotor rhythm features.

### 10.4 Classification

Initial models: Logistic Regression, Support Vector Machine, Random Forest and Linear Discriminant Analysis. More advanced models (e.g. CNNs) may be evaluated later if the dataset supports them.

### 10.5 Model Evaluation

Evaluate using accuracy, precision, recall, F1-score, confusion matrix, **false activation rate** and **detection latency**. Use subject-wise or session-wise validation to prevent data leakage.

---

## 11. AI-BASED GAIT ANALYSIS

### 11.1 IMU Processing

Calibrate and fuse thigh and shank IMU acceleration and angular velocity signals to estimate segment orientation.

### 11.2 Knee-Angle Estimation

Compare direct mechanical hinge measurements (knee-angle sensor) with IMU-based estimates.

### 11.3 Gait Event Detection

Use foot-pressure measurements to estimate initial contact, foot loading, foot unloading and toe-off (validated experimentally).

### 11.4 Gait Parameters

| Parameter | Description |
| --- | --- |
| Knee ROM | Difference between maximum and minimum knee angles |
| Cadence | Number of steps per minute |
| Gait-cycle duration | Time required for one gait cycle |
| Stance duration | Time the foot remains in contact with the ground |
| Swing duration | Time the foot remains off the ground |
| Movement symmetry | Comparison of corresponding left-right measurements |

For the initial single-leg prototype, bilateral symmetry cannot be measured accurately without measurements from the opposite leg.

---

## 12. MOTOR CONTROL SYSTEM

The motor-control subsystem converts permitted movement requests into actuator commands using position feedback, speed monitoring, current monitoring, bounded commands and mechanical ROM limits.

Possible closed-loop approaches:
- PID position control.
- Velocity control.
- Torque-limited assistance.
- Impedance or compliant control (if suitable sensors and mechanical design are available).

The motor-control loop must run independently of AI processing speed, and EEG classifications must never convert directly into unrestricted motor movement.

---

## 13. SAFETY SYSTEM

Mandatory safety layers:

1. Physical emergency stop.
2. Independent motor power isolation.
3. Mechanical knee movement stops.
4. Motor current limits.
5. Joint-position limits.
6. Watchdog monitoring.
7. Communication-loss detection.
8. Sensor-fault detection.
9. Motor-driver fault handling.
10. Safe shutdown behaviour.

The system must enter an inhibited state if a critical fault occurs. Software limits must not replace mechanical stops or independent electrical protection. Testing must begin on a bench fixture; human-worn powered operation requires engineering risk assessment, clinical supervision and validation.

---

## 14. PROJECT FOLDER STRUCTURE

Recommended repository layout (current workspace uses a modularised variant of this layout):

```text
EEG_Lower_Limb_Exoskeleton/
├── README.md
├── requirements.txt
├── .gitignore
├── docs/
│   ├── project_overview.md
│   ├── system_architecture.md
│   ├── component_list.md
│   ├── detailed_technical_project_report.md
│   ├── research_papers/
│   ├── circuit_diagrams/
│   ├── wiring_diagrams/
│   ├── meeting_notes/
│   └── user_manual/
├── hardware/
│   ├── mechanical_design/ (cad_files, stl_files, drawings, simulations)
│   ├── electronics/ (schematics, pcb_design, wiring, datasheets)
│   └── bom/
├── firmware/
│   └── esp32/ (sensor_interface, motor_control, communication, safety_system)
├── software/
│   ├── eeg_processing/
│   ├── gait_analysis/
│   ├── control/
│   ├── communication/
│   ├── dashboard/
│   └── main.py
├── data/ (raw, processed, annotations, sample_data)
├── models/ (eeg_classifier, gait_classifier)
├── tests/ (unit, integration, hardware, safety)
├── scripts/
├── logs/
└── reports/
```

Private patient EEG recordings and identifiable medical information must **not** be uploaded to a public repository.

---

## 15. ESTIMATED PROJECT BUDGET

Preliminary planning estimate in Indian rupees (INR), not a supplier quotation:

| Category | Estimated Cost |
| --- | ---: |
| ESP32-S3 and controller electronics | ₹1,000–₹3,000 |
| IMUs, angle sensor and foot-pressure sensors | ₹1,500–₹4,000 |
| EEG headset and acquisition system | ₹27,000–₹70,000 |
| Motor, gearbox and compatible driver | ₹12,000–₹30,000 |
| Mechanical frame, hinge and supports | ₹8,000–₹20,000 |
| Power supply and protection | ₹4,000–₹10,000 |
| Wiring, connectors and miscellaneous electronics | ₹3,000–₹7,000 |
| Fabrication and assembly allowance | ₹4,000–₹10,000 |
| Testing and contingency allowance | ₹8,000–₹18,000 |

**Preliminary total estimate:** ₹68,500–₹1,72,000 (initial planning target: ~₹1,00,000–₹1,30,000, subject to final EEG and actuator selection).

Excludes major lab equipment, paid software licences, clinical trials, certification and professional clinical evaluation. Verify raw-data access, amplifier compatibility and software support before purchasing any EEG hardware.

---

## 16. PROJECT DEVELOPMENT PLAN (12 MONTHS)

| Phase | Timeline | Key Tasks | Deliverable |
| --- | --- | --- | --- |
| Phase 1: Research & Requirements | Month 1 | Literature review, biomechanics, EEG research, specs | System requirements & research report |
| Phase 2: Mechanical Design | Months 2–3 | Knee CAD, supports, strength check, motor mount, stops | CAD model & fabrication drawings |
| Phase 3: Electronics & Embedded | Months 3–4 | ESP32-S3 setup, IMUs, angle/pressure sensors, serial, safety | Working sensor & controller prototype |
| Phase 4: EEG Acquisition & AI | Months 4–6 | EEG setup, recordings, preprocessing, features, baseline ML | EEG movement-intention prototype |
| Phase 5: Gait Analysis | Months 6–7 | Sensor calibration, knee angle, gait events & parameters | Gait-analysis software module |
| Phase 6: Actuation & Bench Test | Months 7–9 | Motor/driver sizing, closed-loop control, current/temp, stops | Bench-mounted knee mechanism |
| Phase 7: System Integration | Months 9–10 | Integrate EEG, gait, embedded control, shared control, UI | Integrated laboratory prototype |
| Phase 8: Validation & Docs | Months 11–12 | Accuracy, latency, reliability, safety testing, final report | Validated lab demonstrator & docs |

---

## 17. TESTING AND VALIDATION

1. **Sensor validation:** Measurement error, repeatability, drift, communication reliability.
2. **EEG validation:** Signal quality, classification accuracy, false activation rate, detection latency, cross-session performance.
3. **Motor validation (bench fixture):** Direction control, position tracking, speed regulation, current, temperature, E-stop response.
4. **Gait-analysis validation:** Compare estimated gait events and knee angles against a reference method.
5. **System validation:** Communication reliability, end-to-end latency, fault detection, safe shutdown, logging and dashboard performance.

---

## 18. EXPECTED OUTCOMES

1. Lightweight, modular knee exoskeleton prototype.
2. ESP32-S3-based embedded controller.
3. Working EEG acquisition and preprocessing pipeline.
4. Machine learning model for movement-intention classification.
5. Multi-sensor gait-analysis system.
6. Controlled knee actuation subsystem.
7. Python-based monitoring dashboard.
8. Structured project dataset and documentation.
9. Experimental performance and safety reports.

These are development targets, not claims of proven clinical effectiveness.

---

## 19. LIMITATIONS

- EEG signals vary between individuals and sessions.
- Eye and muscle artefacts can degrade classification.
- IMU measurements may drift.
- Low-cost pressure sensors have limited accuracy.
- Knee joint alignment is mechanically challenging.
- Actuator selection requires careful torque and speed calculations.
- Mechanical comfort and fit vary between users.
- Clinical effectiveness cannot be established from a laboratory prototype alone.

---

## 20. FUTURE SCOPE

1. Bilateral lower-limb measurement.
2. More advanced EEG classification.
3. Improved joint biomechanics and multi-link knee mechanisms.
4. Compliant or series-elastic actuation.
5. Adaptive assistance based on movement performance.
6. Cloud-based rehabilitation data management.
7. Remote physiotherapist monitoring.
8. More advanced gait classification.
9. Portable battery-powered operation.
10. Clinical validation and regulatory development.

---

## 21. CONCLUSION

This project proposes an integrated rehabilitation research platform combining EEG-based movement intention recognition, robotic knee assistance and AI-based gait analysis.

The use of ESP32-S3 provides an affordable embedded control platform, while Python-based tools support EEG processing, machine learning, gait analysis and data visualisation.

The modular design allows mechanical, electronic and software systems to be developed and tested independently before integration. The primary priorities are mechanical safety, accurate sensor measurements, reliable movement-intention classification and controlled actuation.

---

**END OF PROJECT REPORT**
