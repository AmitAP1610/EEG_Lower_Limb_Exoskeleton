"""Generate a preliminary Blender bench-knee layout.

Open Blender 5.x, choose Scripting > Open, and run this file. The file
creates a native .blend model in the project hardware/cad directory.
Every layout dimension is a visual placeholder unless explicitly identified
as a supplier-listed motor output diameter or mass. Not for fabrication.
"""
import bpy
import math
from mathutils import Vector
from pathlib import Path

OUT = Path(r"D:\PROJECT\Exoskeleton\EEG-Controlled Lower-Limb Exoskeleton\hardware\cad")
OUT.mkdir(parents=True, exist_ok=True)
BLEND_PATH = OUT / "preliminary_knee_bench_layout_blender.blend"

# Assumed layout dimensions in mm. Replace these with measured values.
BASE_X, BASE_Y, BASE_T = 420.0, 320.0, 12.0
COLUMN_W, COLUMN_H = 40.0, 520.0
PIVOT_X, PIVOT_Z = 145.0, 330.0
UPPER_LINK_C2C, LOWER_LINK_C2C = 280.0, 300.0
LINK_W, LINK_T = 32.0, 12.0
MOTOR_BOX = (170.0, 120.0, 120.0)  # keep-out placeholder, not actual motor size
PIVOT_DIA = 20.0  # placeholder; bearing and shaft are unselected
SUPPLIER_HOLLOW_OUTPUT_DIA = 18.0  # vendor listing; verify exact variant
SUPPLIER_MOTOR_MASS_KG = 5.5  # vendor listing; verify exact variant

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for collection in list(bpy.data.collections):
    if collection.name not in {"Collection"} and collection.users == 0:
        bpy.data.collections.remove(collection)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.length_unit = "MILLIMETERS"
scene.unit_settings.scale_length = 0.001
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 1600
scene.render.resolution_y = 1100
scene.render.resolution_percentage = 100

root = bpy.data.collections.get("Collection")
root.name = "Bench knee concept"


def material(name, color, roughness=0.55):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    principled = mat.node_tree.nodes.get("Principled BSDF")
    principled.inputs["Base Color"].default_value = (*color, 1.0)
    principled.inputs["Roughness"].default_value = roughness
    return mat


ALUMINUM = material("Aluminium concept", (0.62, 0.69, 0.76))
LINK = material("Link bars", (0.18, 0.38, 0.62))
MOTOR = material("Motor envelope placeholder", (0.88, 0.32, 0.10))
STOP = material("Unrated stop and caution parts", (0.95, 0.62, 0.12))
DARK = material("Fastener and pivot", (0.12, 0.16, 0.20))
TEXT = material("Annotation", (0.05, 0.07, 0.10))


def add_cube(name, location, dimensions, mat, note=""):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if note:
        obj["Design note"] = note
    obj["Prototype status"] = "CONCEPT ONLY — verify dimensions and loads before fabrication"
    return obj


def add_beam(name, start, end, width, thickness, mat, note=""):
    a, b = Vector(start), Vector(end)
    direction = b - a
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(a + b) * 0.5)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = (width, thickness, direction.length)
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(direction.normalized())
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    obj["Design note"] = note or "Assumed center distance; visual layout only"
    obj["Prototype status"] = "CONCEPT ONLY — not a rated structure"
    return obj


def add_cylinder(name, location, radius, depth, mat, note=""):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=radius, depth=depth, location=location, rotation=(math.pi / 2, 0, 0))
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    obj["Design note"] = note
    obj["Prototype status"] = "CONCEPT ONLY — verify fit and load"
    return obj


def add_text(name, body, location, size=14, rotation=(math.pi / 2, 0, 0)):
    bpy.ops.object.text_add(location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.data.body = body
    obj.data.size = size
    obj.data.extrude = 0.15
    obj.data.materials.append(TEXT)
    return obj


# Rigid stand envelope.
add_cube("Base plate — assumed 420×320×12 mm", (0, 0, BASE_T / 2), (BASE_X, BASE_Y, BASE_T), ALUMINUM,
         "Assumed placeholder footprint. Measure actual bench space before changing/fabricating.")
add_cube("Stand upright — assumed 40 mm section", (0, 0, BASE_T + COLUMN_H / 2), (COLUMN_W, COLUMN_W, COLUMN_H), ALUMINUM,
         "Column size and attachment not structurally calculated.")
add_beam("Rear brace left — placeholder", (-18, -18, 55), (-180, -130, 470), 22, 18, ALUMINUM)
add_beam("Rear brace right — placeholder", (18, -18, 55), (180, -130, 470), 22, 18, ALUMINUM)
add_cube("Pivot support cross arm — placeholder", (PIVOT_X / 2, 0, PIVOT_Z), (PIVOT_X + 35, 40, 40), ALUMINUM)

# Pivot cheeks, axis and leg-link envelopes. No human attachment while powered.
add_cube("Pivot cheek near", (PIVOT_X, -32, PIVOT_Z), (80, 18, 90), ALUMINUM, "Bearing carrier placeholder.")
add_cube("Pivot cheek far", (PIVOT_X, 32, PIVOT_Z), (80, 18, 90), ALUMINUM, "Bearing carrier placeholder.")
add_cylinder("Pivot shaft placeholder Ø20", (PIVOT_X, 0, PIVOT_Z), PIVOT_DIA / 2, 92, DARK,
             "Diameter, bearing fit, retention, and material unselected.")
upper_end = (PIVOT_X - UPPER_LINK_C2C * 0.75, 0, PIVOT_Z + UPPER_LINK_C2C * 0.66)
lower_end = (PIVOT_X + LOWER_LINK_C2C * 0.08, 0, PIVOT_Z - LOWER_LINK_C2C * 0.996)
add_beam("Upper link — placeholder 280 mm center distance", upper_end, (PIVOT_X, 0, PIVOT_Z), LINK_W, LINK_T, LINK)
add_beam("Lower link — placeholder 300 mm center distance", (PIVOT_X, 0, PIVOT_Z), lower_end, LINK_W, LINK_T, LINK)
add_cube("Upper sensor/cuff envelope — not for human wear", (upper_end[0], 0, upper_end[2]), (92, 78, 58), ALUMINUM)
add_cube("Lower sensor/cuff envelope — not for human wear", (lower_end[0], 0, lower_end[2]), (92, 78, 58), ALUMINUM)

# Supplier listing gives a hollow output diameter and mass, not motor envelope or mounting face.
motor = add_cube("Motor keep-out envelope — PLACEHOLDER", (PIVOT_X, 105, PIVOT_Z), MOTOR_BOX, MOTOR,
                 "Overall size and mounting pattern are assumed. Listing states hollow output Ø18 mm and 5.5 kg; supplier drawing required.")
motor["Supplier-listed hollow output diameter mm"] = SUPPLIER_HOLLOW_OUTPUT_DIA
motor["Supplier-listed motor mass kg"] = SUPPLIER_MOTOR_MASS_KG
add_cube("Motor mount concept plate — hole pattern TBD", (PIVOT_X, 42, PIVOT_Z), (130, 12, 170), STOP,
         "Do not fabricate; motor face/bolt pattern and loads are unverified.")
add_cube("Upper travel stop block — location/load TBD", (PIVOT_X, -18, PIVOT_Z + 82), (34, 36, 26), STOP)
add_cube("Lower travel stop block — location/load TBD", (PIVOT_X, -18, PIVOT_Z - 108), (34, 36, 26), STOP)
add_cube("Guard keep-out envelope — placeholder", (PIVOT_X, -65, PIVOT_Z), (170, 28, 170), STOP,
         "Translucent conceptual cover envelope; guarding and access review required.")

# Labels visible in the viewport; dimensions are expressly identified as assumptions.
add_text("Title label", "EEG EXOSKELETON | SINGLE-KNEE BENCH LAYOUT", (-195, -175, 590), 18)
add_text("Warning label", "CONCEPT ONLY — ASSUMED mm — NOT FOR FABRICATION OR HUMAN WEAR", (-195, -175, 565), 10)
add_text("Base size label", "BASE 420 x 320 (assumed)", (-195, -175, 18), 9)
add_text("Motor label", "MOTOR BOX PLACEHOLDER\nconfirm drawing; hollow output listed as 18 mm", (PIVOT_X + 95, -68, PIVOT_Z + 55), 8)

# Organize generated objects and save the editable native project.
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj.name not in root.objects:
        for collection in list(obj.users_collection):
            collection.objects.unlink(obj)
        root.objects.link(obj)

scene["Design status"] = "Concept-only bench stand. Not structurally validated. Not for fabrication or human wear."
scene["Units note"] = "Blender scene uses millimetres. Orange motor and stop objects are placeholders."
scene["Known listing facts"] = "Sewa listing states 18 mm hollow output and 5.5 kg motor mass; exact motor variant and dimensions need vendor confirmation."
bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.context.scene.objects:
    if obj.type == "MESH":
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        break
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
print("Saved Blender model to", BLEND_PATH)
