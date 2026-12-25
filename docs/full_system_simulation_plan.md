# Full-system digital twin before fabrication

## Goal

Before building the physical device, develop a **software-in-the-loop digital twin** of the PPT-inspired one-leg knee exoskeleton. The 3D leg, joint, actuator, sensors, EEG stream, control logic, dashboard, and fault cases should run together in simulation. The user can change the model pose, run a movement-intention scenario, and see the simulated leg and sensor/controller response.

This is the long-term **wearable-leg simulation**. Keep a separate one-knee bench-stand model for the first physical prototype. Do not use a rendered or simulated wearable model as fabrication approval or proof it is safe to wear.

## Tool roles

| Tool or module | Job in the digital twin | Limitation |
| --- | --- | --- |
| Blender | Model the PPT-style wearable leg, straps, sensor boxes and presentation scene; animate the knee from simulation data; provide the visually clear 3D view | Blender rigid-body simulation can show solid-object motion, but a beautiful animation is not an engineering-validated human/actuator model. Keep motion and dimensions linked to the physics model rather than hand-keyframing demo results. |
| Webots | Candidate integrated robotics simulator for articulated links, hinge joint, gravity/contact, motor and position-sensor behavior, virtual sensors, controller code and interactive 3D scene | Its motor and sensor models are approximations. It does not represent the exact MD30C, Mean Well supply, NUCLEO-F446RE, EEG front end or actual safety relay unless those are separately modeled. Webots runs on supported Windows systems. |
| Python project | EEG file playback, signal processing, classifier, shared-control request, fault injection, logging, reports, and bridge to the simulator/controller | Synthetic EEG can exercise software interfaces but cannot demonstrate classifier performance. Use held-out real EEG recordings for that evaluation. |
| Wokwi or firmware stub | Optional peripheral/code exploration if the selected MCU and exact board are supported; otherwise use a PC-side controller adapter and keep the embedded interfaces clear | Wokwi’s documented STM32 list does not include the project’s NUCLEO-F446RE / STM32F446RE. Do not claim that a Blue Pill or other chip simulation proves F446RE firmware behavior. |

Suggested split: Webots owns time-stepped motion/physics and virtual sensor readings; Python owns EEG and high-level shared control; Blender imports the geometry or uses the same design source for the presentation/animation. The simulation bridge sends bounded requests and receives telemetry. Keep file formats, units and timestamps explicit.

## Models to include

### 3D wearable geometry

- One thigh segment, shank segment, knee hinge and adjustable thigh/shank/ankle straps, following the PPT concept.
- Joint center, sensor locations, cable routes, motor/transmission envelope and protective covers.
- Collision geometry separate from smooth render geometry.
- Clearly mark every assumed dimension. Replace assumptions with measurements and supplier CAD before calling a design dimensioned.
- A distinct bench fixture scene so a bench test is not confused with the wearable goal.

### Motion and actuator

- One active knee rotational degree of freedom initially; hold hip and ankle as passive or constrained joints unless a later scope change approves them.
- Segment mass/inertia, gravity, joint friction, damping, range stops, fixture/user interaction assumptions and contact conditions.
- Motor position/velocity response, torque/current limits, gear ratio, latency, dead zone/backlash, saturation, power loss and fault response.
- Approximate motor heating and supply/current constraints only if parameters are sourced; show unknown values as unknown instead of guessing.

### Sensors and electrical behavior

- Joint angle and angular speed, two IMUs, heel/forefoot pressure, motor-current feedback and limit-switch state.
- Sample periods, quantization, noise, bias, drift, saturation, dropout, stale timestamps and broken/disconnected sensor conditions.
- EEG acquisition timing, channel mapping, baseline/noise/artifact scenarios and offline dataset playback.
- A low-voltage/24 V schematic model for logic and fault-path review. Add a circuit simulator only after exact component models and wiring are known. Model E-stop logic separately from the physical power contactor, and do not claim that virtual switching validates its DC breaking rating.

## End-to-end simulated operation

1. A scenario loads either synthetic test signals or a real, authorized EEG recording.
2. Python runs preprocessing and a rest-versus-attempted-movement baseline classifier, then reports signal quality, class and confidence.
3. Virtual IMUs, joint sensor, foot sensors and current feedback arrive with simulated timestamps/noise/dropouts.
4. Shared control makes a high-level knee-assistance request only when confidence and software preconditions pass.
5. The embedded-control interface checks command bounds, heartbeat, sensor validity, joint range and current limit; the digital actuator model responds within its simulated physical limits.
6. The articulated 3D knee moves according to simulated joint state, and the dashboard plots the same signals and state.
7. Any fault moves the simulated controller to an inhibited state and is recorded in the session log.

The virtual E-stop button can test the *software response path*. It cannot test the real latching switch, coil wiring, contactor, fuse, or motor power removal.

## Scenarios to run before hardware

| Group | Scenarios |
| --- | --- |
| Normal flow | Rest, confident flexion request, extension request, uncertain request, operator not armed, request at the travel boundary |
| EEG/data | Baseline drift, line noise, motion artifact, channel missing, low amplitude, clipping, delayed or out-of-order samples, low classifier confidence |
| Leg sensors | IMU bias/dropout, impossible angle, angle sensor disconnect, foot sensor stuck high/low, current sensor offset, limit-switch activation |
| Communication/controller | Lost heartbeat, corrupt packet, duplicate sequence number, wrong units, stale telemetry, controller reset, malformed payload |
| Actuator/physics | Load too high, torque/current saturation, reduced supply, slow response, backlash, jam, stop impact, power loss, unexpected external load |
| Safety state | E-stop pressed, restart while stop remains latched, reset without a separate arm request, invalid sensor during motion, over-current during a request |
| Reproducibility | Same recorded EEG + seed + parameter set produces the same model/request/log result; save scenario and parameter metadata with CSV reports |

## Acceptance gates

1. The 3D knee angle, sensor values, dashboard plot and logged angle all come from the same simulator state and timestamp.
2. Changing a joint/motor parameter changes the simulated response in the expected direction and is recorded with the session.
3. Every fault scenario shows the specified inhibit/stop state and cannot issue a further simulated movement request until the defined reset/arm sequence.
4. No model responds to a high-level request outside configured simulated travel, speed and current limits.
5. EEG classifier evaluation uses held-out people or sessions and reports false activations as well as correct detections; synthetic EEG is only for pipeline/interface testing.
6. All 3D dimensions, motor/supply parameters and sensor properties indicate whether they are measured, vendor-sourced or assumed.

Passing these checks means the **software models behaved according to the simulation assumptions**. It does not validate real structural strength, skin/strap pressure, human joint alignment, motor temperature, stall current, regeneration, electrical insulation or physical E-stop cutoff.

## Updated order of work

1. Freeze the model scope: one knee, one leg, no powered hip or ankle; keep separate bench and wearable scenes.
2. Resolve the controller decision. Existing code targets STM32 NUCLEO-F446RE; the pasted plan proposes ESP32. Write the chosen interface before simulating firmware behavior.
3. Define a shared state/message schema: units, timestamps, joint position/velocity, IMU, foot contact, current, EEG confidence, mode, command bounds and faults.
4. Build the articulated leg model with assumed dimensions and add one working knee hinge. Label all assumed geometry.
5. Add the virtual actuator, joint limits, sensor models, sample timing and fault switches; drive the 3D view from simulator state.
6. Connect Python scenario playback, EEG pipeline interface, shared-control gate, dashboard and deterministic session logging.
7. Add scenario-based software verification and calibrate model parameters only from future measurements, exact datasheets and vendor responses.
8. After the simulator is coherent, build the non-wearable bench rig and compare measured actuator/sensor behavior with the model. Update the digital twin from those results.
9. Only after bench evidence and an independent safety/risk review, start a separate wearable mechanical design. Human-worn powered evaluation requires a separately reviewed safety and regulatory pathway.

## What exists versus what must be built

- **Exists:** basic dashboard with generated signals, simple simulated fault choices, gait summaries and CSV replay; preliminary placeholder FreeCAD/STEP stand geometry; Blender scene-generation starter script.
- **Not yet built:** articulated wearable leg in Blender/Webots, physics-based motor/leg response, virtual sensor models, real EEG replay/classifier, integrated simulator bridge, systematic fault scenarios or scenario acceptance evidence.
- **Physical measurements still required later:** exact actuator geometry/current/torque/thermal/regenerative data, sensor calibration and timings, actual mechanism mass/inertia/friction and real stop behavior.

## Tool references

- [Blender rigid-body simulation](https://docs.blender.org/manual/en/5.0/physics/rigid_body/introduction.html) — animated motion of solid objects.
- [Webots system requirements](https://cyberbotics.com/doc/guide/system-requirements?tab-os=windows) — Windows support and graphics requirements.
- [Webots motor model](https://cyberbotics.com/doc/reference/motor) and [position sensor](https://cyberbotics.com/doc/reference/positionsensor) — simulated joint actuation/position and sensor options.
- [Webots sensors](https://cyberbotics.com/doc/guide/sensors) — available simulated sensor types.
- [Wokwi supported hardware](https://docs.wokwi.com/getting-started/supported-hardware) — MCU coverage to check against the final controller choice.
