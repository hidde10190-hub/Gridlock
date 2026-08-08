"""Renders a preview PNG per exported asset (brief section 8: reference sheets).

Re-imports each shipped FBX and renders it, so what you see is the file that
actually ships, not the in-memory scene that produced it. UCX_* collision
hulls are hidden for the render.

Uses the Workbench engine: it needs no GPU, runs headless in ~1s per asset,
and shows silhouette and material colour clearly, which is what a reference
sheet is for.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import veyra_lib as V

RES = 640
SKIP_DIRS = {"LODs", "Sockets", "MaterialVariants", "Landscape", "Textures"}


def setup_render():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = RES
    scene.render.resolution_y = RES
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"

    shading = scene.display.shading
    shading.light = "STUDIO"
    shading.color_type = "MATERIAL"
    shading.show_shadows = True
    shading.show_cavity = True
    scene.display.render_aa = "8"
    scene.world = bpy.data.worlds.new("PreviewWorld")
    scene.world.use_nodes = False
    scene.world.color = (0.05, 0.055, 0.07)


def frame_objects(objects, camera):
    """Place a 3/4 camera that tightly frames the given objects."""
    corners = []
    for obj in objects:
        for corner in obj.bound_box:
            corners.append(obj.matrix_world @ Vector(corner))
    if not corners:
        return
    lo = Vector((min(c.x for c in corners), min(c.y for c in corners),
                 min(c.z for c in corners)))
    hi = Vector((max(c.x for c in corners), max(c.y for c in corners),
                 max(c.z for c in corners)))
    centre = (lo + hi) / 2
    radius = max((hi - lo).length / 2, 1e-3)

    direction = Vector((0.72, -1.0, 0.52)).normalized()
    camera.location = centre + direction * (radius * 3.1)
    camera.rotation_mode = "QUATERNION"
    camera.rotation_quaternion = (centre - camera.location).to_track_quat(
        "-Z", "Y")
    camera.data.type = "PERSP"
    camera.data.lens = 55
    camera.data.clip_start = max(radius * 0.001, 0.01)
    camera.data.clip_end = radius * 40


def render_fbx(fbx_path, out_path):
    V.reset_scene()
    setup_render()

    before = set(bpy.data.objects)
    try:
        bpy.ops.import_scene.fbx(filepath=fbx_path)
    except Exception as exc:
        print("  [skip] %s (%s)" % (os.path.basename(fbx_path), exc))
        return False
    imported = [o for o in bpy.data.objects if o not in before]

    visible = []
    for obj in imported:
        if obj.type != "MESH":
            continue
        if obj.name.upper().startswith("UCX_"):
            obj.hide_render = True
            continue
        visible.append(obj)
    if not visible:
        return False

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam = bpy.data.objects.new("PreviewCam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    frame_objects(visible, cam)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    bpy.context.scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    return True


def build(out_root):
    print("\n=== PREVIEW RENDERS ===")
    sheet_root = os.path.join(out_root, "Documentation", "ReferenceSheets")
    rendered, skipped = 0, 0

    for root, dirs, files in os.walk(out_root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        if os.path.commonpath([root, sheet_root]) == sheet_root:
            continue
        for fname in sorted(files):
            if not fname.lower().endswith(".fbx"):
                continue
            rel = os.path.relpath(root, out_root)
            out_png = os.path.join(sheet_root, rel,
                                   fname[:-4] + ".png")
            if render_fbx(os.path.join(root, fname), out_png):
                rendered += 1
                print("  [preview] %s" % os.path.join(rel, fname[:-4] + ".png"))
            else:
                skipped += 1

    print("[previews] %d rendered, %d skipped -> %s"
          % (rendered, skipped, sheet_root))


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    build(root)
