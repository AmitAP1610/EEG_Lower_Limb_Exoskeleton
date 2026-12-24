# Stage 3 — bench knee design inputs and sign-off

This is the design brief for **one motorized knee mechanism fixed to a rigid bench stand**. It is not a human-worn powered exoskeleton design. Keep the actuator unloaded during initial electrical checks. Do not fabricate or energize from assumed dimensions or unverified motor ratings.

## Design outputs

Create these files under `hardware/` after measurements and vendor information are available:

| File | Contents | Status |
| --- | --- | --- |
| `hardware/cad/preliminary_knee_bench_layout_blender.blend` | Stand, pivot, link envelopes, motor keep-out, mount concept, stop blocks, labels | Blender generation script prepared; run inside Blender to create native file |
| `hardware/cad/create_blender_bench_design.py` | Recreates the concept model from marked assumptions | Prepared for Blender 5.3.1 |
| `hardware/cad/preliminary_knee_bench_layout.FCStd` and `.step` | Earlier FreeCAD concept layout | Generated; placeholder geometry only |
| `hardware/cad/knee_bench_assembly.step` | Neutral fabrication assembly export | Not started; current STEP is not fabrication geometry |
| `hardware/cad/fabrication_drawings.pdf` | Dimensioned plates/links, hole pattern, tolerances, material and finish | Not started |
| `hardware/electronics/power_and_signal_architecture.svg` | Conceptual separation and signal/power flow | See accompanying diagram; connector pinout is not defined |
| `hardware/electronics/wiring_pin_schedule.csv` | Each connection, connector pin, voltage, signal direction, wire/fuse rating | Not started; datasheets and MCU pin allocation needed |
| `hardware/bom/verified_bom.csv` | Exact manufacturer part number, vendor quote, quantity, rating, source, status | Not started; current budget is a planning estimate |

## Measurements to collect before CAD

Use millimetres. Record the measurement method and measured value; leave unknown fields blank instead of guessing.

| Measurement | Value | Method / source |
| --- | --- | --- |
| Available bench footprint (width × depth) | TBD | Measure workbench or planned base |
| Maximum permitted assembly height | TBD | Measure available space |
| Pivot shaft diameter and bearing seat dimensions | TBD | Select bearings and dimension from their datasheet |
| Motor shaft/output dimensions, bolt circle, and mounting face | TBD | Obtain exact motor drawing from vendor |
| Coupling type and allowable misalignment | TBD | Motor and joint supplier documentation |
| Link center-to-center lengths for the bench demonstrator | TBD | Set from a non-worn stand layout; verify clearances in CAD |
| Bench hard-stop angle limits | TBD | Define mechanical test range for the rig; verify collision clearances |
| Motor mass and center of mass | TBD | Exact motor datasheet or measured sample |
| Mounting hole sizes and edge distances | TBD | Derive from selected hardware and structural calculation |
| Guard clearance around links, pivot, and coupling | TBD | CAD interference review |

Do not use human thigh/shank dimensions as a substitute for the bench assembly dimensions. Keep any cuffs or straps detached from a person while the motor is powered.

## Supplier questions — motor, driver, and supply

Get written answers for the **exact** motor model before ordering:

- Rated voltage, rated current, continuous output torque and speed, duty cycle, and motor mass.
- Stall current at 24 V and whether the published current is motor winding current or input current.
- Output shaft dimensions, key/spline/bolt pattern, gearbox backlash, and permitted radial/axial load.
- Whether the motor can regenerate energy when decelerated or driven by an external load; where that energy goes.
- The MD30C R2 driver's continuous and peak current limits at the intended voltage, cooling, and duty cycle.
- How the selected 24 V supply handles returned/regenerative energy; specify any required braking resistor or clamp from the vendor.
- Fuse type/rating and motor cable size based on verified current, cable length, installation, and the driver's instructions.
- Exact contactor model suffix, coil voltage and continuous coil current, DC voltage/current breaking rating, and approved load category.
- E-stop contact block part number, normally closed contact count, and wiring diagram.

The quoted motor/supply combination is not approved by this document. Do not connect the 24 V motor supply until these answers and the complete protection design are reviewed.

## Supplier questions — sensors and controller

- NUCLEO-F446RE logic voltage and the selected pin allocation for I2C, ADC, PWM, direction, UART, limit inputs, and E-stop status input.
- Confirm each sensor module's output range and power rail. Do not connect an output above the STM32 ADC/GPIO limits.
- Confirm AS5600 magnet orientation and mechanical alignment at the joint.
- Confirm the FlexiForce conditioning circuit, ADS1115 input range, excitation method, calibration procedure, and overload limit.
- Confirm IMU mounting axes, sampling rates, address selection, and cable routing.
- Confirm the current sensor's module transfer ratio, output midpoint, range, bandwidth, and protection.
- Confirm the NPG Lite data interface and vendor instructions for battery-only use during EEG acquisition.

## Pin schedule template

Fill this only after checking the exact board and module datasheets. Use a separate row for every wire.

| From | Pin / terminal | To | Pin / terminal | Signal / rail | Expected voltage | Wire / protection | Source checked |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TBD | TBD | TBD | TBD | STM32 to driver: PWM request | TBD | TBD | No |
| TBD | TBD | TBD | TBD | STM32 to driver: direction/inhibit | TBD | TBD | No |
| TBD | TBD | TBD | TBD | AS5600 I2C | TBD | TBD | No |
| TBD | TBD | TBD | TBD | IMU bus | TBD | TBD | No |
| TBD | TBD | TBD | TBD | Foot-pressure ADC | TBD | TBD | No |
| TBD | TBD | TBD | TBD | Current monitor ADC | TBD | TBD | No |
| TBD | TBD | TBD | TBD | Limit switches | TBD | TBD | No |
| TBD | TBD | TBD | TBD | USB serial between PC and STM32 | TBD | TBD | No |
| TBD | TBD | TBD | TBD | Hardwired E-stop/contactor loop | 24 V control rail TBD | DC-rated protection TBD | No |

## Review gates before fabrication or power-up

1. CAD has no collisions across the selected bench travel range; both end stops are physical and withstand the expected bench load.
2. Motor shaft, coupling, bearing, mount, and stand ratings match supplier drawings and load calculations.
3. A qualified reviewer checks the complete 24 V power, fuse, contactor, and E-stop circuit against exact component datasheets.
4. STM32 signal voltages and pin assignments are checked against the Nucleo and module datasheets.
5. The local fabrication quote, shipping, wiring, enclosure, test costs, and ₹12,000 reserve still fit the ₹1,00,000 cap.
6. The first power-up plan uses a current-limited lab supply with the mechanical rig unloaded, and verifies the physical E-stop before any commanded movement.

## Current blocker

Blender 5.3.1 and FreeCAD 1.1 are installed. The project now has a Blender scene-generation script and a preliminary FreeCAD/STEP layout, but the Blender native file has not yet been created because desktop automation attached to the wrong window. The selected motor listing gives an 18 mm hollow output and 5.5 kg mass but no overall envelope or mounting-face pattern. The next CAD-specific input is the exact motor outline/mounting drawing and measured bench envelope. Current placeholders are for layout review only, not fabrication.
