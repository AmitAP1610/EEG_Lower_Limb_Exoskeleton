# Blender workflow: wearable leg geometry

## Scope

Create a PPT-inspired, single-leg knee-assist **visual concept** in Blender. Model the thigh and shank frame, adjustable cuffs, lateral knee housing, sensor boxes, cable path and foot insole as separate objects. This Blender scene is for appearance and geometry organization. Use Webots later for time-stepped joint and sensor simulation; Blender alone does not establish actuator performance or structural safety.

Current project status: the SVG in [wearable_leg_concept_drawing.svg](images/wearable_leg_concept_drawing.svg) is the drawing reference. The existing Blender script creates a separate bench-knee layout, not this wearable model. No wearable dimensions or actuator are confirmed yet.

## Tools and files

- Blender 5.x: wearable geometry, materials, camera views, labels and renders.
- Existing project folder: `hardware/cad/` for the `.blend` and exports; `docs/` for measurement and design records.
- Optional later: Webots for articulated knee motion, virtual sensors and physics approximations; Python for scenarios, EEG replay and dashboard data.
- Save the editable Blender file as `hardware/cad/wearable_knee_concept.blend`. Export clean geometry as `hardware/cad/wearable_knee_concept.glb` for visualization or `hardware/cad/wearable_knee_concept.stl` only when a specific part is ready for printing. Do not treat a concept export as fabrication approval.

## First collect measurements

Record units, side (left/right), posture and measurement method. Use a flexible tape and a helper; measure over the intended clothing/padding condition. Do not use a screenshot or PPT figure as a ruler. Repeat each measurement and record its range, not just one number.

| Symbol | Measure | Blender use |
|---|---|---|
| `K` | Knee center reference and lateral position | Set the knee hinge axis origin. Mark the anatomical reference on a temporary leg mannequin. |
| `L1` | Knee center to proposed upper-thigh cuff center along the leg | Upper rail/cuff center location. |
| `L2` | Knee center to proposed lower-shank cuff center along the leg | Lower rail/cuff center location. |
| `C1` | Thigh circumference at upper cuff station | Size the adjustable cuff envelope and padding. |
| `C2` | Shank circumference at lower cuff station | Size the adjustable cuff envelope and padding. |
| `W1`, `W2` | Front-to-back and side-to-side limb widths at each cuff station, if available | Shape a rounded/elliptical soft interface rather than a circular hard ring. |
| `F` | Foot length/width and shoe/insole outline | Foot-pressure insole envelope. |
| `R` | Intended knee flexion/extension range, set by qualified review | Set the visual joint travel and later simulator limits. |
| `M` | Exact actuator envelope, shaft axis, bolt pattern, mass and cable exit from supplier CAD/drawing | Place the motor housing and mounts. If unavailable, use an orange placeholder box labeled `TBD`. |

For a device intended to fit more than one person, collect a defined population range under an approved process; do not design from one measurement and call it universally adjustable. Keep personal measurements private.

## Calculation rules for the first blockout

1. Set Blender units to **Metric**, length display to millimetres, and use a consistent model scale. Name all assumed dimensions and store the source/status in object custom properties: `measured`, `vendor`, or `assumed`.
2. Place the knee origin at `K`. Put the upper cuff center at a distance `L1` from `K` along the measured thigh direction; put the lower cuff center at distance `L2` along the measured shank direction. These are center-to-center fit dimensions, not rail cut lengths.
3. If making an adjustable rail, start the slot/adjustment travel from the measured target range: `adjustment travel = largest required center distance - smallest required center distance + assembly allowance`. The allowance is a design choice to review; it is not supplied by this plan.
4. `C / π` gives only an equivalent circular diameter for a rough visual check. It is **not** the cuff inside diameter: limbs are not circles, padding compresses, and straps need fit/pressure review. Use measured `W1/W2` and an adjustable open cuff/strap concept instead.
5. Cuff width, rail cross-section, fastener size and material cannot be selected from the appearance drawing. They require load cases, interface-pressure limits, actuator data and engineering review.
6. Do not infer motor torque from the leg picture. A later first-order knee load model may use `τ ≈ I·α + m·g·r·sin(θ) + τ_external + τ_friction`; it needs segment mass/inertia, center of mass, motion acceleration, external load and friction. Convert required joint torque through gearbox ratio and efficiency only after the actuator/transmission is selected. The formula is a planning model, not a safety rating.

## Blender build steps

1. **Start the scene.** Open a new file, set Metric/mm display, save immediately to `hardware/cad/wearable_knee_concept.blend`. Make collections named `01_Reference`, `02_Leg_Reference`, `03_Frame`, `04_Cuffs`, `05_Knee_Actuator`, `06_Sensors_Cables`, and `07_Labels_Camera`.
2. **Bring in the PPT look.** In a side orthographic view use `Add > Image > Reference` and select the provided PPT/image reference. Set it to a low opacity, lock it, and place it in `01_Reference`. Add the front view if available. Align only the general silhouette and component locations; do not trace pixels to claim millimetre dimensions.
3. **Create a mannequin reference.** Use simple smooth thigh, shank and foot meshes. Keep these in `02_Leg_Reference`, use a neutral translucent material, and label them `REFERENCE ONLY`. They are fit placeholders, not anatomy or load-bearing parts.
4. **Block the thigh and shank frame.** Use separate beams or curve/mesh profiles following the outside of the leg, with clearance around the knee. Apply transforms before export, add bevels for visualization, and record each assumed profile in a note. Keep left/right rails separate if the concept drawing shows paired rails.
5. **Build cuffs as adjustable parts.** Model open curved bands or soft cuff shells at the measured stations. Add separate strap loops and padding volumes. Use `C1/C2` and limb widths as envelope inputs, but leave fit clearance and pressure values explicitly unresolved until reviewed.
6. **Make the knee assembly.** Put a cylinder/disc on the lateral side centered at `K`; this is the hinge/actuator visual housing. Model the upper and lower attachment plates as separate objects. Add mechanical-stop shapes as visual markers, named `STOP_PLACEHOLDER`. Use the real actuator's CAD when selected; until then use a clearly labeled keep-out box.
7. **Add sensors and cable route.** Place boxes for thigh IMU, shank IMU, knee angle sensor, current monitor in the electronics enclosure, and foot-pressure insole. Use colored materials and names. Draw a flexible cable curve with slack around the knee, avoiding the hinge pinch region in the concept.
8. **Add dimensions and labels.** Create side and front orthographic cameras. Annotate `L1`, `L2`, `C1`, `C2`, `K`, `R`, plus `ACTUATOR TBD`. Show units and a title block stating `CONCEPT / NOT TO SCALE / NOT FOR FABRICATION` until all source dimensions are confirmed.
9. **Review the model.** Check the cuff and rail positions in front and side views, confirm the hinge is visually aligned to `K`, and orbit the model to inspect cable and housing clearance. Save a dated revision and a change note listing which values are measured versus assumed.
10. **Export a view.** Render a three-quarter view plus side/front views. Export GLB if a standalone interactive viewer is useful. Keep the `.blend` as the editable source. Do not send the render or mesh to fabrication as a dimensioned design.

## Geometry to simulator handoff

When the visual blockout is coherent, build a separate articulated representation in Webots: fixed thigh link, one revolute knee joint, shank link, motor, position sensor and virtual IMUs/foot sensors. Use the same `K`, `L1`, `L2` and documented geometry values. Python scenarios provide motion requests and EEG replay. The Webots state should drive the knee pose and the dashboard values. Blender can remain the presentation/rendering scene; avoid maintaining two manually animated sources of truth.

## Still needed before a dimensioned or wearable design

- Actual target-user fit measurements and intended fit range.
- Exact wearable actuator/transmission CAD and performance data.
- Declared operating loads and reviewed range, speed, torque, mass and interface limits.
- Materials, fasteners, rail sections, structural calculations, adjustment/quick-release details and pinch/pressure review.
- A non-powered fit mock-up review, followed by guarded bench characterization and independent safety review before considering any powered wearable evaluation.

This workflow creates a visual and simulation-ready concept. It does not approve fabrication, clinical use or powered wear.
