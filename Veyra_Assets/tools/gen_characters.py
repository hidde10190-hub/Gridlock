"""Generates the 3 player archetypes (brief section 2) and the 20 skin sets
(section 3).

Orientation contract:
  Blender authoring space has the character facing -Y with left on +X and up
  on +Z. Exported through veyra_lib.export_fbx (axis_forward=-Z, axis_up=Y)
  this lands in Unreal facing +X, which is what the Epic skeleton expects.

Hitbox contract (brief: ALL archetypes must share one hitbox):
  A single capsule of radius 45cm / height 180cm is generated from one shared
  constant and emitted identically for every archetype, so the three meshes
  can never drift apart in collision terms.

Skinning:
  Weights are bound deterministically by nearest-bone-segment with a two-bone
  distance falloff, rather than by Blender's heat-diffusion auto weights.
  Auto weights fail unpredictably on the overlapping primitive unions used
  here; the deterministic bind always solves and is reproducible build to
  build.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import veyra_lib as V

P = V.PALETTE

CHAR_HEIGHT = 1.80
HITBOX_RADIUS = 0.45      # brief section 2 - see SetupNotes for the flag on this
HITBOX_HEIGHT = 1.80


# --------------------------------------------------------------------------
# skeleton - Epic/UE5 bone names and hierarchy
# --------------------------------------------------------------------------

def _finger_chain(side, sign, name, base_y, base_z, spread, lengths):
    """Three-joint finger chain hanging off hand_<side>."""
    bones = []
    x = 0.78 * sign
    parent = "hand_%s" % side
    for i, length in enumerate(lengths, start=1):
        head = (x, base_y + spread, base_z)
        x_next = x + length * sign
        bones.append(
            ("%s_%02d_%s" % (name, i, side), head,
             (x_next, base_y + spread, base_z), parent)
        )
        parent = "%s_%02d_%s" % (name, i, side)
        x = x_next
    return bones


def skeleton_definition():
    """(name, head, tail, parent) in metres. Mirrored automatically for _r."""
    bones = [
        ("root", (0, 0, 0), (0, -0.20, 0), None),
        ("pelvis", (0, 0, 0.98), (0, 0, 1.06), "root"),
        ("spine_01", (0, 0, 1.06), (0, 0, 1.16), "pelvis"),
        ("spine_02", (0, 0, 1.16), (0, 0, 1.26), "spine_01"),
        ("spine_03", (0, 0, 1.26), (0, 0, 1.36), "spine_02"),
        ("spine_04", (0, 0, 1.36), (0, 0, 1.44), "spine_03"),
        ("spine_05", (0, 0, 1.44), (0, 0, 1.52), "spine_04"),
        ("neck_01", (0, 0, 1.52), (0, 0, 1.60), "spine_05"),
        ("head", (0, 0, 1.60), (0, 0, 1.78), "neck_01"),
    ]

    for side, sign in (("l", 1), ("r", -1)):
        bones += [
            ("clavicle_%s" % side, (0.03 * sign, 0, 1.48),
             (0.17 * sign, 0, 1.50), "spine_05"),
            ("upperarm_%s" % side, (0.17 * sign, 0, 1.50),
             (0.45 * sign, 0, 1.50), "clavicle_%s" % side),
            ("lowerarm_%s" % side, (0.45 * sign, 0, 1.50),
             (0.70 * sign, 0, 1.50), "upperarm_%s" % side),
            ("hand_%s" % side, (0.70 * sign, 0, 1.50),
             (0.78 * sign, 0, 1.50), "lowerarm_%s" % side),
            ("thigh_%s" % side, (0.09 * sign, 0, 0.95),
             (0.09 * sign, 0, 0.53), "pelvis"),
            ("calf_%s" % side, (0.09 * sign, 0, 0.53),
             (0.09 * sign, 0, 0.12), "thigh_%s" % side),
            ("foot_%s" % side, (0.09 * sign, 0, 0.12),
             (0.09 * sign, -0.10, 0.03), "calf_%s" % side),
            ("ball_%s" % side, (0.09 * sign, -0.10, 0.03),
             (0.09 * sign, -0.20, 0.03), "foot_%s" % side),
        ]
        # fingers: thumb splayed, four fingers fanned across the palm
        bones += _finger_chain(side, sign, "thumb", -0.03, 1.475, 0.0,
                               (0.035, 0.030, 0.025))
        for idx, fname in enumerate(("index", "middle", "ring", "pinky")):
            spread = 0.030 - idx * 0.020
            bones += _finger_chain(side, sign, fname, spread, 1.50, 0.0,
                                   (0.038, 0.028, 0.022))

    # IK bones - required for the standard UE5 skeleton / retargeting
    bones += [
        ("ik_foot_root", (0, 0, 0), (0, -0.15, 0), "root"),
        ("ik_foot_l", (0.09, 0, 0.12), (0.09, -0.10, 0.12), "ik_foot_root"),
        ("ik_foot_r", (-0.09, 0, 0.12), (-0.09, -0.10, 0.12), "ik_foot_root"),
        ("ik_hand_root", (0, 0, 0), (0, -0.15, 0), "root"),
        ("ik_hand_gun", (-0.70, 0, 1.50), (-0.78, 0, 1.50), "ik_hand_root"),
        ("ik_hand_l", (0.70, 0, 1.50), (0.78, 0, 1.50), "ik_hand_gun"),
        ("ik_hand_r", (-0.70, 0, 1.50), (-0.78, 0, 1.50), "ik_hand_gun"),
    ]
    return bones


NON_DEFORM = {"root", "ik_foot_root", "ik_foot_l", "ik_foot_r",
              "ik_hand_root", "ik_hand_gun", "ik_hand_l", "ik_hand_r"}


def build_armature(name="root"):
    arm_data = bpy.data.armatures.new("SK_Veyra_Skeleton")
    arm_obj = bpy.data.objects.new("SK_Veyra_Skeleton", arm_data)
    bpy.context.scene.collection.objects.link(arm_obj)
    V.activate(arm_obj)
    bpy.ops.object.mode_set(mode="EDIT")

    created = {}
    for bname, head, tail, parent in skeleton_definition():
        eb = arm_data.edit_bones.new(bname)
        eb.head = Vector(head)
        eb.tail = Vector(tail)
        eb.roll = 0.0
        created[bname] = eb
    for bname, _h, _t, parent in skeleton_definition():
        if parent:
            created[bname].parent = created[parent]
            created[bname].use_connect = False

    bpy.ops.object.mode_set(mode="OBJECT")
    return arm_obj


# --------------------------------------------------------------------------
# deterministic skin binding
# --------------------------------------------------------------------------


def _point_segment_distance(p, a, b):
    ab = b - a
    length_sq = ab.length_squared
    if length_sq < 1e-9:
        return (p - a).length
    t = max(0.0, min(1.0, (p - a).dot(ab) / length_sq))
    return (p - (a + ab * t)).length


def bind_to_armature(mesh_obj, arm_obj, falloff=3.0, influences=2):
    """Nearest-bone-segment binding with a smooth two-bone falloff."""
    segments = []
    for bone in arm_obj.data.bones:
        if bone.name in NON_DEFORM:
            continue
        segments.append((bone.name, bone.head_local.copy(),
                         bone.tail_local.copy()))

    for bname, _a, _b in segments:
        if bname not in mesh_obj.vertex_groups:
            mesh_obj.vertex_groups.new(name=bname)

    for vert in mesh_obj.data.vertices:
        co = mesh_obj.matrix_world @ vert.co
        scored = sorted(
            ((_point_segment_distance(co, a, b), n) for n, a, b in segments)
        )[:influences]
        weights = []
        for dist, bname in scored:
            weights.append((bname, 1.0 / max(dist, 1e-4) ** falloff))
        total = sum(w for _n, w in weights) or 1.0
        for bname, w in weights:
            mesh_obj.vertex_groups[bname].add([vert.index], w / total, "REPLACE")

    mesh_obj.parent = arm_obj
    mesh_obj.matrix_parent_inverse = arm_obj.matrix_world.inverted()
    mod = mesh_obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm_obj
    mod.use_vertex_groups = True
    return mesh_obj


# --------------------------------------------------------------------------
# body construction
# --------------------------------------------------------------------------


def build_body(bulk=1.0, shoulder=1.0, limb=1.0):
    """Shared humanoid base. bulk/shoulder/limb differentiate the archetypes."""
    parts = []

    # torso: stacked tapered sections following the spine
    torso_rings = [
        (0.98, 0.17 * bulk, 0.11 * bulk),
        (1.10, 0.18 * bulk, 0.115 * bulk),
        (1.24, 0.20 * bulk, 0.12 * bulk),
        (1.38, 0.21 * bulk * shoulder, 0.125 * bulk),
        (1.50, 0.20 * bulk * shoulder, 0.12 * bulk),
    ]
    for i in range(len(torso_rings) - 1):
        z0, rx0, ry0 = torso_rings[i]
        z1, rx1, ry1 = torso_rings[i + 1]
        seg = V.add_cylinder("torso_%d" % i, radius=1.0,
                             height=(z1 - z0), segments=12,
                             loc=(0, 0, (z0 + z1) / 2))
        seg.scale = ((rx0 + rx1) / 2, (ry0 + ry1) / 2, 1.0)
        V.apply_transforms(seg)
        parts.append(seg)

    # hips
    hips = V.add_cylinder("hips", radius=1.0, height=0.20, segments=12,
                          loc=(0, 0, 0.92))
    hips.scale = (0.18 * bulk, 0.13 * bulk, 1.0)
    V.apply_transforms(hips)
    parts.append(hips)

    # neck + head
    parts.append(V.add_cylinder("neck", radius=0.055, height=0.10,
                                segments=10, loc=(0, 0, 1.55)))
    head = V.add_sphere("head", radius=0.105, segments=14, rings=10,
                        loc=(0, 0, 1.68))
    head.scale = (0.92, 1.0, 1.10)
    V.apply_transforms(head)
    parts.append(head)
    jaw = V.add_box("jaw", size=(0.14, 0.11, 0.075), loc=(0, -0.045, 1.625))
    parts.append(jaw)

    for sign in (1, -1):
        # arms
        parts.append(_limb_segment("upperarm", (0.17 * sign, 0, 1.50),
                                   (0.45 * sign, 0, 1.50),
                                   0.058 * limb, 0.050 * limb))
        parts.append(_limb_segment("lowerarm", (0.45 * sign, 0, 1.50),
                                   (0.70 * sign, 0, 1.50),
                                   0.050 * limb, 0.040 * limb))
        parts.append(V.add_sphere("shoulder_%d" % sign,
                                  radius=0.075 * bulk * shoulder,
                                  segments=10, rings=8,
                                  loc=(0.18 * sign, 0, 1.50)))
        hand = V.add_box("hand_%d" % sign, size=(0.11, 0.075, 0.035),
                         loc=(0.755 * sign, 0, 1.50))
        parts.append(hand)
        parts.append(V.add_box("thumb_%d" % sign, size=(0.05, 0.03, 0.028),
                               loc=(0.775 * sign, -0.045, 1.487)))

        # legs
        parts.append(_limb_segment("thigh", (0.09 * sign, 0, 0.98),
                                   (0.09 * sign, 0, 0.53),
                                   0.085 * limb, 0.065 * limb))
        parts.append(_limb_segment("calf", (0.09 * sign, 0, 0.53),
                                   (0.09 * sign, 0, 0.12),
                                   0.065 * limb, 0.042 * limb))
        # Foot must overlap the ankle at z=0.12 or the remesh leaves it as a
        # detached shell floating under the calf.
        foot = V.add_box("foot_%d" % sign, size=(0.10, 0.26, 0.15),
                         loc=(0.09 * sign, -0.075, 0.075))
        parts.append(foot)

    return parts


def _limb_segment(name, head, tail, r_head, r_tail):
    """Tapered cylinder spanning two skeleton points."""
    head_v, tail_v = Vector(head), Vector(tail)
    direction = tail_v - head_v
    length = direction.length
    obj = V.add_cone(name, radius_bottom=r_head, radius_top=r_tail,
                     height=length, segments=10)
    obj.location = (head_v + tail_v) / 2
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = direction.to_track_quat("Z", "Y")
    V.apply_transforms(obj)
    return obj


# --------------------------------------------------------------------------
# archetype gear
# --------------------------------------------------------------------------


def gear_wayfinder():
    """Explorer: light armour, utility pouches, goggle visor, map satchel."""
    gear = []
    gear.append(V.add_box("visor", size=(0.20, 0.055, 0.05),
                          loc=(0, -0.085, 1.715)))
    gear.append(V.add_cylinder("goggle_l", radius=0.038, height=0.05,
                               segments=10, loc=(0.055, -0.10, 1.715),
                               rot=(90, 0, 0)))
    gear.append(V.add_cylinder("goggle_r", radius=0.038, height=0.05,
                               segments=10, loc=(-0.055, -0.10, 1.715),
                               rot=(90, 0, 0)))
    gear.append(V.add_box("chest_rig", size=(0.30, 0.20, 0.22),
                          loc=(0, 0, 1.34)))
    gear.append(V.add_box("belt", size=(0.34, 0.24, 0.06), loc=(0, 0, 1.02)))
    for i, x in enumerate((-0.12, 0.0, 0.12)):
        gear.append(V.add_box("pouch_%d" % i, size=(0.085, 0.06, 0.09),
                              loc=(x, -0.13, 0.99)))
    gear.append(V.add_box("satchel", size=(0.20, 0.10, 0.24),
                          loc=(0.20, 0.06, 1.12), rot=(0, 8, 0)))
    gear.append(V.add_cylinder("compass", radius=0.045, height=0.022,
                               segments=12, loc=(-0.11, -0.115, 1.36),
                               rot=(90, 0, 0)))
    gear.append(V.add_box("strap", size=(0.06, 0.30, 0.02),
                          loc=(0.10, 0, 1.42), rot=(0, 0, 0)))
    return gear


def gear_forgeborn():
    """Artificer: heavy Forge Gauntlets, crystal-cored chest plate, apron."""
    gear = []
    for sign in (1, -1):
        gear.append(V.add_box("gauntlet_%d" % sign, size=(0.15, 0.14, 0.16),
                              loc=(0.66 * sign, 0, 1.50)))
        gear.append(V.add_box("gauntlet_cuff_%d" % sign,
                              size=(0.17, 0.16, 0.07),
                              loc=(0.56 * sign, 0, 1.50)))
        gear.append(V.add_crystal("gauntlet_core_%d" % sign, radius=0.032,
                                  height=0.10, sides=6,
                                  loc=(0.66 * sign, -0.085, 1.50),
                                  rot=(90, 0, 0)))
        gear.append(V.add_box("pauldron_%d" % sign, size=(0.20, 0.20, 0.11),
                              loc=(0.21 * sign, 0, 1.545), rot=(0, 12 * sign, 0)))
    gear.append(V.add_box("chestplate", size=(0.36, 0.26, 0.28),
                          loc=(0, 0, 1.36)))
    gear.append(V.add_crystal("chest_core", radius=0.05, height=0.15, sides=6,
                              loc=(0, -0.14, 1.38), rot=(90, 0, 0)))
    gear.append(V.add_box("apron", size=(0.32, 0.18, 0.34),
                          loc=(0, -0.03, 1.00)))
    gear.append(V.add_box("hammer_holster", size=(0.09, 0.09, 0.26),
                          loc=(0.22, 0.10, 1.06), rot=(12, 0, 0)))
    gear.append(V.add_box("brow_plate", size=(0.21, 0.09, 0.06),
                          loc=(0, -0.075, 1.735)))
    return gear


def gear_skyrunner():
    """Pilot: sleek suit, wing motifs, retractable visor helm, flight scarf."""
    gear = []
    helm = V.add_sphere("helm", radius=0.118, segments=14, rings=10,
                        loc=(0, 0, 1.685))
    helm.scale = (0.95, 1.02, 1.08)
    V.apply_transforms(helm)
    gear.append(helm)
    gear.append(V.add_box("visor_slot", size=(0.19, 0.06, 0.055),
                          loc=(0, -0.095, 1.70)))
    gear.append(V.add_box("helm_fin", size=(0.028, 0.20, 0.075),
                          loc=(0, 0.02, 1.795)))
    gear.append(V.add_box("suit_chest", size=(0.31, 0.21, 0.26),
                          loc=(0, 0, 1.35)))
    for sign in (1, -1):
        gear.append(V.add_box("wing_%d" % sign, size=(0.30, 0.10, 0.16),
                              loc=(0.24 * sign, 0.13, 1.42),
                              rot=(0, -22 * sign, 18 * sign)))
        gear.append(V.add_box("wing_tip_%d" % sign, size=(0.20, 0.06, 0.09),
                              loc=(0.40 * sign, 0.17, 1.34),
                              rot=(0, -30 * sign, 22 * sign)))
        gear.append(V.add_box("vambrace_%d" % sign, size=(0.10, 0.10, 0.15),
                              loc=(0.60 * sign, 0, 1.50)))
        gear.append(V.add_box("thruster_%d" % sign, size=(0.09, 0.09, 0.20),
                              loc=(0.13 * sign, 0.15, 1.28)))
    gear.append(V.add_box("jetpack", size=(0.24, 0.12, 0.28),
                          loc=(0, 0.155, 1.34)))
    gear.append(V.add_box("scarf", size=(0.26, 0.14, 0.09), loc=(0, 0.02, 1.52)))
    gear.append(V.add_box("scarf_tail", size=(0.11, 0.30, 0.05),
                          loc=(0.05, 0.20, 1.44), rot=(-16, 0, 0)))
    return gear


ARCHETYPES = [
    {
        "name": "Wayfinder",
        "body": dict(bulk=0.96, shoulder=1.0, limb=0.97),
        "gear": gear_wayfinder,
        "desc": "Explorer. Light armour, utility pouches, goggle visor.",
        "variants": [("Blue_Gold", "cloth_navy", "accent_gold"),
                     ("Green_Bronze", "foliage_deep", "brass"),
                     ("Red_Silver", "crystal_rose", "steel_light")],
        "suit": "cloth_navy",
        "trim": "accent_gold",
        "accent": "leather_tan",
    },
    {
        "name": "Forgeborn",
        "body": dict(bulk=1.14, shoulder=1.12, limb=1.10),
        "gear": gear_forgeborn,
        "desc": "Artificer. Forge Gauntlets, crystal-cored plate, apron armour.",
        "variants": [("Orange_Black", "copper", "black_plate"),
                     ("Purple_Gold", "crystal_violet", "accent_gold"),
                     ("White_Blue", "accent_white", "crystal_cyan")],
        "suit": "copper",
        "trim": "black_plate",
        "accent": "crystal_amber",
    },
    {
        "name": "Skyrunner",
        "body": dict(bulk=0.92, shoulder=0.96, limb=1.03),
        "gear": gear_skyrunner,
        "desc": "Aerial specialist. Sleek suit, wing motifs, flight scarf.",
        "variants": [("Cyan_White", "crystal_cyan", "accent_white"),
                     ("Yellow_Black", "crystal_amber", "black_plate"),
                     ("Purple_Silver", "crystal_violet", "steel_light")],
        "suit": "crystal_cyan",
        "trim": "accent_white",
        "accent": "steel_light",
    },
]


# --------------------------------------------------------------------------
# skins
# --------------------------------------------------------------------------

SKIN_SETS = {
    "CrystalVanguard": [
        ("PrismSentinel", "crystal_cyan", "accent_white", "crystal_cyan", "crest"),
        ("GeodeBreaker", "fungal_violet", "crystal_violet", "crystal_violet", "shard_pauldron"),
        ("AuroraWarden", "ice_blue", "accent_white", "crystal_cyan", "halo"),
        ("EmberShard", "rust", "crystal_amber", "crystal_amber", "crest"),
    ],
    "BrassworksExpedition": [
        ("GearheartCaptain", "brass", "black_plate", "crystal_amber", "gear_disc"),
        ("SkyshipNavigator", "cloth_navy", "brass", "crystal_amber", "backpack"),
        ("RuinsDelver", "leather_tan", "copper", "crystal_amber", "backpack"),
        ("ClockworkEngineer", "steel_dark", "brass", "crystal_lime", "gear_disc"),
    ],
    "MyceliumCircle": [
        ("SporeSinger", "fungal_violet", "crystal_lime", "crystal_lime", "cap"),
        ("FungalKnight", "wood_warm", "foliage_deep", "crystal_lime", "cap"),
        ("BloomWalker", "foliage", "crystal_rose", "crystal_rose", "halo"),
        ("RotSage", "stone_dark", "foliage_deep", "crystal_lime", "cap"),
    ],
    "VoidCorsairs": [
        ("NebulaRaider", "obsidian", "crystal_violet", "crystal_violet", "crest"),
        ("AsteroidHunter", "stone_dark", "steel_light", "crystal_amber", "shard_pauldron"),
        ("CometStriker", "cloth_navy", "crystal_cyan", "crystal_cyan", "cape"),
        ("BlackHoleBreacher", "obsidian", "black_plate", "crystal_violet", "cape"),
    ],
    "DawnProtectors": [
        ("SunriseChampion", "accent_gold", "accent_white", "crystal_amber", "halo"),
        ("TwilightSentinel", "crystal_violet", "steel_light", "crystal_violet", "crest"),
        ("ZenithGuardian", "accent_white", "accent_gold", "crystal_cyan", "halo"),
        ("EclipseShadow", "black_plate", "accent_gold", "crystal_amber", "crest"),
    ],
}


def accessory(kind, glow_mat, plate_mat):
    """Per-skin accessory meshes. Returns (parts, material) pairs."""
    if kind == "crest":
        return [(V.add_box("crest_spine", size=(0.03, 0.22, 0.11),
                           loc=(0, 0.01, 1.80)), plate_mat),
                (V.add_crystal("crest_shard", radius=0.028, height=0.14,
                               sides=6, loc=(0, -0.04, 1.86)), glow_mat)]
    if kind == "shard_pauldron":
        parts = []
        for sign in (1, -1):
            parts.append((V.add_box("pauld_%d" % sign, size=(0.20, 0.20, 0.10),
                                    loc=(0.22 * sign, 0, 1.55),
                                    rot=(0, 14 * sign, 0)), plate_mat))
            for i in range(3):
                parts.append((V.add_crystal("shard_%d_%d" % (sign, i),
                                            radius=0.026, height=0.13, sides=5,
                                            loc=(0.22 * sign, -0.05 + i * 0.05,
                                                 1.62),
                                            rot=(0, 22 * sign, 0)), glow_mat))
        return parts
    if kind == "halo":
        return [(V.add_torus("halo_ring", major_radius=0.16, minor_radius=0.012,
                             major_segments=20, minor_segments=6,
                             loc=(0, 0.02, 1.86), rot=(14, 0, 0)), glow_mat)]
    if kind == "cap":
        cap = V.add_sphere("mush_cap", radius=0.20, segments=16, rings=8,
                           loc=(0, 0, 1.76))
        cap.scale = (1.0, 1.0, 0.52)
        V.apply_transforms(cap)
        return [(cap, plate_mat),
                (V.add_sphere("cap_spot", radius=0.035, segments=8, rings=6,
                              loc=(0.10, -0.09, 1.80)), glow_mat)]
    if kind == "backpack":
        return [(V.add_box("pack", size=(0.26, 0.16, 0.30),
                           loc=(0, 0.17, 1.32)), plate_mat),
                (V.add_cylinder("pack_tank", radius=0.05, height=0.24,
                                segments=10, loc=(0.10, 0.24, 1.34)), glow_mat)]
    if kind == "gear_disc":
        parts = [(V.add_cylinder("gear_main", radius=0.13, height=0.035,
                                 segments=14, loc=(0.20, 0.13, 1.40),
                                 rot=(0, 90, 0)), plate_mat)]
        for i in range(8):
            a = math.radians(i * 45)
            parts.append((V.add_box("tooth_%d" % i, size=(0.04, 0.04, 0.035),
                                    loc=(0.20, 0.13 + math.cos(a) * 0.145,
                                         1.40 + math.sin(a) * 0.145),
                                    rot=(i * 45, 90, 0)), plate_mat))
        parts.append((V.add_crystal("gear_core", radius=0.03, height=0.09,
                                    sides=6, loc=(0.235, 0.13, 1.40),
                                    rot=(0, 90, 0)), glow_mat))
        return parts
    if kind == "cape":
        cape = V.add_box("cape", size=(0.40, 0.06, 0.62), loc=(0, 0.16, 1.20),
                         rot=(-8, 0, 0))
        V.subdivide(cape, 1)
        return [(cape, plate_mat),
                (V.add_box("cape_collar", size=(0.30, 0.14, 0.08),
                           loc=(0, 0.10, 1.52)), glow_mat)]
    return []


# --------------------------------------------------------------------------
# export
# --------------------------------------------------------------------------


def hitbox_capsule(name):
    """The single shared hitbox. Identical geometry for every archetype."""
    return V.make_ucx_capsule(name, radius=HITBOX_RADIUS, height=HITBOX_HEIGHT,
                              loc=(0, 0, HITBOX_HEIGHT / 2), segments=12)


def finalize_character(mesh, arm, name, out_dir, manifest, desc, texture_res=2048):
    """Skeletal-mesh export path: 4 LODs, shared capsule, armature included."""
    V.merge_doubles(mesh, 0.0008)
    V.triangulate_ngons(mesh)
    V.shade_smooth_by_angle(mesh, 45.0)
    V.uv_unwrap(mesh)
    V.uv_pack(mesh)

    bind_to_armature(mesh, arm)

    capsule = hitbox_capsule("UCX_%s_00" % name)

    main_path = os.path.join(out_dir, "%s.fbx" % name)
    V.export_fbx([arm, mesh, capsule], main_path)

    # LOD1-3. Decimation runs on a detached copy so the bind stays intact.
    lod_tris = []
    lod_dir = os.path.join(out_dir, "LODs")
    for level, ratio in ((1, 0.55), (2, 0.30), (3, 0.14)):
        V.activate(mesh)
        bpy.ops.object.duplicate()
        dup = bpy.context.view_layer.objects.active
        dup.name = "%s_LOD%d" % (name, level)
        dup.data.name = dup.name
        for m in list(dup.modifiers):
            if m.type == "ARMATURE":
                dup.modifiers.remove(m)
        dec = dup.modifiers.new("Decimate", "DECIMATE")
        dec.decimate_type = "COLLAPSE"
        dec.ratio = ratio
        dec.use_collapse_triangulate = True
        V.activate(dup)
        bpy.ops.object.modifier_apply(modifier=dec.name)
        armmod = dup.modifiers.new("Armature", "ARMATURE")
        armmod.object = arm
        dup.parent = arm
        V.export_fbx([arm, dup], os.path.join(lod_dir, "%s.fbx" % dup.name))
        lod_tris.append(V.tri_count(dup))
        bpy.data.objects.remove(dup, do_unlink=True)

    lo, hi = V.bounds(mesh)
    dims = hi - lo
    manifest.add(
        name=name,
        category="Character",
        biome="-",
        tris_lod0=V.tri_count(mesh),
        tris_lods=lod_tris,
        materials=[m.name for m in mesh.data.materials if m],
        uv_coverage=round(V.uv_coverage(mesh) * 100, 1),
        collision="capsule r%dcm h%dcm" % (HITBOX_RADIUS * 100,
                                           HITBOX_HEIGHT * 100),
        size_cm=(round(dims.x * 100), round(dims.y * 100), round(dims.z * 100)),
        texture_res=texture_res,
        fbx=os.path.relpath(main_path,
                            os.path.dirname(out_dir)).replace("\\", "/"),
        notes=desc,
    )
    bpy.data.objects.remove(capsule, do_unlink=True)


def build(out_root, manifest):
    print("\n=== CHARACTERS (3 archetypes) ===")
    base_dir = os.path.join(out_root, "Characters", "BaseArchetypes")

    for arch in ARCHETYPES:
        V.reset_scene()
        V.set_detail(1.0)

        skin_mat = V.make_material("MI_Char_%s_Suit" % arch["name"],
                                   P[arch["suit"]], roughness=0.62,
                                   metallic=0.05)
        trim_mat = V.make_material("MI_Char_%s_Trim" % arch["name"],
                                   P[arch["trim"]], roughness=0.35,
                                   metallic=0.6)
        glow_mat = V.make_material("MI_Char_%s_Glow" % arch["name"],
                                   P[arch["accent"]], roughness=0.15,
                                   emissive=P[arch["accent"]],
                                   emissive_strength=5.0)

        # Body and gear are each remeshed into one continuous skin, then
        # decimated into budget. They stay separate objects so the suit and
        # trim material slots survive; they only need to be watertight
        # individually, not with each other.
        body_parts = build_body(**arch["body"])
        body = V.join(body_parts, "body")
        V.voxel_remesh(body, voxel_size=0.020)
        V.decimate_to(body, 13000)
        V.assign_material(body, skin_mat)

        gear_parts = arch["gear"]()
        gear = V.join(gear_parts, "gear")
        V.voxel_remesh(gear, voxel_size=0.016)
        V.decimate_to(gear, 8000)
        V.assign_material(gear, trim_mat)

        core = V.add_crystal("core_emblem", radius=0.030, height=0.10, sides=6,
                             loc=(0, -0.16, 1.44), rot=(90, 0, 0))
        V.assign_material(core, glow_mat)

        mesh = V.join([body, gear, core], "SK_%s_Base" % arch["name"])
        arm = build_armature()

        finalize_character(mesh, arm, "SK_%s_Base" % arch["name"], base_dir,
                           manifest, arch["desc"])

        # colour variants ship as material-instance parameter sets, not as
        # duplicate meshes - the mesh is identical across variants.
        var_dir = os.path.join(base_dir, "MaterialVariants")
        os.makedirs(var_dir, exist_ok=True)
        with open(os.path.join(var_dir, "%s_Variants.json" % arch["name"]),
                  "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "archetype": arch["name"],
                    "base_mesh": "SK_%s_Base" % arch["name"],
                    "parent_material": "M_Veyra_Character_Master",
                    "variants": [
                        {
                            "name": vname,
                            "instance": "MI_Char_%s_%s" % (arch["name"], vname),
                            "params": {
                                "SuitColor": [round(c, 4) for c in P[suit]],
                                "TrimColor": [round(c, 4) for c in P[trim]],
                                "GlowColor": [round(c, 4)
                                              for c in P[arch["accent"]]],
                            },
                        }
                        for vname, suit, trim in arch["variants"]
                    ],
                },
                fh,
                indent=2,
            )

    build_skins(out_root, manifest)


def build_skins(out_root, manifest):
    print("\n=== SKIN SETS (5 sets x 4 skins) ===")
    skin_root = os.path.join(out_root, "Characters", "Skins")

    for set_name, skins in SKIN_SETS.items():
        set_dir = os.path.join(skin_root, set_name)
        definitions = []

        for skin_name, plate_key, trim_key, glow_key, acc_kind in skins:
            V.reset_scene()
            V.set_detail(1.0)
            plate_mat = V.make_material("MI_Skin_%s_Plate" % skin_name,
                                        P[plate_key], roughness=0.45,
                                        metallic=0.35)
            glow_mat = V.make_material("MI_Skin_%s_Glow" % skin_name,
                                       P[glow_key], roughness=0.12,
                                       emissive=P[glow_key],
                                       emissive_strength=5.5)

            pairs = accessory(acc_kind, glow_mat, plate_mat)
            groups = {}
            for obj, mat in pairs:
                groups.setdefault(mat.name, ([], mat))[0].append(obj)
            merged = []
            for _key, (objs, mat) in groups.items():
                joined = V.join(objs, "grp_%s" % mat.name)
                V.assign_material(joined, mat)
                merged.append(joined)

            acc_name = "SM_Skin_%s_%s_Acc" % (set_name, skin_name)
            acc = V.join(merged, acc_name)

            V.finalize_asset(
                acc, acc_name, set_dir, manifest,
                category="Skin/%s" % set_name,
                lod_ratios=(0.5, 0.25),
                collision="none",
                texture_res=1024,
                origin_to_base=False,
                notes="Accessory mesh for skin '%s'. Attaches to shared base "
                      "mesh; no hitbox change (cosmetic only)." % skin_name,
            )

            definitions.append(
                {
                    "skin": skin_name,
                    "set": set_name,
                    "accessory_mesh": acc_name,
                    "accessory_type": acc_kind,
                    "parent_material": "M_Veyra_Character_Master",
                    "params": {
                        "PlateColor": [round(c, 4) for c in P[plate_key]],
                        "TrimColor": [round(c, 4) for c in P[trim_key]],
                        "GlowColor": [round(c, 4) for c in P[glow_key]],
                    },
                    "gameplay_effect": "none - cosmetic only",
                }
            )

        os.makedirs(set_dir, exist_ok=True)
        with open(os.path.join(set_dir, "%s_SkinSet.json" % set_name), "w",
                  encoding="utf-8") as fh:
            json.dump({"set": set_name, "skins": definitions}, fh, indent=2)


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    m = V.Manifest()
    m.merge_csv(os.path.join(root, "Documentation", "AssetManifest.csv"))
    build(root, m)
    m.write_csv(os.path.join(root, "Documentation", "AssetManifest.csv"))
