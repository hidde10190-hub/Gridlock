"""Generates the 13 original Veyra weapons.

Design rules held throughout (brief section 4 + section 9):
  * No real-world firearm silhouettes. Every weapon reads as an energy
    instrument: a shaped housing, an exposed crystal core, and conduit lines.
  * Forms are built from crystal/prism/torus primitives rather than
    receiver-magazine-stock arrangements, so silhouettes stay distinct from
    any existing shooter's armoury.
  * Muzzle / grip / sight attachment sockets are emitted as empties named
    SOCKET_* so UE gets mod points without further authoring.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import veyra_lib as V

P = V.PALETTE


def _mats():
    return {
        "shell": V.make_material("MI_Wpn_Shell", P["steel_dark"],
                                 roughness=0.42, metallic=0.85),
        "trim": V.make_material("MI_Wpn_Trim", P["brass"],
                                roughness=0.35, metallic=0.9),
        "grip": V.make_material("MI_Wpn_Grip", P["black_plate"],
                                roughness=0.78, metallic=0.0),
        "core_cyan": V.make_material("MI_Wpn_Core_Cyan", P["crystal_cyan"],
                                     roughness=0.1, emissive=P["crystal_cyan"],
                                     emissive_strength=6.0),
        "core_amber": V.make_material("MI_Wpn_Core_Amber", P["crystal_amber"],
                                      roughness=0.1, emissive=P["crystal_amber"],
                                      emissive_strength=6.0),
        "core_violet": V.make_material("MI_Wpn_Core_Violet", P["crystal_violet"],
                                       roughness=0.1, emissive=P["crystal_violet"],
                                       emissive_strength=6.0),
        "core_lime": V.make_material("MI_Wpn_Core_Lime", P["crystal_lime"],
                                     roughness=0.1, emissive=P["crystal_lime"],
                                     emissive_strength=6.0),
        "core_rose": V.make_material("MI_Wpn_Core_Rose", P["crystal_rose"],
                                     roughness=0.1, emissive=P["crystal_rose"],
                                     emissive_strength=6.0),
    }


def _socket(name, loc, rot=(0, 0, 0)):
    empty = bpy.data.objects.new(name, None)
    empty.empty_display_type = "ARROWS"
    empty.empty_display_size = 0.05
    empty.location = loc
    bpy.context.scene.collection.objects.link(empty)
    return empty


def _grip(x, z, length=0.16, angle=-12):
    """Shared angled grip block - the one repeated form across the family."""
    return V.add_box("grip", size=(0.045, 0.075, length), loc=(x, 0, z),
                     rot=(0, angle, 0))


# --------------------------------------------------------------------------
# individual weapons - each returns (shell_parts, core_parts, trim_parts, sockets)
# --------------------------------------------------------------------------


def pulse_peacemaker():
    """Energy pistol. Compact curved housing, exposed core, short emitter."""
    shell = [
        V.add_box("frame", size=(0.20, 0.055, 0.075), loc=(0.02, 0, 0.02)),
        V.add_cone("emitter", radius_bottom=0.030, radius_top=0.019,
                   height=0.09, segments=10, loc=(0.16, 0, 0.028),
                   rot=(0, 90, 0)),
        _grip(-0.045, -0.075, 0.15, -14),
    ]
    core = [
        V.add_crystal("core", radius=0.026, height=0.10, sides=6,
                      loc=(0.015, 0, 0.035), rot=(0, 90, 0)),
    ]
    trim = [
        V.add_torus("collar", major_radius=0.031, minor_radius=0.007,
                    major_segments=10, minor_segments=6,
                    loc=(0.125, 0, 0.028), rot=(0, 90, 0)),
    ]
    sockets = [_socket("SOCKET_Muzzle", (0.215, 0, 0.028)),
               _socket("SOCKET_Sight", (0.02, 0, 0.062)),
               _socket("SOCKET_Grip", (-0.045, 0, -0.10))]
    return shell, core, trim, sockets, "core_cyan"


def shard_stitcher():
    """SMG. Twin crystal feed shards angled off a compact spine."""
    shell = [
        V.add_box("spine", size=(0.34, 0.05, 0.07), loc=(0.03, 0, 0.02)),
        V.add_box("shroud", size=(0.13, 0.062, 0.055), loc=(0.19, 0, 0.02)),
        _grip(-0.06, -0.075, 0.15, -12),
        V.add_box("foregrip", size=(0.035, 0.04, 0.10), loc=(0.13, 0, -0.055),
                  rot=(0, 8, 0)),
        V.add_box("stock", size=(0.10, 0.035, 0.05), loc=(-0.16, 0, 0.025)),
    ]
    core = [
        V.add_crystal("mag_l", radius=0.022, height=0.13, sides=5,
                      loc=(0.01, 0.045, -0.045), rot=(22, 0, 0)),
        V.add_crystal("mag_r", radius=0.022, height=0.13, sides=5,
                      loc=(0.01, -0.045, -0.045), rot=(-22, 0, 0)),
        V.add_cylinder("barrel_core", radius=0.014, height=0.16, segments=8,
                       loc=(0.22, 0, 0.02), rot=(0, 90, 0)),
    ]
    trim = [
        V.add_torus("brace", major_radius=0.033, minor_radius=0.006,
                    major_segments=10, minor_segments=6, loc=(0.255, 0, 0.02),
                    rot=(0, 90, 0)),
    ]
    sockets = [_socket("SOCKET_Muzzle", (0.30, 0, 0.02)),
               _socket("SOCKET_Sight", (0.03, 0, 0.058)),
               _socket("SOCKET_Foregrip", (0.13, 0, -0.11))]
    return shell, core, trim, sockets, "core_violet"


def prism_carbine():
    """Assault rifle. Balanced spine with a triangular prism sight housing."""
    shell = [
        V.add_box("receiver", size=(0.42, 0.055, 0.085), loc=(0.02, 0, 0.02)),
        V.add_box("handguard", size=(0.22, 0.05, 0.055), loc=(0.28, 0, 0.015)),
        _grip(-0.10, -0.08, 0.16, -12),
        V.add_box("stock_arm", size=(0.16, 0.03, 0.03), loc=(-0.24, 0, 0.03)),
        V.add_box("stock_pad", size=(0.035, 0.045, 0.10), loc=(-0.32, 0, 0.015)),
    ]
    core = [
        V.add_prism("cell", radius=0.030, height=0.115, sides=6,
                    loc=(0.02, 0, -0.055), rot=(6, 0, 0)),
        V.add_cylinder("conduit", radius=0.013, height=0.30, segments=8,
                       loc=(0.30, 0, 0.015), rot=(0, 90, 0)),
    ]
    trim = [
        V.add_prism("sight_housing", radius=0.030, height=0.085, sides=3,
                    loc=(0.10, 0, 0.075), rot=(0, 90, 0)),
        V.add_torus("muzzle_ring", major_radius=0.030, minor_radius=0.006,
                    major_segments=10, minor_segments=6, loc=(0.40, 0, 0.015),
                    rot=(0, 90, 0)),
    ]
    sockets = [_socket("SOCKET_Muzzle", (0.44, 0, 0.015)),
               _socket("SOCKET_Sight", (0.10, 0, 0.115)),
               _socket("SOCKET_Foregrip", (0.28, 0, -0.04))]
    return shell, core, trim, sockets, "core_cyan"


def echo_breaker():
    """Shotgun. Bulbous resonance chamber and a wide flared sonic bore."""
    shell = [
        V.add_box("body", size=(0.30, 0.07, 0.09), loc=(0.0, 0, 0.02)),
        V.add_sphere("chamber", radius=0.075, segments=12, rings=8,
                     loc=(0.08, 0, 0.02)),
        V.add_cone("bore", radius_bottom=0.045, radius_top=0.085, height=0.16,
                   segments=12, loc=(0.22, 0, 0.02), rot=(0, 90, 0)),
        _grip(-0.10, -0.085, 0.17, -14),
        V.add_box("pump", size=(0.09, 0.055, 0.05), loc=(0.20, 0, -0.05)),
    ]
    core = [
        V.add_crystal("resonator", radius=0.035, height=0.13, sides=8,
                      loc=(0.08, 0, 0.02), rot=(0, 90, 0)),
    ]
    trim = [
        V.add_torus("ring_a", major_radius=0.070, minor_radius=0.009,
                    major_segments=12, minor_segments=6, loc=(0.24, 0, 0.02),
                    rot=(0, 90, 0)),
        V.add_torus("ring_b", major_radius=0.086, minor_radius=0.008,
                    major_segments=12, minor_segments=6, loc=(0.295, 0, 0.02),
                    rot=(0, 90, 0)),
    ]
    sockets = [_socket("SOCKET_Muzzle", (0.31, 0, 0.02)),
               _socket("SOCKET_Sight", (0.0, 0, 0.07))]
    return shell, core, trim, sockets, "core_amber"


def longspine_dmr():
    """Marksman rifle. Long spine with dorsal stability fins."""
    shell = [
        V.add_box("receiver", size=(0.40, 0.05, 0.08), loc=(0.0, 0, 0.02)),
        V.add_cylinder("barrel", radius=0.020, height=0.46, segments=10,
                       loc=(0.42, 0, 0.02), rot=(0, 90, 0)),
        _grip(-0.11, -0.08, 0.16, -12),
        V.add_box("cheek", size=(0.16, 0.04, 0.045), loc=(-0.24, 0, 0.055)),
        V.add_box("stock_pad", size=(0.035, 0.05, 0.11), loc=(-0.33, 0, 0.01)),
        V.add_box("bipod_mount", size=(0.05, 0.045, 0.035),
                  loc=(0.50, 0, -0.025)),
    ]
    core = [
        V.add_prism("cell", radius=0.028, height=0.10, sides=6,
                    loc=(-0.02, 0, -0.05)),
    ]
    trim = [
        V.add_box("fin_top", size=(0.24, 0.012, 0.045), loc=(0.34, 0, 0.055)),
        V.add_box("fin_l", size=(0.18, 0.012, 0.03), loc=(0.40, 0.030, 0.02),
                  rot=(30, 0, 0)),
        V.add_box("fin_r", size=(0.18, 0.012, 0.03), loc=(0.40, -0.030, 0.02),
                  rot=(-30, 0, 0)),
        V.add_cylinder("scope", radius=0.026, height=0.20, segments=10,
                       loc=(0.02, 0, 0.095), rot=(0, 90, 0)),
    ]
    sockets = [_socket("SOCKET_Muzzle", (0.66, 0, 0.02)),
               _socket("SOCKET_Sight", (0.02, 0, 0.125)),
               _socket("SOCKET_Bipod", (0.50, 0, -0.05))]
    return shell, core, trim, sockets, "core_lime"


def veil_piercer():
    """Sniper. Very long barrel banded by phase coils, heavy scope."""
    shell = [
        V.add_box("receiver", size=(0.44, 0.055, 0.085), loc=(0.0, 0, 0.02)),
        V.add_cylinder("barrel", radius=0.018, height=0.70, segments=10,
                       loc=(0.56, 0, 0.02), rot=(0, 90, 0)),
        _grip(-0.12, -0.085, 0.17, -12),
        V.add_box("cheek", size=(0.18, 0.045, 0.05), loc=(-0.26, 0, 0.06)),
        V.add_box("stock_pad", size=(0.04, 0.055, 0.12), loc=(-0.37, 0, 0.01)),
    ]
    core = [
        V.add_crystal("charge", radius=0.030, height=0.14, sides=6,
                      loc=(-0.04, 0, -0.055), rot=(0, 0, 0)),
    ]
    trim = [
        V.add_cylinder("scope", radius=0.030, height=0.28, segments=12,
                       loc=(0.02, 0, 0.10), rot=(0, 90, 0)),
        V.add_box("scope_mount", size=(0.05, 0.03, 0.05), loc=(-0.06, 0, 0.075)),
    ]
    for i in range(4):
        trim.append(
            V.add_torus("coil_%d" % i, major_radius=0.034, minor_radius=0.009,
                        major_segments=10, minor_segments=6,
                        loc=(0.34 + i * 0.14, 0, 0.02), rot=(0, 90, 0))
        )
    sockets = [_socket("SOCKET_Muzzle", (0.92, 0, 0.02)),
               _socket("SOCKET_Sight", (0.02, 0, 0.135)),
               _socket("SOCKET_Bipod", (0.62, 0, -0.03))]
    return shell, core, trim, sockets, "core_violet"


def grav_lance():
    """Tactical spear launcher. Two-handed, distortion ring at the head."""
    shell = [
        V.add_box("haft", size=(0.62, 0.05, 0.05), loc=(0.0, 0, 0.0)),
        V.add_cone("head", radius_bottom=0.055, radius_top=0.022, height=0.20,
                   segments=10, loc=(0.40, 0, 0.0), rot=(0, 90, 0)),
        _grip(-0.14, -0.07, 0.14, -10),
        V.add_box("fore_hand", size=(0.045, 0.05, 0.10), loc=(0.16, 0, -0.055),
                  rot=(0, 6, 0)),
    ]
    core = [
        V.add_crystal("lance_tip", radius=0.022, height=0.24, sides=5,
                      loc=(0.60, 0, 0.0), rot=(0, 90, 0)),
        V.add_prism("cell", radius=0.026, height=0.09, sides=6,
                    loc=(-0.06, 0, 0.05)),
    ]
    trim = [
        V.add_torus("distort_a", major_radius=0.085, minor_radius=0.010,
                    major_segments=14, minor_segments=6, loc=(0.50, 0, 0.0),
                    rot=(0, 90, 0)),
        V.add_torus("distort_b", major_radius=0.062, minor_radius=0.008,
                    major_segments=12, minor_segments=6, loc=(0.56, 0, 0.0),
                    rot=(0, 90, 0)),
    ]
    sockets = [_socket("SOCKET_Muzzle", (0.74, 0, 0.0)),
               _socket("SOCKET_Sight", (0.0, 0, 0.045))]
    return shell, core, trim, sockets, "core_cyan"


def bloom_caster():
    """Explosive launcher. Curved tube, petal muzzle, drum of seed shells."""
    shell = [
        V.add_box("body", size=(0.24, 0.075, 0.10), loc=(-0.02, 0, 0.02)),
        V.add_cylinder("tube", radius=0.052, height=0.34, segments=12,
                       loc=(0.22, 0, 0.05), rot=(0, 78, 0)),
        _grip(-0.10, -0.085, 0.16, -14),
        V.add_box("fore_hand", size=(0.05, 0.05, 0.10), loc=(0.12, 0, -0.05)),
    ]
    core = [
        V.add_cylinder("drum", radius=0.070, height=0.055, segments=10,
                       loc=(0.0, 0, -0.03)),
    ]
    trim = []
    for i in range(5):
        angle = i * 72
        trim.append(
            V.add_box("petal_%d" % i, size=(0.075, 0.020, 0.048),
                      loc=(0.375, 0, 0.083), rot=(angle, 62, 0))
        )
    sockets = [_socket("SOCKET_Muzzle", (0.40, 0, 0.09)),
               _socket("SOCKET_Sight", (-0.02, 0, 0.075))]
    return shell, core, trim, sockets, "core_rose"


def arc_loom():
    """Sustained beam. Twin barrels bridged by arcing conduits, big vents."""
    shell = [
        V.add_box("body", size=(0.30, 0.11, 0.10), loc=(0.0, 0, 0.02)),
        V.add_cylinder("barrel_l", radius=0.026, height=0.34, segments=10,
                       loc=(0.29, 0.045, 0.03), rot=(0, 90, 0)),
        V.add_cylinder("barrel_r", radius=0.026, height=0.34, segments=10,
                       loc=(0.29, -0.045, 0.03), rot=(0, 90, 0)),
        _grip(-0.10, -0.085, 0.16, -12),
        V.add_box("fore_hand", size=(0.05, 0.06, 0.10), loc=(0.14, 0, -0.05)),
    ]
    core = [
        V.add_crystal("loom_core", radius=0.038, height=0.16, sides=8,
                      loc=(0.02, 0, 0.02), rot=(0, 90, 0)),
        V.add_cylinder("bridge", radius=0.012, height=0.09, segments=8,
                       loc=(0.40, 0, 0.03), rot=(90, 0, 0)),
    ]
    trim = []
    for i in range(4):
        trim.append(
            V.add_box("vent_%d" % i, size=(0.022, 0.115, 0.030),
                      loc=(-0.04 + i * 0.035, 0, 0.072))
        )
    sockets = [_socket("SOCKET_Muzzle", (0.46, 0, 0.03)),
               _socket("SOCKET_Sight", (0.0, 0, 0.10))]
    return shell, core, trim, sockets, "core_lime"


def tether_mine():
    """Deployable trap. Disc body with four extending anchor arms."""
    shell = [
        V.add_cylinder("disc", radius=0.105, height=0.045, segments=14),
        V.add_cylinder("hub", radius=0.055, height=0.060, segments=12,
                       loc=(0, 0, 0.012)),
    ]
    core = [
        V.add_crystal("sensor", radius=0.030, height=0.075, sides=6,
                      loc=(0, 0, 0.062)),
    ]
    trim = []
    for i in range(4):
        angle = i * 90
        rad = math.radians(angle)
        trim.append(
            V.add_box("anchor_%d" % i, size=(0.085, 0.022, 0.016),
                      loc=(math.cos(rad) * 0.13, math.sin(rad) * 0.13, -0.005),
                      rot=(0, 0, angle))
        )
    sockets = [_socket("SOCKET_Deploy", (0, 0, -0.025))]
    return shell, core, trim, sockets, "core_rose"


def blink_grenade():
    """Throwable teleport. Crystalline orb in a split containment cage."""
    shell = [
        V.add_icosphere("shell_a", radius=0.055, subdivisions=2,
                        loc=(0, 0, 0.012)),
    ]
    core = [
        V.add_crystal("phase_core", radius=0.032, height=0.10, sides=6),
    ]
    trim = [
        V.add_torus("cage_x", major_radius=0.062, minor_radius=0.007,
                    major_segments=14, minor_segments=6, rot=(90, 0, 0)),
        V.add_torus("cage_y", major_radius=0.062, minor_radius=0.007,
                    major_segments=14, minor_segments=6, rot=(0, 90, 0)),
        V.add_torus("cage_z", major_radius=0.062, minor_radius=0.007,
                    major_segments=14, minor_segments=6),
    ]
    sockets = [_socket("SOCKET_Hand", (0, 0, -0.06))]
    return shell, core, trim, sockets, "core_violet"


def barrier_capsule():
    """Deployable shield. Cylindrical canister with a projector head."""
    shell = [
        V.add_cylinder("canister", radius=0.058, height=0.22, segments=12),
        V.add_cone("head", radius_bottom=0.058, radius_top=0.038, height=0.06,
                   segments=12, loc=(0, 0, 0.14)),
        V.add_cylinder("base", radius=0.070, height=0.028, segments=12,
                       loc=(0, 0, -0.118)),
    ]
    core = [
        V.add_cylinder("emitter", radius=0.030, height=0.05, segments=10,
                       loc=(0, 0, 0.185)),
        V.add_prism("window", radius=0.062, height=0.055, sides=6,
                    loc=(0, 0, 0.02)),
    ]
    trim = [
        V.add_torus("band_a", major_radius=0.060, minor_radius=0.008,
                    major_segments=12, minor_segments=6, loc=(0, 0, 0.075)),
        V.add_torus("band_b", major_radius=0.060, minor_radius=0.008,
                    major_segments=12, minor_segments=6, loc=(0, 0, -0.070)),
    ]
    sockets = [_socket("SOCKET_Deploy", (0, 0, -0.135))]
    return shell, core, trim, sockets, "core_cyan"


def healing_chime():
    """Support device. Bell form with concentric resonance rings."""
    shell = [
        V.add_cone("bell", radius_bottom=0.095, radius_top=0.040, height=0.15,
                   segments=14, loc=(0, 0, 0.02)),
        V.add_cylinder("crown", radius=0.038, height=0.05, segments=10,
                       loc=(0, 0, 0.118)),
        V.add_torus("handle", major_radius=0.032, minor_radius=0.008,
                    major_segments=12, minor_segments=6, loc=(0, 0, 0.155),
                    rot=(90, 0, 0)),
    ]
    core = [
        V.add_crystal("clapper", radius=0.026, height=0.085, sides=6,
                      loc=(0, 0, -0.03), rot=(180, 0, 0)),
    ]
    trim = [
        V.add_torus("wave_a", major_radius=0.105, minor_radius=0.006,
                    major_segments=16, minor_segments=6, loc=(0, 0, -0.062)),
        V.add_torus("wave_b", major_radius=0.135, minor_radius=0.005,
                    major_segments=18, minor_segments=6, loc=(0, 0, -0.085)),
    ]
    sockets = [_socket("SOCKET_Hand", (0, 0, 0.175))]
    return shell, core, trim, sockets, "core_lime"


WEAPONS = [
    ("SM_Wpn_PulsePeacemaker", pulse_peacemaker, "Energy pistol / sidearm"),
    ("SM_Wpn_ShardStitcher", shard_stitcher, "SMG / rapid fire"),
    ("SM_Wpn_PrismCarbine", prism_carbine, "Assault rifle / versatile"),
    ("SM_Wpn_EchoBreaker", echo_breaker, "Shotgun / close range"),
    ("SM_Wpn_LongspineDMR", longspine_dmr, "Marksman rifle / precision"),
    ("SM_Wpn_VeilPiercer", veil_piercer, "Sniper rifle / long range"),
    ("SM_Wpn_GravLance", grav_lance, "Tactical utility launcher"),
    ("SM_Wpn_BloomCaster", bloom_caster, "Explosive launcher"),
    ("SM_Wpn_ArcLoom", arc_loom, "Sustained beam weapon"),
    ("SM_Wpn_TetherMine", tether_mine, "Deployable trap"),
    ("SM_Wpn_BlinkGrenade", blink_grenade, "Throwable teleport"),
    ("SM_Wpn_BarrierCapsule", barrier_capsule, "Deployable shield"),
    ("SM_Wpn_HealingChime", healing_chime, "Support device"),
]


def build(out_root, manifest):
    out_dir = os.path.join(out_root, "Weapons")
    print("\n=== WEAPONS (13) ===")

    for name, builder, role in WEAPONS:
        V.reset_scene()
        # Tuned so first-person hero weapons land in the 3k-8k tri budget.
        V.set_detail(2.6)
        mats = _mats()
        shell, core, trim, sockets, core_key = builder()

        shell_obj = V.join(shell, "shell")
        V.assign_material(shell_obj, mats["shell"])
        core_obj = V.join(core, "core")
        V.assign_material(core_obj, mats[core_key])
        parts = [shell_obj, core_obj]
        if trim:
            trim_obj = V.join(trim, "trim")
            V.assign_material(trim_obj, mats["trim"])
            parts.append(trim_obj)

        weapon = V.join(parts, name)
        V.bevel(weapon, width=0.004, segments=2, angle_limit=40)

        # Sockets ship as a JSON sidecar rather than FBX nulls: UE ignores
        # empties on static mesh import, but these coordinates drop straight
        # into the Static Mesh editor / an import script. Values in cm.
        socket_dir = os.path.join(out_dir, "Sockets")
        os.makedirs(socket_dir, exist_ok=True)
        with open(os.path.join(socket_dir, "%s.json" % name), "w",
                  encoding="utf-8") as fh:
            json.dump(
                {
                    "mesh": name,
                    "units": "cm",
                    "sockets": [
                        {
                            "name": s.name,
                            "location": [round(c * 100, 2) for c in s.location],
                            "rotation": [0.0, 0.0, 0.0],
                        }
                        for s in sockets
                    ],
                },
                fh,
                indent=2,
            )

        V.finalize_asset(
            weapon, name, out_dir, manifest,
            category="Weapon",
            lod_ratios=(0.55, 0.30),
            collision="hull",
            texture_res=2048 if V.tri_count(weapon) > 4000 else 1024,
            origin_to_base=False,
            smooth_angle=35.0,
            notes="%s. Sockets: %s" % (
                role, ", ".join(s.name for s in sockets)),
        )


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    m = V.Manifest()
    build(root, m)
    m.write_csv(os.path.join(root, "Documentation", "AssetManifest.csv"))
