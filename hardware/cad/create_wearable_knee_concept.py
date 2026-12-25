"""Create a Blender concept render of a single-leg knee-assist wearable.

Run from Blender's Scripting workspace. Geometry is illustrative only; dimensions
are visual placeholders and must not be used for fabrication or human wear.
"""
import bpy
import math
from mathutils import Vector
from pathlib import Path

OUT = Path(__file__).resolve().parent
BLEND = OUT / "wearable_knee_concept.blend"
RENDER = OUT / "wearable_knee_concept.png"

# Clear the startup scene.
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for old_collection in list(bpy.data.collections):
    if old_collection.name[:2].isdigit() and not old_collection.all_objects:
        bpy.data.collections.remove(old_collection)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
    for datablock in list(datablocks):
        if datablock.users == 0:
            datablocks.remove(datablock)

scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.length_unit = "MILLIMETERS"
scene.unit_settings.scale_length = 1.0
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "MATERIAL"
scene.display.shading.show_shadows = True
scene.display.shading.show_cavity = True
scene.display.shading.cavity_type = "BOTH"
scene.render.resolution_x = 1500
scene.render.resolution_y = 1500
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(RENDER)
scene.render.film_transparent = False
scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "AgX"

def collection(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c

COL = {
    "leg": collection("01 | Leg reference mannequin"),
    "frame": collection("02 | External support rails"),
    "cuffs": collection("03 | Adjustable padded cuffs"),
    "joint": collection("04 | Knee joint and actuator concept"),
    "sensors": collection("05 | Sensor housings and insole"),
    "cable": collection("06 | Cable route"),
    "stage": collection("07 | Render stage and title"),
}

def material(name, color, metallic=0.0, roughness=0.45):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return m

MAT = {
    "skin": material("Reference mannequin | warm grey", (0.55, 0.60, 0.63), 0.0, 0.68),
    "rail": material("Frame | satin titanium blue", (0.18, 0.30, 0.39), 0.72, 0.28),
    "pad": material("Cuff padding | charcoal textile", (0.055, 0.075, 0.09), 0.0, 0.82),
    "strap": material("Straps | woven graphite", (0.10, 0.14, 0.17), 0.0, 0.75),
    "joint": material("Actuator cover | brushed aluminium", (0.68, 0.73, 0.76), 0.78, 0.26),
    "accent": material("Sensor housings | muted teal", (0.04, 0.40, 0.45), 0.35, 0.3),
    "sole": material("Insole | dark composite", (0.12, 0.17, 0.20), 0.25, 0.5),
    "stage": material("Stage | warm light grey", (0.87, 0.89, 0.90), 0.0, 0.8),
}

def put(obj, name, group, mat, note="Illustrative placeholder geometry"):
    obj.name = name
    if mat:
        obj.data.materials.append(mat)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    COL[group].objects.link(obj)
    obj["Design status"] = "CONCEPT ONLY — NOT FOR FABRICATION"
    obj["Dimensions"] = "Visual placeholder; replace with measured/vendor data"
    obj["Design note"] = note
    return obj

def loft_leg(name, rings, group="leg"):
    # rings are (z, radius_x, radius_y, center_y); smooth elliptical sections.
    n = 48
    verts = []
    faces = []
    for z, rx, ry, cy in rings:
        for j in range(n):
            a = 2 * math.pi * j / n
            verts.append((rx * math.cos(a), cy + ry * math.sin(a), z))
    for i in range(len(rings) - 1):
        for j in range(n):
            a = i * n + j
            b = i * n + (j + 1) % n
            faces.append((a, b, b + n, a + n))
    faces.extend([tuple(reversed(range(n))), tuple((len(rings) - 1) * n + j for j in range(n))])
    mesh = bpy.data.meshes.new(name + " mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(MAT["skin"])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    COL[group].objects.link(obj)
    for p in mesh.polygons:
        p.use_smooth = True
    obj["Design status"] = "REFERENCE ONLY — not an anatomical or load-bearing part"
    obj["Dimensions"] = "Illustrative placeholder"
    return obj

def cube(name, location, dimensions, mat, group, bevel=0.0, note="Illustrative placeholder geometry"):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    o = bpy.context.object
    o.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    put(o, name, group, mat, note)
    if bevel:
        mod = o.modifiers.new("Soft manufactured edges", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        o.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return o

def beam(name, a, b, width, depth, mat, group="frame", note="Rail envelope; section and material not engineered"):
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cube_add(size=1, location=(a + b) * 0.5)
    o = bpy.context.object
    o.dimensions = (width, depth, d.length)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    put(o, name, group, mat, note)
    mod = o.modifiers.new("Edge radius", "BEVEL")
    mod.width = min(width, depth) * 0.18
    mod.segments = 3
    o.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return o

def ellipsoid(name, location, scale, mat, group):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, location=location)
    o = bpy.context.object
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    put(o, name, group, mat)
    for p in o.data.polygons:
        p.use_smooth = True
    return o

def cuff_ring(name, z, rx, ry, tube, mat, group="cuffs", center_y=0.0):
    # Elliptic torus approximates a padded open cuff/strap station.
    n, m = 64, 12
    verts, faces = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        cx, cy = rx * math.cos(a), center_y + ry * math.sin(a)
        nx, ny = math.cos(a) / rx, math.sin(a) / ry
        ln = math.hypot(nx, ny)
        nx, ny = nx / ln, ny / ln
        for j in range(m):
            b = 2 * math.pi * j / m
            verts.append((cx + tube * math.cos(b) * nx,
                          cy + tube * math.cos(b) * ny,
                          z + tube * math.sin(b)))
    for i in range(n):
        for j in range(m):
            a = i * m + j
            b = i * m + (j + 1) % m
            c = ((i + 1) % n) * m + (j + 1) % m
            d = ((i + 1) % n) * m + j
            faces.append((a, b, c, d))
    mesh = bpy.data.meshes.new(name + " mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    o = bpy.data.objects.new(name, mesh)
    COL[group].objects.link(o)
    for p in mesh.polygons:
        p.use_smooth = True
    o["Design status"] = "CONCEPT ONLY — cuff fit and pressure not evaluated"
    o["Dimensions"] = "Placeholder; derive from measured fit range"
    return o

def cylinder_x(name, location, radius, depth, mat, group="joint"):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=radius, depth=depth,
                                        location=location, rotation=(0, math.pi / 2, 0))
    o = bpy.context.object
    put(o, name, group, mat, "Knee actuator housing envelope; actuator not selected")
    mod = o.modifiers.new("Edge radius", "BEVEL")
    mod.width = 0.003
    mod.segments = 3
    o.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return o

def curve_path(name, points, bevel, mat, group="cable"):
    data = bpy.data.curves.new(name + " path", "CURVE")
    data.dimensions = "3D"
    data.resolution_u = 16
    data.bevel_depth = bevel
    data.bevel_resolution = 4
    spline = data.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for bp, co in zip(spline.bezier_points, points):
        bp.co = co
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new(name, data)
    COL[group].objects.link(o)
    put(o, name, group, mat, "Flexible cable route placeholder; check motion clearance")
    return o

# Neutral mannequin, approximately 0.95 m from upper thigh to floor for visual layout only.
loft_leg("Leg reference | thigh", [
    (0.48, .072, .083, .015), (.56, .085, .097, .010), (.68, .095, .108, .005),
    (.78, .105, .120, .000), (.88, .112, .125, .000), (.97, .106, .118, -.005),
])
ellipsoid("Leg reference | knee", (0, 0.004, .455), (.082, .090, .090), MAT["skin"], "leg")
loft_leg("Leg reference | shank", [
    (.105, .048, .052, .015), (.17, .055, .060, .012), (.28, .064, .070, .012),
    (.39, .071, .080, .010), (.47, .073, .082, .008),
])
ellipsoid("Leg reference | ankle", (0, -.005, .105), (.053, .056, .078), MAT["skin"], "leg")
ellipsoid("Leg reference | foot volume", (0, -.110, .065), (.070, .180, .052), MAT["skin"], "leg")

# Four padded cuff/strap stations. The torus loops are visual placeholders.
cuff_ring("Thigh cuff | upper padded band", .845, .123, .133, .013, MAT["pad"])
cuff_ring("Thigh cuff | lower padded band", .670, .106, .119, .013, MAT["pad"])
cuff_ring("Shank cuff | upper padded band", .365, .080, .088, .012, MAT["pad"])
cuff_ring("Shank cuff | lower padded band", .190, .066, .073, .012, MAT["pad"])
cuff_ring("Thigh strap | upper", .872, .126, .136, .006, MAT["strap"])
cuff_ring("Thigh strap | lower", .646, .104, .116, .006, MAT["strap"])
cuff_ring("Shank strap | upper", .386, .082, .090, .006, MAT["strap"])
cuff_ring("Shank strap | lower", .168, .064, .071, .006, MAT["strap"])

for station, x, y, z in (
    ("upper thigh", .061, -.123, .872),
    ("lower thigh", .053, -.103, .646),
    ("upper shank", .041, -.080, .386),
    ("lower shank", .032, -.064, .168),
):
    cube(f"Strap adjuster | {station}", (x, y, z), (.034, .013, .025),
         MAT["strap"], "cuffs", .004, "Illustrative strap adjuster")
    cube(f"Strap adjuster slider | {station}", (x, y - .007, z), (.021, .004, .007),
         MAT["joint"], "cuffs", .001)

# Two external rail lines on both sides of the leg; these are not load-rated parts.
for side, sx in (("outer", 1), ("inner", -1)):
    x = sx * .112
    beam(f"Thigh rail | {side} | upper segment", (x, .014, .835), (x, .014, .510), .023, .028, MAT["rail"])
    beam(f"Shank rail | {side} | lower segment", (x, .014, .405), (x, .014, .185), .023, .028, MAT["rail"])
    # Short attachment bridges remain separate named parts.
    for z, width_y, label in ((.845, .020, "upper thigh"), (.670, .018, "lower thigh"),
                              (.365, .018, "upper shank"), (.190, .016, "lower shank")):
        beam(f"Cuff bridge | {side} | {label}", (sx*.108, -.012, z), (sx*.128, -.012, z), .014, width_y, MAT["rail"], "cuffs")

# Lateral knee hinge and an unselected actuator envelope.
cylinder_x("Knee pivot | outer bearing cap", (.137, .012, .455), .048, .025, MAT["joint"])
cylinder_x("Knee actuator housing | placeholder envelope", (.164, .012, .455), .065, .043, MAT["rail"])
cylinder_x("Knee pivot | visible centre cap", (.188, .012, .455), .021, .009, MAT["joint"])
beam("Upper knee attachment plate | outer", (.119, .008, .510), (.119, .008, .480), .040, .018, MAT["joint"], "joint", "Plate shape placeholder; mount pattern TBD")
beam("Lower knee attachment plate | outer", (.119, .008, .430), (.119, .008, .405), .040, .018, MAT["joint"], "joint", "Plate shape placeholder; mount pattern TBD")

# Small sensor housings on thigh/shank, mirrored to show a clean component layout.
cube("Thigh IMU enclosure | outer", (.132, -.018, .755), (.040, .046, .026), MAT["accent"], "sensors", .004, "Virtual/physical IMU position placeholder")
cube("Shank IMU enclosure | outer", (.132, -.018, .285), (.036, .042, .024), MAT["accent"], "sensors", .004, "Virtual/physical IMU position placeholder")
cube("Knee angle sensor enclosure | placeholder", (.175, -.010, .455), (.022, .030, .026), MAT["accent"], "sensors", .003, "Sensor model and mounting TBD")

# Foot insole with three visually indicated pressure pads.
cube("Foot pressure insole | concept plate", (0, -.125, .026), (.132, .345, .014), MAT["sole"], "sensors", .020, "Outline and fit placeholder; not a shoe insert design")
ellipsoid("Foot pressure pad | heel", (0, .000, .039), (.022, .028, .005), MAT["accent"], "sensors")
ellipsoid("Foot pressure pad | forefoot left", (-.035, -.235, .039), (.020, .026, .005), MAT["accent"], "sensors")
ellipsoid("Foot pressure pad | forefoot right", (.035, -.235, .039), (.020, .026, .005), MAT["accent"], "sensors")

# Cable loop follows one side while leaving a visible slack loop at the knee.
curve_path("Sensor cable | protected outer route", [
    (.145, -.047, .770), (.150, -.055, .635), (.196, -.055, .535),
    (.200, -.060, .485), (.150, -.055, .375), (.148, -.050, .265), (.132, -.040, .205),
    (.126, -.023, .175), (.095, .015, .105), (.064, .024, .043),
], .0032, MAT["accent"])

# Separate concept warning label, visible in the render.
label = cube("Concept label plaque", (0, -.325, .960), (.46, .010, .058), MAT["rail"], "stage", .005,
             "Status label only")
bpy.ops.object.text_add(location=(-.218, -.332, .951), rotation=(math.pi/2, 0, 0))
txt = bpy.context.object
txt.data.body = "CONCEPT ONLY | NOT FOR FABRICATION"
txt.data.size = .020
txt.data.extrude = .00015
txt.data.align_x = "LEFT"
put(txt, "Visible warning | CONCEPT ONLY NOT FOR FABRICATION", "stage", MAT["stage"], "Status notice")

# Neutral studio floor and lighting.
cube("Studio floor", (0, 0, -.018), (2.2, 2.2, .025), MAT["stage"], "stage", .01, "Render stage")
world = bpy.data.worlds.new("Soft studio world") if not bpy.data.worlds else bpy.data.worlds[0]
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (.78, .82, .86, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = .55

def area(name, location, energy, size, target):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.shape = "DISK"
    data.size = size
    o = bpy.data.objects.new(name, data)
    COL["stage"].objects.link(o)
    o.location = location
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()

area("Key softbox", (1.0, -1.5, 1.7), 420, 1.2, (0, 0, .48))
area("Fill softbox", (-1.0, -.6, .8), 270, 1.0, (0, 0, .48))
area("Rim softbox", (.2, .8, 1.3), 500, .8, (0, 0, .48))

camera_data = bpy.data.cameras.new("Product three-quarter camera")
camera = bpy.data.objects.new("Product three-quarter camera", camera_data)
COL["stage"].objects.link(camera)
camera.location = (1.05, -2.15, 1.15)
target = Vector((0.0, -0.035, .48))
camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
camera_data.type = "ORTHO"
camera_data.ortho_scale = 1.28
scene.camera = camera

scene.render.filepath = str(RENDER)
scene["Project"] = "EEG-Controlled Lower-Limb Exoskeleton | wearable knee-assist concept"
scene["Status"] = "CONCEPT ONLY — NOT FOR FABRICATION — NOT VALIDATED FOR HUMAN WEAR"
scene["Units"] = "Metric; displayed in millimetres. All model dimensions are illustrative placeholders."
scene["Reference"] = "PPT-inspired silhouette and the project's wearable concept drawing; not traced to scale."

# Save source and render a review image.
bpy.ops.object.select_all(action="DESELECT")
layout = bpy.data.workspaces.get("Layout")
if layout and bpy.context.window:
    for screen in layout.screens:
        for screen_area in screen.areas:
            if screen_area.type == "VIEW_3D":
                viewport = screen_area.spaces.active
                viewport.region_3d.view_perspective = "CAMERA"
                viewport.overlay.show_overlays = False
                viewport.shading.color_type = "MATERIAL"
    bpy.context.window.workspace = layout
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND))
bpy.ops.render.render(write_still=True)
print(f"Saved concept Blender file: {BLEND}")
print(f"Saved review render: {RENDER}")
