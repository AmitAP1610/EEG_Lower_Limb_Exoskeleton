# NeuroStride-Lite — long-term wearable goal and development plan

## What the project is trying to become

The long-term goal is a **single-leg, knee-assist wearable** that senses a user's movement intention from EEG, measures leg and foot motion, and offers bounded knee flexion/extension assistance. A laptop processes EEG and displays data. An embedded controller and an independent physical stop must remain responsible for safe actuator behavior. EEG/AI may request assistance; it must not directly command motor torque.

The PPT images are a visual direction for a thigh-to-ankle frame with padded adjustable straps, a lateral knee joint, thigh/shank sensors and foot-contact sensing. They are not dimensional drawings or proof that the illustrated fit, motor, or control is safe.

## Three different things: current, first prototype, long-term goal

| Item | What it is | What exists now |
| --- | --- | --- |
| Laptop simulation | Generated EEG-like signal, generated IMU/joint/foot signals, gait summary display, simulated faults, CSV download/replay | Implemented in `software/dashboard/app.py`; generated data only |
| First physical prototype | One knee mechanism on a rigid bench stand. The moving mechanism is not attached to a person | Parts and ₹1 lakh planning budget in [one_lakh_bench_build.md](one_lakh_bench_build.md); preliminary FreeCAD/STEP concept with placeholder dimensions; no hardware purchased or built |
| Long-term wearable | One-leg brace from thigh to ankle, EEG intent input, sensor fusion and controlled knee assistance | Product concept only; visual inspiration in the PPT images; no wearable CAD or validated actuator yet |

The current ₹1 lakh build is for a **bench demonstrator**, not the wearable device. The PPT-style wearable image is only an illustration. The listed 24 V worm gear motor weighs about 5.5 kg according to its seller and lacks a mounting drawing in the project; do not assume it is suitable for wearing.

## Intended operation, when later engineering allows it

1. The EEG device records a small set of scalp channels and sends samples to the laptop.
2. The laptop checks signal quality, filters and segments EEG, and estimates a class such as rest or attempted movement.
3. The estimate is combined with joint-angle, thigh/shank IMU, and foot-contact data. The software displays confidence and faults.
4. Only a deliberate operator enable plus valid sensors, valid communication, in-range motion and acceptable actuator feedback may produce a bounded movement request.
5. The embedded controller checks the request and enforces its own limits. An independent physical emergency-stop path removes actuator power.
6. The system logs inputs, output requests, faults, measured motion and test conditions for later analysis.

The first research target is **one knee joint**. Hip actuation, ankle actuation and bilateral walking are future expansions and must not be silently added to the first build or budget.

## Current software and hardware architecture

| Layer | Current project direction | Still to decide or build |
| --- | --- | --- |
| EEG | NPG Lite six-channel budget option in the ₹1 lakh parts list; laptop-side Python | Confirm device/data interface; real acquisition and signal-quality pipeline; compare public or borrowed EEG data first |
| Processing | Python, MNE, NumPy/SciPy, scikit-learn; existing directories and simulation dashboard | Implement CSP + LDA baseline, subject/session-aware evaluation, confidence rejection, false-trigger measurement; no classifier is implemented yet |
| Leg sensing | Two MPU-6050 IMUs, AS5600 joint-angle sensor, two foot-pressure sensors and ADC in the budget list | Verify exact modules, conditioning, ranges, calibration and mounting axes |
| Embedded controller | Current repository and firmware folder use STM32 NUCLEO-F446RE | Pasted plan proposes ESP32. Resolve STM32 vs ESP32 before pin maps, firmware or purchases; current default is STM32 to match the existing repository |
| Motor and power | Budget lists a 24 V geared motor and MD30C driver for stand testing | No final motor approval. Obtain stall current, output/face drawings, load data and regenerative-energy guidance; select a wearable actuator separately |
| Safety | Software starts in simulation; safety monitor defaults inhibited; proposed physical E-stop/contactors and mechanical stops are in planning documents | Implement and verify firmware watchdog, travel/current limits, hardwired E-stop, stop/reset behavior and rig guards |
| Mechanical | FreeCAD placeholder stand layout, STEP export and Blender generator script | Real measurements, dimensioned assembly, load calculations, actuator mounting data, fabrication drawings and review are outstanding |

The current design brief and templates are in [stage3_design_inputs.md](stage3_design_inputs.md). The preliminary models are concept geometry only; they are not signed off for fabrication.

Before fabrication, the project should develop the [full-system digital twin](full_system_simulation_plan.md): articulated wearable geometry, virtual actuator and sensors, EEG/data playback, controller behavior, faults, dashboard and logs connected in one simulation. The current dashboard signals do not yet provide this physics or moving 3D model.

## Reconciled budget plan

The pasted plan's ₹10–15k basic proof-of-concept and roughly ₹20k initial rig exclude real EEG acquisition. Its later ₹25–40k EEG-integrated rig, ₹40–60k single-leg prototype, and ₹70k–₹1.2 lakh bilateral estimates are separate cumulative-stage targets, not line items to add together.

The current project selected a more complete **₹88,000 bench-build estimate plus ₹12,000 reserve** (₹1,00,000 total). It includes a budget EEG system, a microcontroller and sensors, motor/driver/supplies, mechanical stand, wiring and planned stop hardware. It is not a wearable-leg budget. Prices are planning values; supplier quotes and motor ratings are not verified. Keep a lower-cost ₹20k path only if EEG is borrowed or omitted and the scope is explicitly just an unpowered/basic bench mechanism.

No component has been bought in this workspace. Do not describe a planning figure as money spent.

## Development roadmap

The pasted 16-week schedule can be used as a **target for the bench proof-of-concept work only**. It is not a commitment that the wearable product will be completed or safe for people in 16 weeks.

| Target time | Work | Required output / gate |
| --- | --- | --- |
| Weeks 1–2: requirements and research | Define one-knee bench acceptance criteria, data flow, units, intended users, limits to investigate, public EEG data or lab access; search literature and patents; calculate required joint load from a declared test fixture; resolve STM32 vs ESP32 | Signed requirements table, research notes, controller decision, motor specification request and risk list |
| Weeks 3–4: mechanical and electrical design | Replace assumed geometry with bench measurements and exact supplier drawings; CAD the rigid fixture, pivot, link bars, motor mount, physical stops and guard; create wiring and pin schedule | Interference-checked CAD, reviewed power/signal drawing, real quotes, no purchase of an unverified motor/supply pair |
| Weeks 5–6: unpowered fabrication | Fabricate the stand and joint/link fixture; inspect dimensions, alignment, guards, bearings, couplings and mechanical stops before adding power | Documented mechanical fit and unloaded hand-motion inspection |
| Week 7: controller and sensor bring-up | Wire low-voltage controller/sensors; read IMU, angle and pressure sensors; calibrate; check current monitor; keep motor power isolated | Timestamped sensor logs, calibrated ranges, sensor-fault behavior |
| Weeks 8–9: EEG data work | Use public datasets or properly authorized institutional EEG equipment; define labels and preprocessing; split data by session/person to avoid leakage | Reproducible EEG preprocessing and baseline dataset report |
| Weeks 10–11: intention model | Implement simple CSP-LDA baseline; compare rest vs attempted movement; test held-out sessions; record confidence, false positives and false negatives | Model report and threshold policy; classifier output stays a request only |
| Week 12: real EEG acquisition | Integrate selected EEG device with Python; validate timestamps, channel mapping and signal quality while actuator remains disconnected | Repeatable real EEG recordings with documented montage and acquisition conditions |
| Weeks 13–14: bench integration | Implement the chosen MCU protocol, watchdog, sensor checks and request gate; verify hardwired E-stop and mechanical stops before any movement request; test faults on unloaded stand | Bench-only integration and fault records; no powered leg worn by a person |
| Weeks 15–16: bench evaluation | Repeat scripted tests, report angle tracking, data loss, current and stop behavior, EEG model performance and cost | Reproducible bench report and next design review |

### Work after the 16-week bench target

1. **Wearable requirements:** with a biomechanical/rehabilitation engineering reviewer, define user fit range, alignment, mass, center of mass, range of motion, acceptable interface pressure, speed, torque, thermal limits, emergency release and failure behavior. Do not copy a person's dimensions from the PPT image.
2. **Wearable actuator selection:** choose a purpose-suitable, low-mass actuator/transmission using the load calculation and risk analysis. A bench worm motor is not assumed to transfer to a wearable. Confirm backdrivability, torque sensing or limiting, braking, power loss behavior, duty cycle and thermal behavior.
3. **Wearable mechanical design:** model thigh/shank frames, adjustable cuffs, joint alignment, attachment points, sensor placement, hard stops, cables and guards from measured parts and fit requirements. Review joint misalignment and pinch/shear risks.
4. **Independent safety design:** document safe state, physical stop, power isolation, redundant or monitored limits as appropriate, watchdog, manual reset, fault recovery and test evidence. Keep the physical stop independent of the PC and AI.
5. **Progressive non-human evaluation:** inspect fit on a non-powered mock-up; test clearances and sensor acquisition without actuation; perform powered actuator characterization in a guarded fixture; then use an instrumented surrogate/dummy leg. An engineer must review the evidence before any human-worn powered evaluation is considered.
6. **Human research and product pathway:** before a clinical or human-subject investigation, determine device classification, intended-use obligations and approvals with the institution and qualified regulatory/ethics staff. CDSCO's Medical Devices Rules describe prior registered Ethics Committee approval and Central Licensing Authority permission for relevant investigational-device clinical investigations. The applicable pathway depends on intended use and classification. [CDSCO Medical Devices Rules, 2017](https://cdsco.gov.in/opencms/resources/UploadCDSCOWeb/2022/m_device/Medical%20Devices%20Rules%2C%202017.pdf?v=20260514095313#page=135)

For a rehabilitation robot that physically interacts with a patient, review the applicable edition/amendments of [IEC 80601-2-78](https://www.iso.org/standard/68474.html) with a qualified device-safety specialist. This plan does not claim conformity. Human-worn powered testing does not begin merely because the bench prototype works.

## What “done” means at each milestone

- **Laptop milestone:** simulation dashboard and data flow operate; current implementation is at this stage, with synthetic data only.
- **Bench milestone:** real sensors and EEG can be logged; motion requests are bounded by verified embedded checks; all documented fault and E-stop tests pass on a guarded, unloaded fixture.
- **Wearable engineering milestone:** dimensioned wearable model, load and risk calculations, fit/adjustability review, suitable actuator and independent safety review exist; still not a clinical clearance.
- **Research milestone:** only after the relevant institutional/regulatory route and safety gates are complete can supervised human investigation be planned and evaluated.

## Immediate next actions

1. Keep the wearable leg as the long-term product vision and the single-knee stand as the first physical prototype.
2. Decide STM32 vs ESP32 before firmware/pinout work; the repo currently uses STM32.
3. Obtain exact motor drawings and current/regen information, measure bench space and create reviewed dimensioned stand CAD.
4. Finish the Stage 2 software verification, then build the bench fixture without attaching a person to the powered mechanism.
5. Start EEG work with public datasets or institutionally borrowed equipment while hardware procurement and CAD proceed.
6. Revisit the wearable actuator and budget only after bench results; do not count the current ₹1 lakh plan as a wearable build.

## Suggested research questions

- How do 2, 4 and 6 EEG channels change a subject-specific movement-intention classifier's false-trigger rate and detection performance?
- Does combining EEG confidence with knee angle, IMUs and foot contact reduce false movement requests compared with EEG alone?
- How does a confidence threshold trade missed requests against unwanted requests on held-out sessions?
- How do measured bench performance and total cost compare with the project's stated targets?

Treat these as candidate questions. The literature and patent review is needed before claiming novelty.
