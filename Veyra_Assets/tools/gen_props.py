"""Generates environmental props (brief section 6).

Harvestables carry three depletion states each. The states are generated from
one source form by progressive removal rather than modelled separately, so
full/damaged/depleted always share silhouette DNA and swap without popping.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import veyra_lib as V

P = V.PALETTE

# Fixed seed: asset generation must be reproducible build to build.
SEED = 20250808


def _mat(key, name, rough=0.6, metal=0.0, glow=None, strength=4.0):
    return V.make_material(name, P[key], roughness=rough, metallic=metal,
                           emissive=P[glow] if glow else None,
                           emissive_strength=strength)


# --------------------------------------------------------------------------
# harvestable resources - 3 nodes x 3 depletion states
# --------------------------------------------------------------------------


def lumenwood_tree(state, rng):
    """Glowing crystal tree. Canopy sheds as it depletes."""
    trunk_h = (4.6, 3.4, 1.6)[state]
    trunk = [
        V.add_cone("trunk", radius_bottom=0.42, radius_top=0.20,
                   height=trunk_h, segments=10, loc=(0, 0, trunk_h / 2)),
    ]
    for i in range(3 - state):
        a = rng.uniform(0, math.tau)
        h = trunk_h * (0.55 + 0.12 * i)
        trunk.append(
            V.add_cone("branch_%d" % i, radius_bottom=0.13, radius_top=0.05,
                       height=1.5, segments=8,
                       loc=(math.cos(a) * 0.6, math.sin(a) * 0.6, h),
                       rot=(math.degrees(math.sin(a)) * 0.4, 42, math.degrees(a)))
        )
    crystals = []
    count = (11, 6, 2)[state]
    for i in range(count):
        a = rng.uniform(0, math.tau)
        r = rng.uniform(0.3, 1.5)
        z = trunk_h * rng.uniform(0.55, 1.05)
        crystals.append(
            V.add_crystal("leaf_%d" % i, radius=rng.uniform(0.14, 0.26),
                          height=rng.uniform(0.7, 1.3), sides=6,
                          loc=(math.cos(a) * r, math.sin(a) * r, z),
                          rot=(rng.uniform(-28, 28), rng.uniform(-28, 28), 0))
        )
    return trunk, crystals


def stoneweave_deposit(state, rng):
    """Floating rock cluster bound by a woven stone lattice."""
    count = (7, 4, 2)[state]
    rocks = []
    for i in range(count):
        a = rng.uniform(0, math.tau)
        r = rng.uniform(0.0, 1.1)
        z = rng.uniform(0.35, 1.9)
        rock = V.add_icosphere("rock_%d" % i, radius=rng.uniform(0.30, 0.62),
                               subdivisions=1,
                               loc=(math.cos(a) * r, math.sin(a) * r, z))
        rock.scale = (rng.uniform(0.75, 1.3), rng.uniform(0.75, 1.3),
                      rng.uniform(0.6, 1.05))
        V.apply_transforms(rock)
        rocks.append(rock)
    base = V.add_icosphere("base", radius=1.0, subdivisions=1, loc=(0, 0, 0.24))
    base.scale = (1.25, 1.25, 0.34)
    V.apply_transforms(base)
    rocks.append(base)

    seams = []
    for i in range(max(1, count - state)):
        a = rng.uniform(0, math.tau)
        seams.append(
            V.add_torus("seam_%d" % i, major_radius=rng.uniform(0.55, 0.95),
                        minor_radius=0.035, major_segments=14, minor_segments=5,
                        loc=(0, 0, rng.uniform(0.5, 1.6)),
                        rot=(rng.uniform(-40, 40), rng.uniform(-40, 40),
                             math.degrees(a)))
        )
    return rocks, seams


def starsteel_vein(state, rng):
    """Metallic crystal outcropping erupting from a rock shelf."""
    shelf = V.add_icosphere("shelf", radius=1.15, subdivisions=1,
                            loc=(0, 0, 0.28))
    shelf.scale = (1.0, 0.82, 0.36)
    V.apply_transforms(shelf)
    rock = [shelf]
    for i in range(2 - min(state, 2)):
        a = rng.uniform(0, math.tau)
        rock.append(
            V.add_icosphere("chunk_%d" % i, radius=rng.uniform(0.34, 0.52),
                            subdivisions=1,
                            loc=(math.cos(a) * 0.85, math.sin(a) * 0.85, 0.32))
        )
    count = (9, 5, 2)[state]
    veins = []
    for i in range(count):
        a = rng.uniform(0, math.tau)
        r = rng.uniform(0.0, 0.75)
        veins.append(
            V.add_crystal("vein_%d" % i, radius=rng.uniform(0.10, 0.20),
                          height=rng.uniform(0.9, 2.1), sides=5,
                          loc=(math.cos(a) * r, math.sin(a) * r, 0.7),
                          rot=(rng.uniform(-24, 24), rng.uniform(-24, 24), 0))
        )
    return rock, veins


HARVESTABLES = [
    ("LumenwoodTree", lumenwood_tree, "wood_warm", "crystal_amber",
     "Lumenwood - warm amber glow"),
    ("StoneweaveDeposit", stoneweave_deposit, "stone_grey", "crystal_cyan",
     "Stoneweave - cool blue glow"),
    ("StarsteelVein", starsteel_vein, "steel_dark", "crystal_violet",
     "Starsteel - white/violet glow"),
]
STATES = ["Full", "Damaged", "Depleted"]


# --------------------------------------------------------------------------
# loot containers
# --------------------------------------------------------------------------


def supply_crate(tier):
    """tier 0/1/2 = common / uncommon / rare."""
    body = [
        V.add_box("crate", size=(0.90, 0.70, 0.62), loc=(0, 0, 0.31)),
        V.add_box("lid", size=(0.94, 0.74, 0.09), loc=(0, 0, 0.645)),
    ]
    for sx in (-1, 1):
        for sy in (-1, 1):
            body.append(V.add_box("corner_%d%d" % (sx, sy),
                                  size=(0.09, 0.09, 0.66),
                                  loc=(sx * 0.425, sy * 0.325, 0.31)))
    band = [
        V.add_box("band_h", size=(0.96, 0.10, 0.07), loc=(0, 0, 0.40)),
        V.add_box("band_v", size=(0.10, 0.76, 0.07), loc=(0, 0, 0.40)),
    ]
    glow = []
    for i in range(tier + 1):
        glow.append(V.add_crystal("mark_%d" % i, radius=0.045, height=0.14,
                                  sides=6,
                                  loc=(-0.18 + i * 0.18, -0.37, 0.44),
                                  rot=(90, 0, 0)))
    return body, band, glow


def ancient_chest(biome_key):
    body = [
        V.add_box("chest", size=(1.00, 0.62, 0.52), loc=(0, 0, 0.26)),
    ]
    lid = V.add_cylinder("lid", radius=0.31, height=1.00, segments=12,
                         loc=(0, 0, 0.52), rot=(0, 90, 0))
    body.append(lid)
    trim = [
        V.add_box("clasp", size=(0.16, 0.10, 0.22), loc=(0, -0.32, 0.42)),
        V.add_torus("rib_l", major_radius=0.32, minor_radius=0.035,
                    major_segments=12, minor_segments=5, loc=(-0.32, 0, 0.52),
                    rot=(0, 90, 0)),
        V.add_torus("rib_r", major_radius=0.32, minor_radius=0.035,
                    major_segments=12, minor_segments=5, loc=(0.32, 0, 0.52),
                    rot=(0, 90, 0)),
    ]
    for sx in (-1, 1):
        trim.append(V.add_box("foot_%d" % sx, size=(0.12, 0.12, 0.10),
                              loc=(sx * 0.42, 0, 0.05)))
    glow = [V.add_crystal("chest_core", radius=0.05, height=0.16, sides=6,
                          loc=(0, -0.34, 0.42), rot=(90, 0, 0))]
    return body, trim, glow


def crash_pod():
    body = [
        V.add_cone("pod", radius_bottom=0.62, radius_top=0.42, height=1.10,
                   segments=12, loc=(0, 0, 0.55)),
        V.add_cylinder("collar", radius=0.66, height=0.14, segments=12,
                       loc=(0, 0, 0.20)),
    ]
    trim = []
    for i in range(4):
        a = math.radians(i * 90 + 45)
        trim.append(V.add_box("strut_%d" % i, size=(0.10, 0.10, 0.56),
                              loc=(math.cos(a) * 0.58, math.sin(a) * 0.58, 0.28),
                              rot=(math.degrees(math.sin(a)) * 0.22, 16,
                                   math.degrees(a))))
    # collapsed chute canopy draped over one side
    canopy = V.add_sphere("canopy", radius=0.95, segments=14, rings=8,
                          loc=(0.85, 0.20, 0.32))
    canopy.scale = (1.0, 1.0, 0.30)
    V.apply_transforms(canopy)
    trim.append(canopy)
    glow = [V.add_crystal("beacon", radius=0.06, height=0.24, sides=6,
                          loc=(0, 0, 1.20))]
    return body, trim, glow


# --------------------------------------------------------------------------
# mobility elements
# --------------------------------------------------------------------------


def wind_current_pad():
    body = [V.add_cylinder("pad", radius=1.30, height=0.14, segments=16,
                           loc=(0, 0, 0.07))]
    trim = [V.add_torus("rim", major_radius=1.30, minor_radius=0.07,
                        major_segments=20, minor_segments=6, loc=(0, 0, 0.07))]
    glow = [
        V.add_cylinder("glow_disc", radius=1.05, height=0.05, segments=16,
                       loc=(0, 0, 0.16)),
        V.add_torus("ring_in", major_radius=0.62, minor_radius=0.045,
                    major_segments=16, minor_segments=6, loc=(0, 0, 0.20)),
    ]
    return body, trim, glow


def bounce_pad():
    body = [
        V.add_cylinder("base", radius=1.05, height=0.20, segments=14,
                       loc=(0, 0, 0.10)),
        V.add_cylinder("plate", radius=0.88, height=0.16, segments=14,
                       loc=(0, 0, 0.42)),
    ]
    trim = []
    for i in range(6):
        a = math.radians(i * 60)
        trim.append(V.add_cylinder("spring_%d" % i, radius=0.07, height=0.24,
                                   segments=8,
                                   loc=(math.cos(a) * 0.62, math.sin(a) * 0.62,
                                        0.28)))
    glow = [V.add_torus("edge", major_radius=0.88, minor_radius=0.05,
                        major_segments=16, minor_segments=6, loc=(0, 0, 0.50))]
    return body, trim, glow


def zipline_anchor():
    body = [
        V.add_cylinder("post", radius=0.20, height=2.60, segments=10,
                       loc=(0, 0, 1.30)),
        V.add_cylinder("foot", radius=0.46, height=0.22, segments=12,
                       loc=(0, 0, 0.11)),
    ]
    trim = [
        V.add_box("arm", size=(0.90, 0.16, 0.16), loc=(0.36, 0, 2.46),
                  rot=(0, -14, 0)),
        V.add_torus("hook", major_radius=0.20, minor_radius=0.045,
                    major_segments=12, minor_segments=5, loc=(0.76, 0, 2.34),
                    rot=(0, 90, 0)),
    ]
    glow = [V.add_crystal("anchor_core", radius=0.09, height=0.30, sides=6,
                          loc=(0, 0, 2.10))]
    return body, trim, glow


def launch_vent():
    body = [
        V.add_cylinder("tube", radius=0.80, height=1.70, segments=14,
                       loc=(0, 0, 0.85), cap=False),
        V.add_cylinder("collar", radius=0.98, height=0.24, segments=14,
                       loc=(0, 0, 0.12)),
    ]
    trim = []
    for i in range(4):
        a = math.radians(i * 90)
        trim.append(V.add_box("fin_%d" % i, size=(0.14, 0.44, 1.40),
                              loc=(math.cos(a) * 0.86, math.sin(a) * 0.86, 0.80),
                              rot=(0, 0, math.degrees(a))))
    glow = [
        V.add_cylinder("throat", radius=0.62, height=0.10, segments=14,
                       loc=(0, 0, 0.30)),
        V.add_torus("mouth", major_radius=0.80, minor_radius=0.06,
                    major_segments=16, minor_segments=6, loc=(0, 0, 1.70)),
    ]
    return body, trim, glow


def gravity_lift():
    body = [
        V.add_cylinder("base", radius=1.15, height=0.26, segments=14,
                       loc=(0, 0, 0.13)),
        V.add_cylinder("cap", radius=1.15, height=0.26, segments=14,
                       loc=(0, 0, 5.60)),
    ]
    trim = []
    for i in range(3):
        a = math.radians(i * 120)
        trim.append(V.add_cylinder("column_%d" % i, radius=0.11, height=5.40,
                                   segments=8,
                                   loc=(math.cos(a) * 1.00, math.sin(a) * 1.00,
                                        2.90)))
    glow = [V.add_cylinder("field", radius=0.88, height=5.30, segments=16,
                           loc=(0, 0, 2.90), cap=False)]
    return body, trim, glow


# --------------------------------------------------------------------------
# decorative props
# --------------------------------------------------------------------------


def broken_pillar(rng):
    h = rng.uniform(2.2, 3.8)
    body = [V.add_cylinder("shaft", radius=0.42, height=h, segments=12,
                           loc=(0, 0, h / 2)),
            V.add_box("plinth", size=(1.15, 1.15, 0.34), loc=(0, 0, 0.17))]
    trim = [V.add_torus("collar", major_radius=0.44, minor_radius=0.06,
                        major_segments=12, minor_segments=5, loc=(0, 0, 0.42))]
    cutter = V.add_box("cut", size=(2.4, 2.4, 1.6), loc=(0.3, 0.2, h + 0.55),
                       rot=(rng.uniform(14, 30), rng.uniform(-24, 24), 0))
    return body, trim, [], cutter


def statue_fragment(rng):
    body = [
        V.add_box("plinth", size=(1.30, 1.30, 0.46), loc=(0, 0, 0.23)),
        V.add_cylinder("legs", radius=0.34, height=1.10, segments=10,
                       loc=(0, 0, 1.00)),
        V.add_box("torso", size=(0.72, 0.44, 0.90), loc=(0, 0, 1.94)),
    ]
    for sign in (1, -1):
        body.append(V.add_cylinder("arm_%d" % sign, radius=0.13, height=0.72,
                                   segments=8, loc=(sign * 0.42, 0, 2.16),
                                   rot=(0, sign * 26, 0)))
    trim = [V.add_crystal("relic", radius=0.09, height=0.30, sides=6,
                          loc=(0, -0.26, 2.10), rot=(90, 0, 0))]
    cutter = V.add_box("cut", size=(3.0, 3.0, 1.4), loc=(0.5, 0, 2.72),
                       rot=(0, rng.uniform(16, 34), 0))
    return body, trim, [], cutter


def biome_plant(rng, tall=False):
    h = rng.uniform(1.1, 2.0) if tall else rng.uniform(0.35, 0.75)
    stems, fronds = [], []
    for i in range(rng.randint(3, 6)):
        a = rng.uniform(0, math.tau)
        lean = rng.uniform(8, 26)
        stems.append(V.add_cone("stem_%d" % i, radius_bottom=0.05,
                                radius_top=0.02, height=h, segments=6,
                                loc=(math.cos(a) * 0.12, math.sin(a) * 0.12,
                                     h / 2),
                                rot=(math.sin(a) * lean, math.cos(a) * lean, 0)))
        frond = V.add_icosphere("frond_%d" % i, radius=rng.uniform(0.16, 0.30),
                                subdivisions=1,
                                loc=(math.cos(a) * 0.22, math.sin(a) * 0.22, h))
        frond.scale = (1.0, 1.0, 0.42)
        V.apply_transforms(frond)
        fronds.append(frond)
    return stems, fronds, []


def giant_mushroom(rng):
    h = rng.uniform(2.4, 4.2)
    stem = [V.add_cone("stem", radius_bottom=0.34, radius_top=0.24, height=h,
                       segments=10, loc=(0, 0, h / 2))]
    cap = V.add_sphere("cap", radius=1.35, segments=16, rings=8, loc=(0, 0, h))
    cap.scale = (1.0, 1.0, 0.46)
    V.apply_transforms(cap)
    gills = [cap]
    glow = []
    for i in range(6):
        a = math.radians(i * 60)
        glow.append(V.add_sphere("spot_%d" % i, radius=0.13, segments=8,
                                 rings=6,
                                 loc=(math.cos(a) * 0.80, math.sin(a) * 0.80,
                                      h + 0.22)))
    return stem, gills, glow


def shipwreck_debris(rng):
    body = [V.add_box("hull", size=(3.4, 1.5, 1.0), loc=(0, 0, 0.5),
                      rot=(rng.uniform(-14, 14), rng.uniform(-10, 10), 0))]
    trim = []
    for i in range(rng.randint(3, 5)):
        trim.append(V.add_box("rib_%d" % i, size=(0.12, 1.7, 1.3),
                              loc=(-1.4 + i * 0.75, 0, 0.75),
                              rot=(0, rng.uniform(-12, 12), 0)))
    trim.append(V.add_cylinder("mast", radius=0.14, height=2.8, segments=8,
                               loc=(1.1, 0.2, 1.4), rot=(22, 0, 0)))
    return body, trim, []


def rubble_pile(rng):
    chunks = []
    for i in range(rng.randint(6, 11)):
        a = rng.uniform(0, math.tau)
        r = rng.uniform(0, 1.0)
        c = V.add_icosphere("chunk_%d" % i, radius=rng.uniform(0.16, 0.40),
                            subdivisions=1,
                            loc=(math.cos(a) * r, math.sin(a) * r,
                                 rng.uniform(0.12, 0.55)))
        c.scale = (rng.uniform(0.7, 1.4), rng.uniform(0.7, 1.4),
                   rng.uniform(0.5, 1.0))
        V.apply_transforms(c)
        chunks.append(c)
    return chunks, [], []


def floating_lantern():
    body = [V.add_prism("cage", radius=0.24, height=0.42, sides=6,
                        loc=(0, 0, 0.42))]
    trim = [
        V.add_prism("cap", radius=0.28, height=0.10, sides=6, loc=(0, 0, 0.68)),
        V.add_prism("base", radius=0.28, height=0.10, sides=6, loc=(0, 0, 0.16)),
        V.add_torus("halo", major_radius=0.34, minor_radius=0.03,
                    major_segments=14, minor_segments=5, loc=(0, 0, 0.42)),
    ]
    glow = [V.add_crystal("flame", radius=0.11, height=0.32, sides=6,
                          loc=(0, 0, 0.42))]
    return body, trim, glow


def crystal_lamp():
    body = [
        V.add_cylinder("post", radius=0.10, height=2.20, segments=8,
                       loc=(0, 0, 1.10)),
        V.add_cylinder("foot", radius=0.30, height=0.16, segments=12,
                       loc=(0, 0, 0.08)),
    ]
    trim = [V.add_prism("head", radius=0.26, height=0.34, sides=6,
                        loc=(0, 0, 2.32))]
    glow = [V.add_crystal("bulb", radius=0.15, height=0.44, sides=6,
                          loc=(0, 0, 2.32))]
    return body, trim, glow


def wall_torch():
    body = [
        V.add_box("bracket", size=(0.16, 0.34, 0.16), loc=(0, 0.10, 0.10)),
        V.add_cylinder("arm", radius=0.06, height=0.44, segments=8,
                       loc=(0, -0.10, 0.26), rot=(-52, 0, 0)),
    ]
    trim = [V.add_cone("bowl", radius_bottom=0.10, radius_top=0.20, height=0.22,
                       segments=10, loc=(0, -0.30, 0.46))]
    glow = [V.add_crystal("fire", radius=0.13, height=0.36, sides=6,
                          loc=(0, -0.30, 0.66))]
    return body, trim, glow


def build(out_root, manifest):
    rng = random.Random(SEED)
    root_dir = os.path.join(out_root, "Props")

    # ---- harvestables ----
    print("\n=== PROPS: HARVESTABLES (3 x 3 states) ===")
    for base_name, builder, body_key, glow_key, desc in HARVESTABLES:
        for state, state_name in enumerate(STATES):
            V.reset_scene()
            V.set_detail(1.4)
            body_mat = _mat(body_key, "MI_Prop_%s_Body" % base_name,
                            rough=0.66)
            glow_mat = _mat(glow_key, "MI_Prop_%s_Glow" % base_name,
                            rough=0.12, glow=glow_key, strength=5.0)

            solid, glow = builder(state, random.Random(SEED + state))
            groups = []
            if solid:
                s = V.join(solid, "solid")
                V.assign_material(s, body_mat)
                groups.append(s)
            if glow:
                g = V.join(glow, "glow")
                V.assign_material(g, glow_mat)
                groups.append(g)

            name = "SM_Harv_%s_%s" % (base_name, state_name)
            obj = V.join(groups, name)
            V.finalize_asset(
                obj, name, os.path.join(root_dir, "Harvestables"), manifest,
                category="Prop/Harvestable",
                lod_ratios=(0.5, 0.25), collision="hull", texture_res=1024,
                notes="%s. Depletion state %d/3 (%s)."
                      % (desc, state + 1, state_name),
            )

    # ---- loot containers ----
    print("\n=== PROPS: LOOT CONTAINERS ===")
    containers = [
        ("SM_Loot_SupplyCrate_Common", lambda: supply_crate(0), "steel_dark",
         "crystal_cyan", "Common supply crate"),
        ("SM_Loot_SupplyCrate_Uncommon", lambda: supply_crate(1), "steel_dark",
         "crystal_lime", "Uncommon supply crate"),
        ("SM_Loot_SupplyCrate_Rare", lambda: supply_crate(2), "steel_dark",
         "crystal_violet", "Rare supply crate"),
        ("SM_Loot_AncientChest_Dunes", lambda: ancient_chest("sand_gold"),
         "sand_gold", "crystal_amber", "Ancient chest - Prism Dunes"),
        ("SM_Loot_AncientChest_Jungle", lambda: ancient_chest("brass"),
         "brass", "crystal_lime", "Ancient chest - Brassfall Jungle"),
        ("SM_Loot_AncientChest_Tundra", lambda: ancient_chest("ice_blue"),
         "ice_blue", "crystal_cyan", "Ancient chest - Aurora Tundra"),
        ("SM_Loot_AncientChest_Steppes", lambda: ancient_chest("obsidian"),
         "obsidian", "crystal_amber", "Ancient chest - Obsidian Steppes"),
        ("SM_Loot_CrashPod", crash_pod, "steel_light", "crystal_rose",
         "Supply drop pod with collapsed canopy"),
    ]
    for name, builder, body_key, glow_key, desc in containers:
        _emit(name, builder, body_key, glow_key, desc, "Prop/LootContainer",
              os.path.join(root_dir, "LootContainers"), manifest,
              detail=1.4, collision="box")

    # ---- mobility ----
    print("\n=== PROPS: MOBILITY ===")
    mobility = [
        ("SM_Mob_WindCurrentPad", wind_current_pad, "steel_light",
         "crystal_cyan", "Wind current pad - vertical boost"),
        ("SM_Mob_BouncePad", bounce_pad, "steel_dark", "crystal_lime",
         "Bounce pad - spring launch"),
        ("SM_Mob_ZiplineAnchor", zipline_anchor, "brass", "crystal_amber",
         "Zipline anchor point"),
        ("SM_Mob_LaunchVent", launch_vent, "rust", "crystal_amber",
         "Vertical launch tube"),
        ("SM_Mob_GravityLift", gravity_lift, "starsteel", "crystal_violet",
         "Gravity lift column"),
    ]
    for name, builder, body_key, glow_key, desc in mobility:
        _emit(name, builder, body_key, glow_key, desc, "Prop/Mobility",
              os.path.join(root_dir, "Mobility"), manifest,
              detail=1.5, collision="hull")

    # ---- decorative ----
    print("\n=== PROPS: DECORATIVE ===")
    decor = [
        ("SM_Dec_BrokenPillar_A", lambda: broken_pillar(random.Random(SEED + 1)),
         "stone_grey", "crystal_amber", "Broken ancient pillar"),
        ("SM_Dec_BrokenPillar_B", lambda: broken_pillar(random.Random(SEED + 2)),
         "stone_grey", "crystal_amber", "Broken ancient pillar, variant"),
        ("SM_Dec_StatueFragment", lambda: statue_fragment(random.Random(SEED + 3)),
         "stone_dark", "crystal_violet", "Shattered guardian statue"),
        ("SM_Dec_Plant_Jungle", lambda: biome_plant(random.Random(SEED + 4), True),
         "foliage_deep", "crystal_lime", "Brassfall Jungle undergrowth"),
        ("SM_Dec_Plant_Lagoon", lambda: biome_plant(random.Random(SEED + 5), True),
         "foliage", "crystal_lime", "Cinder Lagoon palm cluster"),
        ("SM_Dec_Plant_Tundra", lambda: biome_plant(random.Random(SEED + 6), False),
         "ice_blue", "crystal_cyan", "Aurora Tundra frost shrub"),
        ("SM_Dec_Mushroom_Giant", lambda: giant_mushroom(random.Random(SEED + 7)),
         "fungal_violet", "crystal_lime", "Mycelium Reach giant mushroom"),
        ("SM_Dec_ShipwreckDebris", lambda: shipwreck_debris(random.Random(SEED + 8)),
         "wood_warm", "rust", "Hollow Tides wreck section"),
        ("SM_Dec_RubblePile", lambda: rubble_pile(random.Random(SEED + 9)),
         "stone_grey", "stone_dark", "Generic rubble scatter"),
        ("SM_Dec_FloatingLantern", floating_lantern, "brass", "crystal_amber",
         "Floating lantern"),
        ("SM_Dec_CrystalLamp", crystal_lamp, "steel_dark", "crystal_cyan",
         "Crystal street lamp"),
        ("SM_Dec_WallTorch", wall_torch, "rust", "crystal_amber",
         "Wall-mounted torch"),
    ]
    for name, builder, body_key, glow_key, desc in decor:
        _emit(name, builder, body_key, glow_key, desc, "Prop/Decorative",
              os.path.join(root_dir, "Decorative"), manifest,
              detail=1.3, collision="hull")


def _emit(name, builder, body_key, glow_key, desc, category, out_dir,
          manifest, detail=1.4, collision="hull"):
    V.reset_scene()
    V.set_detail(detail)
    body_mat = _mat(body_key, "MI_Prop_%s_Body" % name, rough=0.6, metal=0.25)
    trim_mat = _mat(body_key, "MI_Prop_%s_Trim" % name, rough=0.42, metal=0.5)
    glow_mat = _mat(glow_key, "MI_Prop_%s_Glow" % name, rough=0.12,
                    glow=glow_key, strength=5.0)

    result = builder()
    cutter = result[3] if len(result) > 3 else None
    body, trim, glow = result[0], result[1], result[2]

    groups = []
    for parts, mat, gname in ((body, body_mat, "body"), (trim, trim_mat, "trim"),
                              (glow, glow_mat, "glow")):
        if parts:
            g = V.join(parts, gname)
            V.assign_material(g, mat)
            groups.append(g)

    obj = V.join(groups, name)
    if cutter is not None:
        V.boolean(obj, cutter, "DIFFERENCE")

    V.finalize_asset(
        obj, name, out_dir, manifest, category=category,
        lod_ratios=(0.5, 0.25), collision=collision, texture_res=1024,
        notes=desc,
    )


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    m = V.Manifest()
    m.merge_csv(os.path.join(root, "Documentation", "AssetManifest.csv"))
    build(root, m)
    m.write_csv(os.path.join(root, "Documentation", "AssetManifest.csv"))
