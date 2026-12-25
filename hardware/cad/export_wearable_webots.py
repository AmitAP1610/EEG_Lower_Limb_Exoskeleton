"""Run in Blender with wearable_knee_concept.blend open. Export in metres, Z up."""

from pathlib import Path

import bmesh
import bpy


def main():
    source = Path(bpy.data.filepath)
    if source.name != "wearable_knee_concept.blend":
        raise RuntimeError("Open wearable_knee_concept.blend before exporting")
    output = source.parents[2] / "simulation" / "webots" / "worlds" / "meshes"
    output.mkdir(parents=True, exist_ok=True)
    view = bpy.context.view_layer
    previous_selection = tuple(bpy.context.selected_objects)
    previous_active = view.objects.active
    parts = {"thigh": [], "shank": []}
    temporary = []
    try:
        for obj in tuple(bpy.context.scene.objects):
            if obj.type not in {"MESH", "CURVE"}:
                continue
            if any(c.name.startswith("07 |") for c in obj.users_collection):
                continue
            name = obj.name.lower()
            if name.startswith("sensor cable"):
                for link in parts:
                    depsgraph = bpy.context.evaluated_depsgraph_get()
                    mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(depsgraph))
                    bm = bmesh.new()
                    bm.from_mesh(mesh)
                    bm.transform(obj.matrix_world)
                    bmesh.ops.bisect_plane(
                        bm, geom=[*bm.verts, *bm.edges, *bm.faces],
                        dist=0.00001, plane_co=(0, 0, 0.455), plane_no=(0, 0, 1),
                        clear_inner=link == "thigh", clear_outer=link == "shank",
                    )
                    bm.to_mesh(mesh)
                    bm.free()
                    cable = bpy.data.objects.new(f"Cable | {link}", mesh)
                    temporary.append(cable)
                    bpy.context.scene.collection.objects.link(cable)
                    parts[link].append(cable)
                continue
            moving = (
                "shank" in name or "ankle" in name or "foot" in name
                or name.startswith("lower knee attachment")
            )
            parts["shank" if moving else "thigh"].append(obj)

        for link, objects in parts.items():
            bpy.ops.object.select_all(action="DESELECT")
            for obj in objects:
                obj.select_set(True)
            bpy.ops.wm.obj_export(
                filepath=str(output / f"{link}.obj"), export_selected_objects=True,
                forward_axis="Y", up_axis="Z", export_materials=True,
                export_uv=False, export_triangulated_mesh=True,
            )
        print(f"Exported wearable links to {output}")
    finally:
        for obj in temporary:
            mesh = obj.data
            bpy.data.objects.remove(obj, do_unlink=True)
            bpy.data.meshes.remove(mesh)
        bpy.ops.object.select_all(action="DESELECT")
        for obj in previous_selection:
            obj.select_set(True)
        view.objects.active = previous_active


if __name__ == "__main__":
    main()
