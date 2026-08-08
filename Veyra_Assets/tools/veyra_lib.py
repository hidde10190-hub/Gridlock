"""
veyra_lib - core helpers for the Veyra: Shattered Skies procedural asset pipeline.

Conventions enforced by this module:
  * Authoring units are Blender metres. The FBX exporter writes centimetres,
    so Unreal receives 1 unit = 1 cm as required by the brief.
  * Every exported asset ships as <Asset>.fbx (LOD0 + UCX_<Asset>_00 collision),
    with reduced LODs written alongside into an LODs/ subfolder.
  * Materials are Principled BSDF with explicit base colour / roughness /
    metallic / emissive so they survive the FBX round-trip into UE.

Nothing in here is game logic - it is authoring tooling only.
"""

import bpy
import bmesh
import csv
import json
import math
import os
from mathutils import Vector, Matrix, Euler

# --------------------------------------------------------------------------
# scene management
# --------------------------------------------------------------------------


def reset_scene():
    """Wipe the file back to an empty scene, including orphaned datablocks."""
    _MATERIAL_CACHE.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for collection in (
        bpy.data.meshes,
        bpy.data.materials,
        bpy.data.armatures,
        bpy.data.objects,
        bpy.data.images,
        bpy.data.actions,
    ):
        for block in list(collection):
            try:
                collection.remove(block)
            except Exception:
                pass
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0


def deselect_all():
    for obj in bpy.context.scene.objects:
        obj.select_set(False)


def activate(obj):
    """Make obj the sole selected + active object (required by most operators)."""
    deselect_all()
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    return obj


# --------------------------------------------------------------------------
# primitive construction
# --------------------------------------------------------------------------


# Global density multiplier for *round* forms only. Raising it smooths
# cylinders/cones/spheres/tori without altering any silhouette, which is how
# each asset family is tuned into its target triangle budget. Faceted forms
# (add_prism / add_crystal) ignore it - their side count IS the silhouette.
DETAIL = 1.0


def set_detail(value):
    global DETAIL
    DETAIL = value


def _seg(n, minimum=3):
    return max(minimum, int(round(n * DETAIL)))


def _finish(bm, name):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _place(obj, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    obj.location = Vector(loc)
    obj.rotation_euler = Euler([math.radians(a) for a in rot], "XYZ")
    obj.scale = Vector(scale)
    return obj


def add_box(name, size=(1, 1, 1), loc=(0, 0, 0), rot=(0, 0, 0)):
    """Axis-aligned box centred on its own origin. size is full extent in metres."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    return _place(_finish(bm, name), loc, rot)


def add_cylinder(name, radius=0.5, height=1.0, segments=12, cap=True,
                 loc=(0, 0, 0), rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=cap,
        cap_tris=False,
        segments=_seg(segments),
        radius1=radius,
        radius2=radius,
        depth=height,
    )
    return _place(_finish(bm, name), loc, rot)


def add_cone(name, radius_bottom=0.5, radius_top=0.0, height=1.0, segments=12,
             cap=True, loc=(0, 0, 0), rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=cap,
        cap_tris=False,
        segments=_seg(segments),
        radius1=radius_bottom,
        radius2=radius_top,
        depth=height,
    )
    return _place(_finish(bm, name), loc, rot)


def add_sphere(name, radius=0.5, segments=16, rings=8, loc=(0, 0, 0), rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(
        bm, u_segments=_seg(segments), v_segments=_seg(rings), radius=radius
    )
    return _place(_finish(bm, name), loc, rot)


def add_icosphere(name, radius=0.5, subdivisions=2, loc=(0, 0, 0), rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=radius)
    return _place(_finish(bm, name), loc, rot)


def add_torus(name, major_radius=1.0, minor_radius=0.15, major_segments=16,
              minor_segments=8, loc=(0, 0, 0), rot=(0, 0, 0)):
    bm = bmesh.new()
    major_segments = _seg(major_segments)
    minor_segments = _seg(minor_segments)
    verts = []
    for i in range(major_segments):
        a = 2 * math.pi * i / major_segments
        centre = Vector((math.cos(a) * major_radius, math.sin(a) * major_radius, 0))
        radial = Vector((math.cos(a), math.sin(a), 0))
        ring = []
        for j in range(minor_segments):
            b = 2 * math.pi * j / minor_segments
            p = centre + radial * (math.cos(b) * minor_radius)
            p.z += math.sin(b) * minor_radius
            ring.append(bm.verts.new(p))
        verts.append(ring)
    bm.verts.ensure_lookup_table()
    for i in range(major_segments):
        ni = (i + 1) % major_segments
        for j in range(minor_segments):
            nj = (j + 1) % minor_segments
            bm.faces.new((verts[i][j], verts[ni][j], verts[ni][nj], verts[i][nj]))
    bm.normal_update()
    return _place(_finish(bm, name), loc, rot)


def add_prism(name, radius=0.5, height=1.0, sides=6, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Regular n-gon prism - the workhorse for crystal and pillar forms.

    Deliberately bypasses DETAIL: the facet count is the read of the shape.
    """
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=max(3, sides),
        radius1=radius,
        radius2=radius,
        depth=height,
    )
    return _place(_finish(bm, name), loc, rot)


def add_crystal(name, radius=0.5, height=2.0, sides=6, tip_ratio=0.28,
                base_ratio=0.12, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Shard form: tapered base, straight shaft, faceted point. Core Veyra motif."""
    bm = bmesh.new()
    shaft = height * (1.0 - tip_ratio - base_ratio)
    z0 = -height / 2
    rings = [
        (z0, radius * 0.55),
        (z0 + height * base_ratio, radius),
        (z0 + height * base_ratio + shaft, radius * 0.82),
    ]
    ring_verts = []
    for z, r in rings:
        ring = []
        for i in range(sides):
            a = 2 * math.pi * i / sides
            ring.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, z)))
        ring_verts.append(ring)
    tip = bm.verts.new((0, 0, height / 2))
    bm.verts.ensure_lookup_table()

    for k in range(len(ring_verts) - 1):
        lower, upper = ring_verts[k], ring_verts[k + 1]
        for i in range(sides):
            ni = (i + 1) % sides
            bm.faces.new((lower[i], lower[ni], upper[ni], upper[i]))
    top = ring_verts[-1]
    for i in range(sides):
        ni = (i + 1) % sides
        bm.faces.new((top[i], top[ni], tip))
    bm.faces.new(tuple(reversed(ring_verts[0])))
    bm.normal_update()
    return _place(_finish(bm, name), loc, rot)


def add_plane_grid(name, size_x=4.0, size_y=4.0, cuts_x=1, cuts_y=1,
                   loc=(0, 0, 0), rot=(0, 0, 0)):
    bm = bmesh.new()
    verts = {}
    for iy in range(cuts_y + 1):
        for ix in range(cuts_x + 1):
            x = -size_x / 2 + size_x * ix / cuts_x
            y = -size_y / 2 + size_y * iy / cuts_y
            verts[(ix, iy)] = bm.verts.new((x, y, 0))
    bm.verts.ensure_lookup_table()
    for iy in range(cuts_y):
        for ix in range(cuts_x):
            bm.faces.new(
                (
                    verts[(ix, iy)],
                    verts[(ix + 1, iy)],
                    verts[(ix + 1, iy + 1)],
                    verts[(ix, iy + 1)],
                )
            )
    bm.normal_update()
    return _place(_finish(bm, name), loc, rot)


def add_heightfield(name, size_x, size_y, cuts_x, cuts_y, height_fn,
                    loc=(0, 0, 0)):
    """Grid displaced by height_fn(u, v) -> z, where u/v run 0..1."""
    bm = bmesh.new()
    verts = {}
    for iy in range(cuts_y + 1):
        for ix in range(cuts_x + 1):
            u = ix / cuts_x
            v = iy / cuts_y
            x = -size_x / 2 + size_x * u
            y = -size_y / 2 + size_y * v
            verts[(ix, iy)] = bm.verts.new((x, y, height_fn(u, v)))
    bm.verts.ensure_lookup_table()
    for iy in range(cuts_y):
        for ix in range(cuts_x):
            bm.faces.new(
                (
                    verts[(ix, iy)],
                    verts[(ix + 1, iy)],
                    verts[(ix + 1, iy + 1)],
                    verts[(ix, iy + 1)],
                )
            )
    bm.normal_update()
    return _place(_finish(bm, name), loc)


# --------------------------------------------------------------------------
# mesh operations
# --------------------------------------------------------------------------


def apply_transforms(obj):
    activate(obj)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return obj


def join(objects, name):
    """Join a list of objects into one, applying transforms first."""
    objects = [o for o in objects if o is not None]
    if not objects:
        raise ValueError("join() received no objects")
    for obj in objects:
        apply_transforms(obj)
    if len(objects) == 1:
        objects[0].name = name
        objects[0].data.name = name
        return objects[0]
    deselect_all()
    for obj in objects:
        obj.select_set(True)
    target = objects[0]
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.join()
    target.name = name
    target.data.name = name
    return target


def mirror_x(obj, merge=True):
    """Mirror across X and apply - used to keep character halves symmetric."""
    activate(obj)
    mod = obj.modifiers.new("Mirror", "MIRROR")
    mod.use_axis = (True, False, False)
    mod.use_mirror_merge = merge
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def bevel(obj, width=0.01, segments=1, angle_limit=45.0):
    activate(obj)
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(angle_limit)
    mod.harden_normals = False
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def solidify(obj, thickness=0.05, offset=-1.0):
    activate(obj)
    mod = obj.modifiers.new("Solidify", "SOLIDIFY")
    mod.thickness = thickness
    mod.offset = offset
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def subdivide(obj, levels=1, smooth=True):
    """Catmull-Clark (or simple) subdivision.

    Blocky primitives + one subsurf level is what produces the stylized
    heroic forms the brief asks for, while keeping the underlying topology
    quad-dominant and predictable.
    """
    activate(obj)
    mod = obj.modifiers.new("Subsurf", "SUBSURF")
    mod.subdivision_type = "CATMULL_CLARK" if smooth else "SIMPLE"
    mod.levels = levels
    mod.render_levels = levels
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def voxel_remesh(obj, voxel_size=0.02, adaptivity=0.0):
    """Rebuild obj as a single continuous surface at the given voxel size.

    Required before smoothing any mesh assembled from overlapping primitives.
    join() only concatenates shells, it does not weld them - and Catmull-Clark
    then shrinks every closed shell toward its own centroid independently,
    which tears an assembled body apart at the joints. Voxel remeshing unions
    the shells first, so subsequent smoothing acts on one watertight skin.
    """
    activate(obj)
    mod = obj.modifiers.new("Remesh", "REMESH")
    mod.mode = "VOXEL"
    mod.voxel_size = voxel_size
    mod.adaptivity = adaptivity
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def decimate_to(obj, target_tris):
    """Collapse-decimate down to roughly target_tris, if already above it."""
    current = tri_count(obj)
    if current <= target_tris or current == 0:
        return obj
    activate(obj)
    mod = obj.modifiers.new("Decimate", "DECIMATE")
    mod.decimate_type = "COLLAPSE"
    mod.ratio = max(0.01, target_tris / float(current))
    mod.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def boolean(obj, cutter, operation="DIFFERENCE", delete_cutter=True):
    activate(obj)
    mod = obj.modifiers.new("Boolean", "BOOLEAN")
    mod.operation = operation
    mod.object = cutter
    mod.solver = "EXACT"
    bpy.ops.object.modifier_apply(modifier=mod.name)
    if delete_cutter:
        bpy.data.objects.remove(cutter, do_unlink=True)
    return obj


def triangulate_ngons(obj):
    """Brief requires no ngons. Quads are kept; 5+ sided faces get split."""
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    ngons = [f for f in bm.faces if len(f.verts) > 4]
    if ngons:
        bmesh.ops.triangulate(bm, faces=ngons, quad_method="BEAUTY",
                              ngon_method="BEAUTY")
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return obj


def merge_doubles(obj, distance=0.0001):
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=distance)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return obj


def shade_smooth_by_angle(obj, angle=40.0):
    activate(obj)
    try:
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))
    except (AttributeError, RuntimeError):
        try:
            bpy.ops.object.shade_auto_smooth(angle=math.radians(angle))
        except (AttributeError, RuntimeError):
            bpy.ops.object.shade_flat()
    return obj


def set_origin_to_base(obj):
    """Drop the origin to the centre of the object's footprint at its lowest Z.

    Matters in Unreal: props placed on terrain should sit on their pivot.
    """
    apply_transforms(obj)
    coords = [obj.matrix_world @ v.co for v in obj.data.vertices]
    if not coords:
        return obj
    min_z = min(c.z for c in coords)
    cx = (min(c.x for c in coords) + max(c.x for c in coords)) / 2
    cy = (min(c.y for c in coords) + max(c.y for c in coords)) / 2
    offset = Vector((cx, cy, min_z))
    mesh = obj.data
    for v in mesh.vertices:
        v.co -= offset
    mesh.update()
    obj.location += offset
    apply_transforms(obj)
    return obj


def tri_count(obj):
    mesh = obj.data
    return sum(max(0, len(p.vertices) - 2) for p in mesh.polygons)


def bounds(obj):
    coords = [obj.matrix_world @ v.co for v in obj.data.vertices]
    if not coords:
        return Vector((0, 0, 0)), Vector((0, 0, 0))
    lo = Vector((min(c.x for c in coords), min(c.y for c in coords),
                 min(c.z for c in coords)))
    hi = Vector((max(c.x for c in coords), max(c.y for c in coords),
                 max(c.z for c in coords)))
    return lo, hi


# --------------------------------------------------------------------------
# materials
# --------------------------------------------------------------------------

_MATERIAL_CACHE = {}


def make_material(name, base_color, roughness=0.6, metallic=0.0,
                  emissive=None, emissive_strength=3.0, alpha=1.0):
    """Principled BSDF material. base_color/emissive are RGB 0..1 tuples."""
    cached = _MATERIAL_CACHE.get(name)
    if cached is not None:
        try:
            if cached.name in bpy.data.materials:
                return cached
        except ReferenceError:
            # datablock was freed by a scene reset - fall through and rebuild
            _MATERIAL_CACHE.pop(name, None)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    r, g, b = base_color
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    if alpha < 1.0:
        mat.blend_method = "BLEND" if hasattr(mat, "blend_method") else mat.blend_method
    if emissive is not None:
        er, eg, eb = emissive
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (er, eg, eb, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emissive_strength
        elif "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = (er, eg, eb, 1.0)
    mat.diffuse_color = (r, g, b, alpha)
    _MATERIAL_CACHE[name] = mat
    return mat


def assign_material(obj, mat, slot_replace=True):
    if slot_replace:
        obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj


def assign_material_to_selection(obj, mat, predicate):
    """Add mat as an extra slot and apply it to faces where predicate(face) is True."""
    if mat.name not in [m.name for m in obj.data.materials if m]:
        obj.data.materials.append(mat)
    slot_index = [m.name for m in obj.data.materials].index(mat.name)
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    for face in bm.faces:
        if predicate(face):
            face.material_index = slot_index
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return obj


# --------------------------------------------------------------------------
# UVs
# --------------------------------------------------------------------------


def uv_unwrap(obj, angle_limit=66.0, island_margin=0.0, correct_aspect=True):
    """Smart-project unwrap. Non-overlapping by construction.

    island_margin defaults to 0 on purpose - uv_pack() applies the real
    spacing afterwards, and a margin here would be compounded per island and
    silently cost a large slice of UV coverage.
    """
    activate(obj)
    if not obj.data.uv_layers:
        obj.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    try:
        bpy.ops.uv.smart_project(
            angle_limit=math.radians(angle_limit),
            island_margin=island_margin,
            correct_aspect=correct_aspect,
            scale_to_bounds=False,
        )
    except RuntimeError:
        bpy.ops.uv.cube_project(cube_size=1.0)
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


def uv_pack(obj, margin=0.006):
    """Normalise texel density across islands, then pack tightly.

    average_islands_scale is what gives related assets consistent texel
    density; the tight margin is what pushes coverage toward the 85% target.
    """
    activate(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    try:
        bpy.ops.uv.average_islands_scale()
    except RuntimeError:
        pass
    # CONCAVE shape matching nests irregular hard-surface islands far more
    # tightly than bounding-box packing, which is what gets coverage up.
    variants = [
        dict(margin=margin, rotate=True, scale=True,
             shape_method="CONCAVE", rotate_method="ANY"),
        dict(margin=margin, rotate=True, scale=True),
        dict(margin=margin, rotate=True),
    ]
    for kwargs in variants:
        try:
            bpy.ops.uv.pack_islands(**kwargs)
            break
        except (RuntimeError, TypeError):
            continue
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


def uv_coverage(obj):
    """Fraction of the 0..1 UV square occupied by faces. Brief targets 85%+."""
    mesh = obj.data
    if not mesh.uv_layers:
        return 0.0
    uv = mesh.uv_layers.active.data
    total = 0.0
    for poly in mesh.polygons:
        loops = [uv[i].uv for i in poly.loop_indices]
        area = 0.0
        for i in range(len(loops)):
            a = loops[i]
            b = loops[(i + 1) % len(loops)]
            area += a.x * b.y - b.x * a.y
        total += abs(area) / 2.0
    return total


# --------------------------------------------------------------------------
# LODs
# --------------------------------------------------------------------------


def make_lods(obj, ratios=(0.55, 0.28), suffix_base=None):
    """Duplicate + decimate obj into reduced copies.

    Returns [lod1, lod2, ...]. The source object is left untouched as LOD0.
    """
    base_name = suffix_base or obj.name
    lods = []
    for index, ratio in enumerate(ratios, start=1):
        activate(obj)
        bpy.ops.object.duplicate()
        dup = bpy.context.view_layer.objects.active
        dup.name = "%s_LOD%d" % (base_name, index)
        dup.data.name = dup.name
        mod = dup.modifiers.new("Decimate", "DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = ratio
        mod.use_collapse_triangulate = True
        activate(dup)
        bpy.ops.object.modifier_apply(modifier=mod.name)
        lods.append(dup)
    return lods


# --------------------------------------------------------------------------
# collision
# --------------------------------------------------------------------------


def make_ucx_box(source, name=None, index=0, padding=0.0):
    """Single box hull around the source bounds - cheapest usable collision."""
    lo, hi = bounds(source)
    size = (hi - lo) + Vector((padding * 2,) * 3)
    centre = (lo + hi) / 2
    ucx = add_box(
        name or "UCX_%s_%02d" % (source.name, index),
        size=(max(size.x, 1e-4), max(size.y, 1e-4), max(size.z, 1e-4)),
        loc=centre,
    )
    apply_transforms(ucx)
    return ucx


def make_ucx_hull(source, name=None, index=0, decimate_to=0.25):
    """Convex hull of the source mesh, simplified. Good for organic props."""
    activate(source)
    bpy.ops.object.duplicate()
    dup = bpy.context.view_layer.objects.active
    dup.name = name or "UCX_%s_%02d" % (source.name, index)
    dup.data.name = dup.name
    dup.data.materials.clear()

    if decimate_to < 1.0 and len(dup.data.vertices) > 64:
        mod = dup.modifiers.new("Decimate", "DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = decimate_to
        activate(dup)
        bpy.ops.object.modifier_apply(modifier=mod.name)

    mesh = dup.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.convex_hull(bm, input=bm.verts, use_existing_faces=False)
    bmesh.ops.delete(
        bm,
        geom=[f for f in bm.faces if not f.is_valid],
        context="FACES",
    )
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    merge_doubles(dup, 0.001)
    return dup


def make_ucx_capsule(name, radius, height, loc=(0, 0, 0), segments=12):
    """Capsule-shaped collision proxy - the character hitbox primitive."""
    obj = add_cylinder(name, radius=radius, height=max(height - 2 * radius, 0.01),
                       segments=segments, loc=(loc[0], loc[1], loc[2]))
    apply_transforms(obj)
    return obj


def make_ucx_hulls_from_parts(parts, base_name, decimate_to=0.4,
                              min_size=0.0):
    """One convex hull per source part.

    Required for any structure a player moves through or over. A single hull
    around a whole POI would fill every courtyard, doorway and deck gap with
    solid collision; hulling the parts individually keeps interiors open, and
    unlike per-part AABBs it stays tight around rotated pieces such as ramps.
    """
    hulls = []
    for i, part in enumerate(parts):
        lo, hi = bounds(part)
        if min_size and max(hi - lo) < min_size:
            continue
        hull = make_ucx_hull(part, "UCX_%s_%02d" % (base_name, len(hulls)),
                             decimate_to=decimate_to)
        hulls.append(hull)
    return hulls


def make_ucx_boxes_from_parts(parts, base_name, padding=0.0):
    """One UCX box per source part - keeps multi-volume structures walkable."""
    hulls = []
    for i, part in enumerate(parts):
        hulls.append(make_ucx_box(part, "UCX_%s_%02d" % (base_name, i),
                                  padding=padding))
    return hulls


# --------------------------------------------------------------------------
# export
# --------------------------------------------------------------------------


def export_fbx(objects, filepath, apply_modifiers=True):
    """Export the given objects to FBX using Unreal-friendly settings.

    Blender metres -> FBX centimetres, +Y up / -Z forward, which is what the
    UE FBX importer expects for a Z-up authoring package.
    """
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    deselect_all()
    has_armature = False
    for obj in objects:
        obj.select_set(True)
        if obj.type == "ARMATURE":
            has_armature = True
    bpy.context.view_layer.objects.active = objects[0]

    kwargs = dict(
        filepath=filepath,
        use_selection=True,
        apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_NONE",
        global_scale=1.0,
        axis_forward="-Z",
        axis_up="Y",
        object_types={"MESH", "ARMATURE", "EMPTY"},
        use_mesh_modifiers=apply_modifiers,
        mesh_smooth_type="FACE",
        use_tspace=True,
        use_custom_props=False,
        add_leaf_bones=False,
        primary_bone_axis="Y",
        secondary_bone_axis="X",
        bake_anim=False,
        path_mode="COPY",
        embed_textures=False,
    )
    if not has_armature:
        kwargs["object_types"] = {"MESH", "EMPTY"}
    bpy.ops.export_scene.fbx(**kwargs)
    return filepath


# --------------------------------------------------------------------------
# asset finalisation - the single entry point every generator uses
# --------------------------------------------------------------------------


def finalize_asset(obj, name, out_dir, manifest, category, biome="-",
                   lod_ratios=(0.55, 0.28), collision="hull",
                   collision_parts=None, texture_res=1024, notes="",
                   uv_angle=66.0, uv_margin=0.0, smooth_angle=40.0,
                   origin_to_base=True, extra_objects=None):
    """Clean up, unwrap, build LODs + UCX, export FBX, and record the manifest row.

    collision:
      "hull"        - one convex hull around the whole mesh
      "box"         - one AABB
      "parts"       - one AABB per object in collision_parts
      "precomputed" - collision_parts are already-built UCX objects, used
                      as-is. This is how pieces with apertures (doorways,
                      windows, arches) keep their openings physically open:
                      the hulls are derived from the solid sub-parts before
                      they get joined into a single mesh.
      "none"
    """
    obj.name = name
    obj.data.name = name

    merge_doubles(obj)
    triangulate_ngons(obj)
    if origin_to_base:
        set_origin_to_base(obj)
    else:
        apply_transforms(obj)
    shade_smooth_by_angle(obj, smooth_angle)
    uv_unwrap(obj, angle_limit=uv_angle, island_margin=uv_margin)
    uv_pack(obj, margin=0.006)

    if collision == "precomputed" and collision_parts:
        hulls = list(collision_parts)
        for index, hull in enumerate(hulls):
            hull.name = "UCX_%s_%02d" % (name, index)
            hull.data.name = hull.name
    elif collision == "hull":
        hulls = [make_ucx_hull(obj, "UCX_%s_00" % name)]
    elif collision == "box":
        hulls = [make_ucx_box(obj, "UCX_%s_00" % name)]
    elif collision == "parts" and collision_parts:
        hulls = make_ucx_boxes_from_parts(collision_parts, name)
    else:
        hulls = []

    lods = make_lods(obj, lod_ratios, suffix_base=name)

    main_path = os.path.join(out_dir, "%s.fbx" % name)
    export_fbx([obj] + hulls + list(extra_objects or []), main_path)

    lod_dir = os.path.join(out_dir, "LODs")
    for lod in lods:
        export_fbx([lod], os.path.join(lod_dir, "%s.fbx" % lod.name))

    lo, hi = bounds(obj)
    dims = hi - lo
    manifest.add(
        name=name,
        category=category,
        biome=biome,
        tris_lod0=tri_count(obj),
        tris_lods=[tri_count(l) for l in lods],
        materials=[m.name for m in obj.data.materials if m],
        uv_coverage=round(uv_coverage(obj) * 100, 1),
        collision="%d x UCX" % len(hulls) if hulls else "none",
        size_cm=(round(dims.x * 100), round(dims.y * 100), round(dims.z * 100)),
        texture_res=texture_res,
        fbx=os.path.relpath(main_path, os.path.dirname(out_dir)).replace("\\", "/"),
        notes=notes,
    )

    for extra in hulls + lods:
        bpy.data.objects.remove(extra, do_unlink=True)
    return obj


# --------------------------------------------------------------------------
# manifest
# --------------------------------------------------------------------------

COLUMNS = [
    "name",
    "category",
    "biome",
    "tris_lod0",
    "tris_lod1",
    "tris_lod2",
    "tris_lod3",
    "materials",
    "uv_coverage_pct",
    "collision",
    "size_x_cm",
    "size_y_cm",
    "size_z_cm",
    "texture_res",
    "fbx",
    "notes",
]


class Manifest:
    def __init__(self):
        self.rows = []

    def add(self, name, category, biome, tris_lod0, tris_lods, materials,
            uv_coverage, collision, size_cm, texture_res, fbx, notes=""):
        lods = list(tris_lods) + [""] * (3 - len(tris_lods))
        # Asset names are the primary key: regenerating one category must
        # update its rows in place, never append a second copy.
        self.rows = [r for r in self.rows if r["name"] != name]
        self.rows.append(
            {
                "name": name,
                "category": category,
                "biome": biome,
                "tris_lod0": tris_lod0,
                "tris_lod1": lods[0],
                "tris_lod2": lods[1],
                "tris_lod3": lods[2],
                "materials": " | ".join(materials),
                "uv_coverage_pct": uv_coverage,
                "collision": collision,
                "size_x_cm": size_cm[0],
                "size_y_cm": size_cm[1],
                "size_z_cm": size_cm[2],
                "texture_res": texture_res,
                "fbx": fbx,
                "notes": notes,
            }
        )
        print("  [asset] %-34s %6s tris  uv %5s%%  %s"
              % (name, tris_lod0, uv_coverage, collision))

    def merge_csv(self, path):
        if os.path.exists(path):
            with open(path, newline="", encoding="utf-8") as fh:
                for row in csv.DictReader(fh):
                    if row["name"] not in {r["name"] for r in self.rows}:
                        self.rows.append(row)

    def write_csv(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.rows.sort(key=lambda r: (r["category"], r["name"]))
        with open(path, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=COLUMNS)
            writer.writeheader()
            writer.writerows(self.rows)
        print("[manifest] %d assets -> %s" % (len(self.rows), path))
        return path


# --------------------------------------------------------------------------
# shared palette - keeps the art direction consistent across all generators
# --------------------------------------------------------------------------


def srgb(hex_code):
    """Hex -> linear RGB tuple, so Blender/UE see the intended colour."""
    hex_code = hex_code.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(hex_code[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


PALETTE = {
    # crystal / energy
    "crystal_amber": srgb("#FFB13D"),
    "crystal_violet": srgb("#8B5CF6"),
    "crystal_cyan": srgb("#22D3EE"),
    "crystal_rose": srgb("#FB7185"),
    "crystal_lime": srgb("#A3E635"),
    # metals
    "brass": srgb("#B08D57"),
    "copper": srgb("#C2703D"),
    "steel_dark": srgb("#4A5568"),
    "steel_light": srgb("#9AA5B1"),
    "starsteel": srgb("#D8D4F0"),
    "rust": srgb("#8C4A2F"),
    # natural
    "stone_grey": srgb("#7D7B76"),
    "stone_dark": srgb("#3E3B38"),
    "obsidian": srgb("#1C1A1F"),
    "sand_gold": srgb("#E3C078"),
    "wood_warm": srgb("#8A5A3B"),
    "foliage": srgb("#4E8B4A"),
    "foliage_deep": srgb("#2F5E36"),
    "ice_blue": srgb("#BFE4F0"),
    "fungal_violet": srgb("#5B3E7A"),
    "water_teal": srgb("#2E8B8B"),
    # character kit
    "cloth_navy": srgb("#2B3A67"),
    "cloth_cream": srgb("#E8DFC8"),
    "leather_tan": srgb("#9C6B45"),
    "accent_gold": srgb("#E0B040"),
    "accent_white": srgb("#F2F4F7"),
    "black_plate": srgb("#26282D"),
}
