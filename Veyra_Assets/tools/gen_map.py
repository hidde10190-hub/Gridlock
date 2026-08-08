"""Generates the battle royale map "The Sundered Meridian" (brief section 1).

Deliverables produced here:
  * A 16-bit landscape heightmap (1009x1009) plus 8 biome weightmaps, which is
    what Unreal actually wants for a 4km x 4km Landscape - an FBX of that area
    as a single mesh would be unusable in-editor.
  * A decimated FBX base mesh of the same surface, for blockout/reference and
    for studios that prefer mesh terrain.
  * Signature terrain modules per biome (3 x 8).
  * 12 POI blockouts, with The Clockspire built out as the proof-of-concept
    landmark the brief asks to lead with.
  * MapLayout.json - biome sectors, POI world coordinates and radii.

Coordinate contract: the playable square is 4000m x 4000m centred on the world
origin. The Meridian Core stands at (0, 0). Compass north is +Y.
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import veyra_lib as V

P = V.PALETTE

MAP_SIZE = 4000.0          # metres, playable square
HEIGHTMAP_RES = 1009       # UE-friendly landscape resolution
MAX_HEIGHT = 620.0         # metres of vertical range encoded in the heightmap
SEED = 20250808

# sector centre angle (degrees, 0 = +X/east) -> biome
BIOMES = [
    ("AuroraTundra", 0, "Frozen wastes, glowing ice caves", "ice_blue"),
    ("MyceliumReach", 45, "Bioluminescent fungal marshland", "fungal_violet"),
    ("SkyharborGraveyard", 90, "Elevated floating dockyards", "wood_warm"),
    ("ObsidianSteppes", 135, "Dark volcanic plains", "obsidian"),
    ("CinderLagoon", 180, "Tropical lagoon, smuggler ruins", "water_teal"),
    ("PrismDunes", 225, "Glassy crystalline desert", "sand_gold"),
    ("BrassfallJungle", 270, "Dense jungle over brass ruins", "foliage_deep"),
    ("HollowTides", 315, "Flooded coastal ruins, ship graveyards", "rust"),
]

# name, biome, angle deg, radius from centre (m), footprint radius (m)
POIS = [
    ("TheClockspire", "MeridianCore", 0, 0, 260),
    ("LeviathanDocks", "HollowTides", 318, 1250, 190),
    ("StarwellObservatory", "AuroraTundra", 8, 1180, 130),
    ("GlassworksBazaar", "PrismDunes", 228, 1150, 165),
    ("DriftCitadel", "SkyharborGraveyard", 84, 1320, 200),
    ("SunkenChorus", "HollowTides", 340, 1640, 145),
    ("ReactorNine", "ObsidianSteppes", 138, 1220, 175),
    ("WhisperGardens", "MyceliumReach", 44, 1160, 155),
    ("TheShatteredCauseway", "CinderLagoon", 170, 900, 210),
    ("VaultOfEchoes", "BrassfallJungle", 268, 1300, 140),
    ("HighwakeStation", "SkyharborGraveyard", 104, 1620, 120),
    ("BloomfieldTerrace", "CinderLagoon", 196, 1290, 160),
]


# --------------------------------------------------------------------------
# terrain field
# --------------------------------------------------------------------------


def _value_noise(shape, cells, rng):
    """Bilinearly-upsampled value noise - one fBm octave."""
    gh, gw = cells + 1, cells + 1
    grid = rng.random((gh, gw))
    ys = np.linspace(0, cells, shape[0])
    xs = np.linspace(0, cells, shape[1])
    y0 = np.floor(ys).astype(int).clip(0, cells - 1)
    x0 = np.floor(xs).astype(int).clip(0, cells - 1)
    ty = (ys - y0)[:, None]
    tx = (xs - x0)[None, :]
    # smoothstep for C1 continuity between cells
    ty = ty * ty * (3 - 2 * ty)
    tx = tx * tx * (3 - 2 * tx)
    g00 = grid[np.ix_(y0, x0)]
    g10 = grid[np.ix_(y0 + 1, x0)]
    g01 = grid[np.ix_(y0, x0 + 1)]
    g11 = grid[np.ix_(y0 + 1, x0 + 1)]
    return (g00 * (1 - ty) * (1 - tx) + g10 * ty * (1 - tx)
            + g01 * (1 - ty) * tx + g11 * ty * tx)


def _fbm(shape, octaves=6, base_cells=4, seed=SEED):
    rng = np.random.default_rng(seed)
    total = np.zeros(shape)
    amplitude, norm = 1.0, 0.0
    for o in range(octaves):
        total += amplitude * _value_noise(shape, base_cells * (2 ** o), rng)
        norm += amplitude
        amplitude *= 0.5
    return total / norm


def build_height_field(res=HEIGHTMAP_RES):
    """Returns (height 0..1 array, per-biome weight arrays, sector index map).

    Composition: island falloff -> biome-specific terrain character ->
    Meridian Core plateau -> POI flattening pads.
    """
    ys, xs = np.mgrid[0:res, 0:res]
    # world coordinates in metres, +Y north
    wx = (xs / (res - 1) - 0.5) * MAP_SIZE
    wy = (0.5 - ys / (res - 1)) * MAP_SIZE

    dist = np.sqrt(wx ** 2 + wy ** 2)
    angle = (np.degrees(np.arctan2(wy, wx)) + 360.0) % 360.0

    # island falloff: land out to ~1800m, shelving into water by 2000m
    falloff = np.clip(1.0 - (dist - 1500.0) / 620.0, 0.0, 1.0)
    falloff = falloff * falloff * (3 - 2 * falloff)

    ridged = 1.0 - np.abs(_fbm((res, res), 6, 4, SEED) * 2 - 1)
    rolling = _fbm((res, res), 5, 3, SEED + 11)
    fine = _fbm((res, res), 7, 8, SEED + 22)

    # per-biome elevation character, blended by angular distance to sector
    height = np.zeros((res, res))
    weights = {}
    total_w = np.zeros((res, res))
    for name, centre_deg, _desc, _col in BIOMES:
        delta = np.abs(((angle - centre_deg + 180.0) % 360.0) - 180.0)
        # 45 degree sectors with soft 22 degree blend shoulders
        w = np.clip(1.0 - (delta - 22.5) / 22.0, 0.0, 1.0)
        w = w * w * (3 - 2 * w)
        weights[name] = w
        total_w += w

        if name == "SkyharborGraveyard":
            band = 0.34 + 0.30 * rolling + 0.16 * ridged      # elevated plateau
        elif name == "ObsidianSteppes":
            band = 0.13 + 0.10 * rolling + 0.05 * fine        # flat volcanic
        elif name == "PrismDunes":
            band = 0.14 + 0.20 * rolling                       # rolling dunes
        elif name == "AuroraTundra":
            band = 0.20 + 0.16 * rolling + 0.14 * ridged       # icy plateaus
        elif name == "HollowTides":
            band = 0.03 + 0.09 * rolling                       # flooded, low
        elif name == "CinderLagoon":
            band = 0.05 + 0.11 * rolling + 0.04 * fine         # lagoon shelf
        elif name == "MyceliumReach":
            band = 0.10 + 0.13 * rolling + 0.06 * fine         # marsh
        else:  # BrassfallJungle
            band = 0.16 + 0.19 * rolling + 0.09 * ridged       # dense hills
        height += band * w

    total_w = np.maximum(total_w, 1e-6)
    height /= total_w
    for name in weights:
        weights[name] = weights[name] / total_w

    height *= falloff

    # Meridian Core: a raised shattered plateau at map centre
    core = np.clip(1.0 - dist / 620.0, 0.0, 1.0)
    core = core * core * (3 - 2 * core)
    height = height * (1 - core * 0.85) + core * 0.62

    # POI pads: flatten each footprint so structures sit on buildable ground
    for name, _biome, ang, rad, foot in POIS:
        px = math.cos(math.radians(ang)) * rad
        py = math.sin(math.radians(ang)) * rad
        pd = np.sqrt((wx - px) ** 2 + (wy - py) ** 2)
        pad = np.clip(1.0 - pd / foot, 0.0, 1.0)
        pad = pad * pad * (3 - 2 * pad)
        target = float(np.median(height[pd < max(foot * 0.35, 1.0)]))
        height = height * (1 - pad) + target * pad

    return np.clip(height, 0.0, 1.0), weights, dist


# --------------------------------------------------------------------------
# image writing
# --------------------------------------------------------------------------


def _save_png(array01, path, name, depth=16, greyscale=True):
    """Write a float 0..1 array as a PNG through Blender's image pipeline."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    h, w = array01.shape
    img = bpy.data.images.new(name, width=w, height=h, alpha=False,
                              float_buffer=True)
    # Blender image origin is bottom-left; our array is top-left.
    flipped = np.flipud(array01).astype(np.float32)
    rgba = np.empty((h, w, 4), dtype=np.float32)
    rgba[:, :, 0] = flipped
    rgba[:, :, 1] = flipped
    rgba[:, :, 2] = flipped
    rgba[:, :, 3] = 1.0
    img.pixels.foreach_set(rgba.ravel())

    scene_settings = bpy.context.scene.render.image_settings
    scene_settings.file_format = "PNG"
    scene_settings.color_mode = "BW" if greyscale else "RGB"
    scene_settings.color_depth = str(depth)
    # Heightmaps and masks are data, not colour - must not be tone-mapped.
    img.colorspace_settings.name = "Non-Color"
    img.save_render(path)
    bpy.data.images.remove(img)
    return path


# --------------------------------------------------------------------------
# biome terrain modules
# --------------------------------------------------------------------------


def biome_modules(biome, rng):
    """Three signature modules per biome: a terrain form and two set pieces."""
    if biome == "PrismDunes":
        dune = V.add_heightfield("dune", 40, 40, 18, 18,
                                 lambda u, v: (math.sin(u * 7.5) * 1.6
                                               + math.cos(v * 5.2) * 1.2
                                               + rng.uniform(-0.3, 0.3)))
        shards = [V.add_crystal("shard_%d" % i, radius=rng.uniform(1.4, 3.4),
                                height=rng.uniform(12, 42), sides=6,
                                loc=(rng.uniform(-9, 9), rng.uniform(-9, 9), 0),
                                rot=(rng.uniform(-12, 12), rng.uniform(-12, 12), 0))
                  for i in range(7)]
        buried = [V.add_box("slab_%d" % i, size=(rng.uniform(6, 16), 6, 4),
                            loc=(rng.uniform(-8, 8), rng.uniform(-8, 8),
                                 rng.uniform(-1.4, 1.0)),
                            rot=(rng.uniform(-14, 14), rng.uniform(-16, 16),
                                 rng.uniform(0, 180)))
                  for i in range(6)]
        return [("Dunes", [dune], "sand_gold"),
                ("CrystalCluster", shards, "crystal_amber"),
                ("BuriedRuin", buried, "sand_gold")]

    if biome == "BrassfallJungle":
        floor = V.add_heightfield("floor", 40, 40, 16, 16,
                                  lambda u, v: (math.sin(u * 4.1) * 2.4
                                                + math.cos(v * 3.3) * 2.0))
        ruin = [V.add_box("brass_block_%d" % i,
                          size=(rng.uniform(4, 9), rng.uniform(4, 9),
                                rng.uniform(3, 11)),
                          loc=(rng.uniform(-10, 10), rng.uniform(-10, 10),
                               rng.uniform(1, 6)),
                          rot=(0, 0, rng.uniform(0, 90)))
                for i in range(8)]
        roots = [V.add_torus("root_%d" % i, major_radius=rng.uniform(3, 7),
                             minor_radius=rng.uniform(0.4, 0.9),
                             major_segments=14, minor_segments=6,
                             loc=(rng.uniform(-8, 8), rng.uniform(-8, 8),
                                  rng.uniform(0, 5)),
                             rot=(rng.uniform(40, 110), rng.uniform(-40, 40),
                                  rng.uniform(0, 180)))
                 for i in range(7)]
        return [("JungleFloor", [floor], "foliage_deep"),
                ("BrassRuin", ruin, "brass"),
                ("RootTangle", roots, "wood_warm")]

    if biome == "HollowTides":
        bed = V.add_heightfield("bed", 40, 40, 16, 16,
                                lambda u, v: math.sin(u * 3.0 + v * 2.0) * 1.2)
        hulks = []
        for i in range(4):
            h = V.add_cone("hulk_%d" % i, radius_bottom=rng.uniform(2.5, 4.5),
                           radius_top=rng.uniform(1.0, 2.0),
                           height=rng.uniform(16, 30), segments=10,
                           loc=(rng.uniform(-12, 12), rng.uniform(-12, 12), 2),
                           rot=(rng.uniform(62, 96), 0, rng.uniform(0, 180)))
            hulks.append(h)
        docks = []
        for i in range(9):
            docks.append(V.add_box("pile_%d" % i, size=(0.8, 0.8, rng.uniform(4, 9)),
                                   loc=(rng.uniform(-14, 14), rng.uniform(-14, 14),
                                        2.5)))
        docks.append(V.add_box("deck", size=(26, 5, 0.6), loc=(0, 0, 5.4)))
        return [("TidalBed", [bed], "water_teal"),
                ("ShipHulks", hulks, "rust"),
                ("BrokenDocks", docks, "wood_warm")]

    if biome == "AuroraTundra":
        ice = V.add_heightfield("ice", 40, 40, 16, 16,
                                lambda u, v: (math.cos(u * 5.0) * 3.0
                                              + math.sin(v * 4.0) * 2.4))
        spires = [V.add_crystal("ice_%d" % i, radius=rng.uniform(1.6, 3.6),
                                height=rng.uniform(10, 30), sides=7,
                                loc=(rng.uniform(-11, 11), rng.uniform(-11, 11), 0),
                                rot=(rng.uniform(-10, 10), rng.uniform(-10, 10), 0))
                  for i in range(8)]
        machine = [V.add_cylinder("gear_%d" % i, radius=rng.uniform(2, 5),
                                  height=rng.uniform(1, 2.4), segments=14,
                                  loc=(rng.uniform(-9, 9), rng.uniform(-9, 9),
                                       rng.uniform(-1, 2)),
                                  rot=(rng.uniform(60, 120), 0, 0))
                   for i in range(5)]
        return [("IceShelf", [ice], "ice_blue"),
                ("IceSpires", spires, "crystal_cyan"),
                ("FrozenMachinery", machine, "steel_dark")]

    if biome == "MyceliumReach":
        marsh = V.add_heightfield("marsh", 40, 40, 16, 16,
                                  lambda u, v: math.sin(u * 6.0) * math.cos(v * 6.0) * 1.4)
        caps = []
        for i in range(6):
            stem_h = rng.uniform(5, 14)
            caps.append(V.add_cone("stem_%d" % i, radius_bottom=1.0,
                                   radius_top=0.7, height=stem_h, segments=10,
                                   loc=(rng.uniform(-12, 12), rng.uniform(-12, 12),
                                        stem_h / 2)))
            cap = V.add_sphere("cap_%d" % i, radius=rng.uniform(3.5, 6.5),
                               segments=16, rings=8,
                               loc=(0, 0, 0))
            cap.scale = (1, 1, 0.4)
            V.apply_transforms(cap)
            cap.location = caps[-1].location.copy()
            cap.location.z = stem_h
            V.apply_transforms(cap)
            caps.append(cap)
        bridges = [V.add_box("bridge_%d" % i, size=(rng.uniform(8, 16), 2.2, 0.5),
                             loc=(rng.uniform(-8, 8), rng.uniform(-8, 8),
                                  rng.uniform(4, 10)),
                             rot=(0, rng.uniform(-8, 8), rng.uniform(0, 180)))
                   for i in range(5)]
        return [("Marshland", [marsh], "fungal_violet"),
                ("MushroomPlatforms", caps, "fungal_violet"),
                ("OrganicBridges", bridges, "wood_warm")]

    if biome == "SkyharborGraveyard":
        plate = V.add_heightfield("plate", 40, 40, 14, 14,
                                  lambda u, v: math.sin(u * 3.4) * 3.4 + 4.0)
        islands = []
        for i in range(5):
            isle = V.add_icosphere("isle_%d" % i, radius=rng.uniform(5, 11),
                                   subdivisions=2,
                                   loc=(rng.uniform(-14, 14), rng.uniform(-14, 14),
                                        rng.uniform(6, 26)))
            isle.scale = (1.2, 1.2, 0.5)
            V.apply_transforms(isle)
            islands.append(isle)
        wrecks = []
        for i in range(4):
            wrecks.append(V.add_cone("wreck_%d" % i, radius_bottom=2.4,
                                     radius_top=0.9, height=rng.uniform(14, 24),
                                     segments=10,
                                     loc=(rng.uniform(-12, 12),
                                          rng.uniform(-12, 12),
                                          rng.uniform(8, 20)),
                                     rot=(rng.uniform(50, 110), 0,
                                          rng.uniform(0, 180))))
            wrecks.append(V.add_box("pier_%d" % i, size=(rng.uniform(10, 20), 3, 0.6),
                                    loc=(rng.uniform(-10, 10), rng.uniform(-10, 10),
                                         rng.uniform(6, 18)),
                                    rot=(0, rng.uniform(-6, 6), rng.uniform(0, 180))))
        return [("SkyPlate", [plate], "stone_grey"),
                ("FloatingIslands", islands, "stone_grey"),
                ("WreckedPiers", wrecks, "wood_warm")]

    if biome == "ObsidianSteppes":
        plain = V.add_heightfield("plain", 40, 40, 14, 14,
                                  lambda u, v: math.sin(u * 2.2) * 1.1
                                  + math.cos(v * 2.6) * 0.9)
        rocks = [V.add_crystal("obsidian_%d" % i, radius=rng.uniform(1.6, 4.0),
                               height=rng.uniform(6, 16), sides=5,
                               loc=(rng.uniform(-12, 12), rng.uniform(-12, 12), 0),
                               rot=(rng.uniform(-18, 18), rng.uniform(-18, 18), 0))
                 for i in range(9)]
        tower = [V.add_cylinder("tower", radius=3.4, height=16, segments=10,
                                loc=(0, 0, 8)),
                 V.add_cylinder("crown", radius=4.4, height=2.0, segments=10,
                                loc=(0, 0, 16.6)),
                 V.add_box("door", size=(2.2, 1.0, 3.4), loc=(0, -3.2, 1.7))]
        return [("VolcanicPlain", [plain], "obsidian"),
                ("ObsidianRocks", rocks, "obsidian"),
                ("Watchtower", tower, "stone_dark")]

    # CinderLagoon
    shelf = V.add_heightfield("shelf", 40, 40, 16, 16,
                              lambda u, v: math.sin(u * 3.6) * 1.8
                              + math.cos(v * 3.0) * 1.4)
    cliffs = [V.add_box("cliff_%d" % i,
                        size=(rng.uniform(6, 14), rng.uniform(6, 14),
                              rng.uniform(8, 18)),
                        loc=(rng.uniform(-12, 12), rng.uniform(-12, 12),
                             rng.uniform(3, 8)),
                        rot=(0, rng.uniform(-8, 8), rng.uniform(0, 90)))
              for i in range(6)]
    outpost = [V.add_box("hut_%d" % i, size=(5, 5, 3.4),
                         loc=(rng.uniform(-10, 10), rng.uniform(-10, 10), 1.7),
                         rot=(0, 0, rng.uniform(0, 90)))
               for i in range(4)]
    outpost.append(V.add_box("walkway", size=(22, 2.4, 0.5), loc=(0, 0, 3.6)))
    return [("LagoonShelf", [shelf], "water_teal"),
            ("SeaCliffs", cliffs, "stone_dark"),
            ("SmugglerOutpost", outpost, "wood_warm")]


# --------------------------------------------------------------------------
# POI blockouts
# --------------------------------------------------------------------------


def poi_clockspire(rng):
    """Proof-of-concept landmark: 500m spire, plaza, clockwork, loot decks."""
    structure, glow, trim = [], [], []

    # plaza: tiered circular platform
    for i, (r, h, z) in enumerate([(120, 3.0, 1.5), (86, 3.0, 4.5),
                                   (54, 3.0, 7.5)]):
        structure.append(V.add_cylinder("plaza_%d" % i, radius=r, height=h,
                                        segments=32, loc=(0, 0, z)))
    # clockwork rings embedded in the plaza floor
    for i, r in enumerate((104, 72, 44)):
        trim.append(V.add_torus("clock_ring_%d" % i, major_radius=r,
                                minor_radius=1.6, major_segments=48,
                                minor_segments=8, loc=(0, 0, 3.2 + i * 3.0)))
    for i in range(12):
        a = math.radians(i * 30)
        trim.append(V.add_box("clock_tooth_%d" % i, size=(9, 3.0, 1.2),
                              loc=(math.cos(a) * 96, math.sin(a) * 96, 3.6),
                              rot=(0, 0, math.degrees(a))))
    # gear housings around the rim
    for i in range(6):
        a = math.radians(i * 60 + 30)
        trim.append(V.add_cylinder("gear_%d" % i, radius=11, height=2.6,
                                   segments=18,
                                   loc=(math.cos(a) * 112, math.sin(a) * 112, 4.4)))

    # spire: stacked shattered shards, 500m total
    total_h = 500.0
    segments = 7
    z = 9.0
    for i in range(segments):
        frac = i / (segments - 1)
        seg_h = total_h / segments * (1.0 - frac * 0.22)
        radius = 34.0 * (1.0 - frac * 0.80) + 4.0
        shard = V.add_crystal("spire_%d" % i, radius=radius, height=seg_h,
                              sides=6,
                              loc=(rng.uniform(-6, 6) * frac,
                                   rng.uniform(-6, 6) * frac, z + seg_h / 2),
                              rot=(rng.uniform(-4, 4), rng.uniform(-4, 4),
                                   rng.uniform(0, 60)))
        structure.append(shard)
        z += seg_h * 0.93

    # orbiting broken shards - the "shattered" read
    for i in range(9):
        a = rng.uniform(0, math.tau)
        r = rng.uniform(45, 130)
        glow.append(V.add_crystal("frag_%d" % i, radius=rng.uniform(3, 9),
                                  height=rng.uniform(18, 52), sides=6,
                                  loc=(math.cos(a) * r, math.sin(a) * r,
                                       rng.uniform(60, 300)),
                                  rot=(rng.uniform(-50, 50), rng.uniform(-50, 50),
                                       rng.uniform(0, 180))))

    # multi-level loot decks inside the base shards
    for level in range(4):
        lz = 14.0 + level * 13.0
        structure.append(V.add_cylinder("deck_%d" % level, radius=30 - level * 4,
                                        height=1.2, segments=24, loc=(0, 0, lz)))
        for i in range(4):
            a = math.radians(i * 90 + level * 45)
            structure.append(
                V.add_box("ramp_%d_%d" % (level, i), size=(20, 5, 0.9),
                          loc=(math.cos(a) * 34, math.sin(a) * 34, lz - 6.0),
                          rot=(0, -22, math.degrees(a)))
            )
    glow.append(V.add_crystal("core_heart", radius=13, height=54, sides=6,
                              loc=(0, 0, 40)))
    return structure, trim, glow


def poi_leviathan_docks(rng):
    structure, trim, glow = [], [], []
    structure.append(V.add_box("quay", size=(200, 90, 4), loc=(0, 0, 2)))
    for i in range(4):
        x = -70 + i * 46
        # derelict hulls
        hull = V.add_cone("ship_%d" % i, radius_bottom=11, radius_top=4,
                          height=rng.uniform(58, 84), segments=12,
                          loc=(x, 62 + rng.uniform(-8, 8), 8),
                          rot=(78 + rng.uniform(-8, 8), 0, rng.uniform(-14, 14)))
        structure.append(hull)
        trim.append(V.add_cylinder("mast_%d" % i, radius=1.1,
                                   height=rng.uniform(24, 40), segments=8,
                                   loc=(x, 62, 26), rot=(rng.uniform(-16, 16), 0, 0)))
        trim.append(V.add_box("nest_%d" % i, size=(5, 5, 3),
                              loc=(x, 62, 44)))
    for i in range(6):
        structure.append(V.add_box("warehouse_%d" % i, size=(30, 22, 14),
                                   loc=(-80 + i * 32, -28, 11)))
    for i in range(14):
        structure.append(V.add_box("container_%d" % i, size=(12, 5, 5),
                                   loc=(rng.uniform(-90, 90), rng.uniform(-8, 30),
                                        rng.uniform(6.5, 16.5)),
                                   rot=(0, 0, rng.uniform(-8, 8))))
    for i in range(3):
        cx = -60 + i * 60
        trim.append(V.add_box("crane_mast_%d" % i, size=(4, 4, 40),
                              loc=(cx, 20, 24)))
        trim.append(V.add_box("crane_jib_%d" % i, size=(52, 3, 3),
                              loc=(cx + 16, 20, 43), rot=(0, -8, 0)))
    glow.append(V.add_crystal("dock_beacon", radius=2.4, height=10, sides=6,
                              loc=(0, 0, 22)))
    return structure, trim, glow


def poi_starwell_observatory(rng):
    structure, trim, glow = [], [], []
    structure.append(V.add_cylinder("base", radius=34, height=10, segments=24,
                                    loc=(0, 0, 5)))
    structure.append(V.add_cylinder("drum", radius=24, height=18, segments=20,
                                    loc=(0, 0, 19)))
    dome = V.add_sphere("dome", radius=24, segments=24, rings=12, loc=(0, 0, 28))
    dome.scale = (1, 1, 0.62)
    V.apply_transforms(dome)
    structure.append(dome)
    trim.append(V.add_box("dome_slit", size=(6, 50, 20), loc=(0, 0, 34)))
    for i in range(3):
        a = math.radians(i * 120)
        structure.append(V.add_cylinder("platform_%d" % i, radius=9, height=1.6,
                                        segments=16,
                                        loc=(math.cos(a) * 40, math.sin(a) * 40,
                                             12 + i * 3)))
        trim.append(V.add_cylinder("scope_%d" % i, radius=2.2, height=16,
                                   segments=10,
                                   loc=(math.cos(a) * 40, math.sin(a) * 40, 20),
                                   rot=(38, 0, math.degrees(a))))
    structure.append(V.add_box("cave_mouth", size=(16, 12, 11),
                               loc=(0, -40, 5.5)))
    glow.append(V.add_crystal("lens", radius=4.2, height=13, sides=6,
                              loc=(0, 0, 40)))
    return structure, trim, glow


def poi_glassworks_bazaar(rng):
    structure, trim, glow = [], [], []
    structure.append(V.add_cylinder("plaza", radius=44, height=2.4, segments=28,
                                    loc=(0, 0, 1.2)))
    for i in range(11):
        a = math.radians(i * 32.7)
        r = rng.uniform(56, 96)
        floors = rng.randint(2, 4)
        for f in range(floors):
            structure.append(V.add_box("shop_%d_%d" % (i, f),
                                       size=(rng.uniform(14, 22),
                                             rng.uniform(14, 22), 8),
                                       loc=(math.cos(a) * r, math.sin(a) * r,
                                            4 + f * 8),
                                       rot=(0, 0, math.degrees(a))))
    for i in range(9):
        a = math.radians(i * 40)
        trim.append(V.add_box("stall_%d" % i, size=(9, 9, 4),
                              loc=(math.cos(a) * 34, math.sin(a) * 34, 4.4),
                              rot=(0, 0, math.degrees(a))))
        glow.append(V.add_crystal("stall_crystal_%d" % i, radius=1.3,
                                  height=6, sides=6,
                                  loc=(math.cos(a) * 34, math.sin(a) * 34, 9)))
    trim.append(V.add_cylinder("fountain", radius=9, height=3.4, segments=18,
                               loc=(0, 0, 3.4)))
    glow.append(V.add_crystal("fountain_core", radius=2.6, height=14, sides=6,
                              loc=(0, 0, 11)))
    return structure, trim, glow


def poi_drift_citadel(rng):
    structure, trim, glow = [], [], []
    main = V.add_icosphere("island", radius=90, subdivisions=2, loc=(0, 0, -34))
    main.scale = (1.25, 1.15, 0.42)
    V.apply_transforms(main)
    structure.append(main)
    structure.append(V.add_box("keep", size=(60, 46, 34), loc=(0, 0, 17)))
    for i in range(4):
        a = math.radians(i * 90 + 45)
        structure.append(V.add_cylinder("tower_%d" % i, radius=11, height=52,
                                        segments=14,
                                        loc=(math.cos(a) * 48, math.sin(a) * 48,
                                             26)))
        trim.append(V.add_cylinder("crown_%d" % i, radius=13.5, height=4,
                                   segments=14,
                                   loc=(math.cos(a) * 48, math.sin(a) * 48, 54)))
    for i in range(4):
        a = math.radians(i * 90)
        trim.append(V.add_box("wall_%d" % i, size=(96, 4, 12),
                              loc=(math.cos(a) * 50, math.sin(a) * 50, 6),
                              rot=(0, 0, math.degrees(a) + 90)))
    for i in range(3):
        a = math.radians(i * 120 + 30)
        sub = V.add_icosphere("sub_%d" % i, radius=rng.uniform(20, 32),
                              subdivisions=1,
                              loc=(math.cos(a) * 150, math.sin(a) * 150,
                                   rng.uniform(-26, 6)))
        sub.scale = (1.2, 1.2, 0.42)
        V.apply_transforms(sub)
        structure.append(sub)
        trim.append(V.add_box("bridge_%d" % i, size=(80, 6, 1.6),
                              loc=(math.cos(a) * 92, math.sin(a) * 92, 2),
                              rot=(0, 0, math.degrees(a))))
    glow.append(V.add_crystal("citadel_core", radius=6, height=26, sides=6,
                              loc=(0, 0, 44)))
    return structure, trim, glow


def poi_sunken_chorus(rng):
    structure, trim, glow = [], [], []
    structure.append(V.add_box("nave", size=(96, 40, 26), loc=(0, 0, 4),
                               rot=(6, 0, 0)))
    for i in range(2):
        structure.append(V.add_box("aisle_%d" % i, size=(96, 14, 16),
                                   loc=(0, -34 + i * 68, 0), rot=(6, 0, 0)))
    for i in range(3):
        spire_h = rng.uniform(34, 58)
        structure.append(V.add_cone("spire_%d" % i, radius_bottom=8,
                                    radius_top=1.6, height=spire_h, segments=10,
                                    loc=(-34 + i * 34, 0, 16 + spire_h / 2),
                                    rot=(rng.uniform(-12, 12),
                                         rng.uniform(-12, 12), 0)))
    for i in range(10):
        trim.append(V.add_cylinder("column_%d" % i, radius=2.4, height=22,
                                   segments=10,
                                   loc=(-42 + i * 9.6, rng.choice([-14, 14]), 3)))
    for i in range(6):
        a = math.radians(i * 60)
        glow.append(V.add_crystal("choir_%d" % i, radius=1.8, height=9, sides=6,
                                  loc=(math.cos(a) * 22, math.sin(a) * 22, 14)))
    return structure, trim, glow


def poi_reactor_nine(rng):
    structure, trim, glow = [], [], []
    structure.append(V.add_box("slab", size=(150, 120, 3), loc=(0, 0, 1.5)))
    for i in range(2):
        tower = V.add_cone("cooling_%d" % i, radius_bottom=26, radius_top=17,
                           height=64, segments=20,
                           loc=(-40 + i * 80, 34, 35))
        structure.append(tower)
        trim.append(V.add_torus("rim_%d" % i, major_radius=17, minor_radius=1.8,
                                major_segments=20, minor_segments=6,
                                loc=(-40 + i * 80, 34, 67)))
    structure.append(V.add_box("containment", size=(56, 44, 30),
                               loc=(0, -34, 15)))
    structure.append(V.add_box("control", size=(26, 20, 42), loc=(58, -10, 21)))
    for i in range(8):
        trim.append(V.add_cylinder("pipe_%d" % i, radius=1.7,
                                   height=rng.uniform(30, 70), segments=8,
                                   loc=(rng.uniform(-60, 60), rng.uniform(-40, 20),
                                        rng.uniform(6, 22)),
                                   rot=(90, 0, rng.uniform(0, 180))))
    for i in range(4):
        a = math.radians(i * 90)
        glow.append(V.add_crystal("core_%d" % i, radius=3.4, height=16, sides=6,
                                  loc=(math.cos(a) * 16, -34 + math.sin(a) * 16,
                                       34)))
    return structure, trim, glow


def poi_whisper_gardens(rng):
    structure, trim, glow = [], [], []
    for i in range(7):
        a = math.radians(i * 51.4)
        r = rng.uniform(24, 68)
        stem_h = rng.uniform(14, 34)
        cx, cy = math.cos(a) * r, math.sin(a) * r
        structure.append(V.add_cone("stem_%d" % i, radius_bottom=3.4,
                                    radius_top=2.4, height=stem_h, segments=10,
                                    loc=(cx, cy, stem_h / 2)))
        cap = V.add_cylinder("terrace_%d" % i, radius=rng.uniform(12, 22),
                             height=2.2, segments=20, loc=(cx, cy, stem_h))
        structure.append(cap)
        trim.append(V.add_torus("rail_%d" % i, major_radius=cap.dimensions.x / 2,
                                minor_radius=0.5, major_segments=22,
                                minor_segments=5, loc=(cx, cy, stem_h + 2.0)))
        glow.append(V.add_sphere("spore_%d" % i, radius=rng.uniform(2, 4),
                                 segments=12, rings=8,
                                 loc=(cx, cy, stem_h + 7)))
    for i in range(6):
        trim.append(V.add_box("walkway_%d" % i, size=(rng.uniform(28, 52), 3, 0.7),
                              loc=(rng.uniform(-30, 30), rng.uniform(-30, 30),
                                   rng.uniform(14, 30)),
                              rot=(0, rng.uniform(-9, 9), rng.uniform(0, 180))))
    return structure, trim, glow


def poi_shattered_causeway(rng):
    structure, trim, glow = [], [], []
    span = 420.0
    sections = 7
    for i in range(sections):
        x = -span / 2 + span * (i + 0.5) / sections
        if i in (2, 5):        # collapsed spans - the traversal puzzle
            continue
        structure.append(V.add_box("deck_%d" % i, size=(span / sections - 6, 26, 4),
                                   loc=(x, 0, 26)))
        for sign in (-1, 1):
            trim.append(V.add_torus("arch_%d_%d" % (i, sign), major_radius=24,
                                    minor_radius=2.6, major_segments=18,
                                    minor_segments=6,
                                    loc=(x, sign * 12, 24), rot=(90, 0, 0)))
        structure.append(V.add_box("pier_%d" % i, size=(12, 20, 26),
                                   loc=(x, 0, 12)))
    # midpoint shrine
    structure.append(V.add_cylinder("shrine_base", radius=20, height=5,
                                    segments=20, loc=(0, 0, 30.5)))
    for i in range(6):
        a = math.radians(i * 60)
        trim.append(V.add_cylinder("shrine_col_%d" % i, radius=1.6, height=12,
                                   segments=8,
                                   loc=(math.cos(a) * 14, math.sin(a) * 14, 39)))
    glow.append(V.add_crystal("shrine_core", radius=3.4, height=17, sides=6,
                              loc=(0, 0, 42)))
    return structure, trim, glow


def poi_vault_of_echoes(rng):
    structure, trim, glow = [], [], []
    vault = V.add_box("vault", size=(110, 80, 54), loc=(0, 0, 8),
                      rot=(14, 0, 8))
    structure.append(vault)
    structure.append(V.add_box("courtyard", size=(76, 56, 2.6), loc=(0, -66, 1.3)))
    for i in range(6):
        x = -30 + i * 12
        trim.append(V.add_box("statue_%d" % i, size=(5, 5, 15),
                              loc=(x, -66 + (12 if i % 2 else -12), 9)))
    structure.append(V.add_box("entrance", size=(24, 18, 20), loc=(0, -40, 9),
                               rot=(6, 0, 0)))
    for i in range(3):
        structure.append(V.add_box("chamber_%d" % i, size=(26, 22, 16),
                                   loc=(-30 + i * 30, 6, 14), rot=(10, 0, 4)))
    glow.append(V.add_crystal("vault_core", radius=4.4, height=20, sides=6,
                              loc=(0, 0, 34)))
    return structure, trim, glow


def poi_highwake_station(rng):
    structure, trim, glow = [], [], []
    isle = V.add_icosphere("peak", radius=64, subdivisions=2, loc=(0, 0, -24))
    isle.scale = (1.2, 1.1, 0.46)
    V.apply_transforms(isle)
    structure.append(isle)
    structure.append(V.add_box("hangar", size=(78, 44, 26), loc=(0, 0, 13)))
    structure.append(V.add_box("hangar_b", size=(44, 34, 20), loc=(-52, 18, 10)))
    structure.append(V.add_cylinder("control", radius=10, height=44,
                                    segments=14, loc=(40, -20, 22)))
    trim.append(V.add_cylinder("control_cab", radius=14, height=7, segments=14,
                               loc=(40, -20, 47)))
    for i in range(4):
        a = math.radians(i * 90 + 45)
        trim.append(V.add_cylinder("fuel_%d" % i, radius=7.5, height=30,
                                   segments=14,
                                   loc=(math.cos(a) * 56, math.sin(a) * 56, 15)))
    for i in range(3):
        a = math.radians(i * 120)
        trim.append(V.add_box("dock_arm_%d" % i, size=(66, 5, 3),
                              loc=(math.cos(a) * 52, math.sin(a) * 52, 30),
                              rot=(0, 6, math.degrees(a))))
        glow.append(V.add_crystal("zip_anchor_%d" % i, radius=1.6, height=8,
                                  sides=6,
                                  loc=(math.cos(a) * 84, math.sin(a) * 84, 32)))
    return structure, trim, glow


def poi_bloomfield_terrace(rng):
    structure, trim, glow = [], [], []
    for level in range(5):
        z = level * 12.0
        depth = 130 - level * 18
        structure.append(V.add_box("terrace_%d" % level, size=(190, depth, 3),
                                   loc=(0, level * 9, z + 1.5)))
        for i in range(4 - (level // 2)):
            structure.append(V.add_box("house_%d_%d" % (level, i),
                                       size=(rng.uniform(18, 26),
                                             rng.uniform(16, 22),
                                             rng.uniform(8, 13)),
                                       loc=(-70 + i * 46 + rng.uniform(-8, 8),
                                            level * 9 + rng.uniform(-14, 14),
                                            z + 7),
                                       rot=(0, 0, rng.uniform(-8, 8))))
        trim.append(V.add_box("stair_%d" % level, size=(10, 18, 12),
                              loc=(rng.uniform(-70, 70), level * 9 - depth / 2,
                                   z + 6), rot=(0, 0, 0)))
    for i in range(3):
        trim.append(V.add_cylinder("pool_%d" % i, radius=8, height=1.6,
                                   segments=16,
                                   loc=(rng.uniform(-70, 70), rng.uniform(0, 40),
                                        rng.uniform(12, 50))))
    structure.append(V.add_box("cave_mouth", size=(20, 14, 13), loc=(-84, -50, 6)))
    glow.append(V.add_crystal("terrace_lamp", radius=2.0, height=9, sides=6,
                              loc=(0, 0, 62)))
    return structure, trim, glow


POI_BUILDERS = {
    "TheClockspire": (poi_clockspire, "stone_grey", "brass", "crystal_cyan"),
    "LeviathanDocks": (poi_leviathan_docks, "wood_warm", "rust", "crystal_amber"),
    "StarwellObservatory": (poi_starwell_observatory, "ice_blue", "steel_light",
                            "crystal_cyan"),
    "GlassworksBazaar": (poi_glassworks_bazaar, "sand_gold", "brass",
                         "crystal_amber"),
    "DriftCitadel": (poi_drift_citadel, "stone_grey", "wood_warm",
                     "crystal_violet"),
    "SunkenChorus": (poi_sunken_chorus, "stone_grey", "water_teal",
                     "crystal_cyan"),
    "ReactorNine": (poi_reactor_nine, "steel_dark", "rust", "crystal_amber"),
    "WhisperGardens": (poi_whisper_gardens, "fungal_violet", "wood_warm",
                       "crystal_lime"),
    "TheShatteredCauseway": (poi_shattered_causeway, "stone_grey", "stone_dark",
                             "crystal_cyan"),
    "VaultOfEchoes": (poi_vault_of_echoes, "brass", "stone_dark",
                      "crystal_lime"),
    "HighwakeStation": (poi_highwake_station, "stone_grey", "rust",
                        "crystal_amber"),
    "BloomfieldTerrace": (poi_bloomfield_terrace, "stone_grey", "wood_warm",
                          "crystal_rose"),
}


# --------------------------------------------------------------------------
# build
# --------------------------------------------------------------------------


def build(out_root, manifest):
    map_dir = os.path.join(out_root, "Map")

    print("\n=== MAP: LANDSCAPE HEIGHTMAP + WEIGHTMAPS ===")
    V.reset_scene()
    height, weights, _dist = build_height_field()
    land_dir = os.path.join(map_dir, "Landscape")
    _save_png(height, os.path.join(land_dir, "SunderedMeridian_Height.png"),
              "height", depth=16)
    print("  [landscape] heightmap %dx%d 16-bit" % (HEIGHTMAP_RES, HEIGHTMAP_RES))
    for name, w in weights.items():
        _save_png(w, os.path.join(land_dir, "Weightmap_%s.png" % name),
                  "w_%s" % name, depth=8)
    print("  [landscape] %d biome weightmaps 8-bit" % len(weights))

    # ---- base mesh ----
    print("\n=== MAP: BASE MESH ===")
    V.reset_scene()
    V.set_detail(1.0)
    res = 200
    small, _sw, _sd = build_height_field(res + 1)
    terrain_mat = V.make_material("MI_Map_Terrain", P["stone_grey"],
                                  roughness=0.85)

    def height_fn(u, v):
        ix = min(res, int(u * res))
        iy = min(res, int((1.0 - v) * res))
        return float(small[iy, ix]) * MAX_HEIGHT

    base = V.add_heightfield("SunderedMeridian_BaseMesh", MAP_SIZE, MAP_SIZE,
                             res, res, height_fn)
    V.assign_material(base, terrain_mat)
    V.finalize_asset(
        base, "SunderedMeridian_BaseMesh", map_dir, manifest,
        category="Map/Base", biome="all",
        lod_ratios=(0.35, 0.12), collision="none", texture_res=2048,
        origin_to_base=False,
        notes="4km x 4km playable surface, %dm vertical range. Reference/"
              "blockout mesh - ship the Landscape heightmap for production."
              % int(MAX_HEIGHT),
    )

    # ---- biome modules ----
    print("\n=== MAP: BIOME MODULES (8 biomes x 3) ===")
    for biome, _angle, desc, col_key in BIOMES:
        for mod_name, parts, mat_key in biome_modules(biome,
                                                      random.Random(SEED)):
            V.reset_scene()
            V.set_detail(1.0)
            mat = V.make_material("MI_Biome_%s_%s" % (biome, mod_name),
                                  P[mat_key], roughness=0.72)
            # rebuild inside the fresh scene
            rebuilt = [m for m in biome_modules(biome, random.Random(SEED))
                       if m[0] == mod_name][0][1]
            name = "SM_Biome_%s_%s" % (biome, mod_name)
            # Per-part hulls keep gaps between rocks, mushroom stems and pier
            # legs traversable instead of hulling the cluster into one blob.
            hulls = V.make_ucx_hulls_from_parts(rebuilt, name,
                                                decimate_to=0.35, min_size=0.5)
            obj = V.join(rebuilt, name)
            V.assign_material(obj, mat)
            V.finalize_asset(
                obj, name, os.path.join(map_dir, "Biomes"), manifest,
                category="Map/Biome", biome=biome,
                lod_ratios=(0.45, 0.20), collision="precomputed",
                collision_parts=hulls, texture_res=2048,
                origin_to_base=False,
                notes="%s - %s module." % (desc, mod_name),
            )

    # ---- POIs ----
    print("\n=== MAP: POIs (12) ===")
    for poi_name, biome, angle, radius, foot in POIS:
        builder, s_key, t_key, g_key = POI_BUILDERS[poi_name]
        V.reset_scene()
        V.set_detail(1.0)
        s_mat = V.make_material("MI_POI_%s_Structure" % poi_name, P[s_key],
                                roughness=0.74)
        t_mat = V.make_material("MI_POI_%s_Trim" % poi_name, P[t_key],
                                roughness=0.5, metallic=0.5)
        g_mat = V.make_material("MI_POI_%s_Glow" % poi_name, P[g_key],
                                roughness=0.14, emissive=P[g_key],
                                emissive_strength=6.0)

        structure, trim, glow = builder(random.Random(SEED))

        # Collision comes from the solid structure and trim parts only, hulled
        # individually before the join. Purely decorative glow geometry
        # (orbiting shards, spore clouds) is deliberately left non-colliding.
        name = "SM_POI_%s" % poi_name
        hulls = V.make_ucx_hulls_from_parts(structure + trim, name,
                                            decimate_to=0.35, min_size=1.0)

        groups = []
        for parts, mat, gname in ((structure, s_mat, "structure"),
                                  (trim, t_mat, "trim"), (glow, g_mat, "glow")):
            if parts:
                g = V.join(parts, gname)
                V.assign_material(g, mat)
                groups.append(g)
        obj = V.join(groups, name)
        V.finalize_asset(
            obj, name, os.path.join(map_dir, "POIs"), manifest,
            category="Map/POI", biome=biome,
            lod_ratios=(0.4, 0.18), collision="precomputed",
            collision_parts=hulls, texture_res=2048,
            origin_to_base=False,
            notes="POI blockout. World position (%.0f, %.0f), footprint radius "
                  "%dm." % (math.cos(math.radians(angle)) * radius,
                            math.sin(math.radians(angle)) * radius, foot),
        )

    # ---- layout document ----
    layout = {
        "map": "The Sundered Meridian",
        "playable_area_m": [MAP_SIZE, MAP_SIZE],
        "vertical_range_m": MAX_HEIGHT,
        "north_axis": "+Y",
        "landscape": {
            "heightmap": "Map/Landscape/SunderedMeridian_Height.png",
            "resolution": [HEIGHTMAP_RES, HEIGHTMAP_RES],
            "bit_depth": 16,
            "import_scale_xy": round(MAP_SIZE / (HEIGHTMAP_RES - 1) * 100, 3),
            "import_scale_z": round(MAX_HEIGHT * 100 / 512.0, 3),
            "note": "UE Landscape Z scale assumes the default 512m range at "
                    "scale 100. Weightmaps map 1:1 to the 8 biome layers.",
        },
        "biomes": [
            {
                "name": n,
                "sector_centre_deg": a,
                "sector_width_deg": 45,
                "description": d,
                "weightmap": "Map/Landscape/Weightmap_%s.png" % n,
            }
            for n, a, d, _c in BIOMES
        ],
        "pois": [
            {
                "name": n,
                "biome": b,
                "world_xy_m": [round(math.cos(math.radians(a)) * r, 1),
                               round(math.sin(math.radians(a)) * r, 1)],
                "bearing_deg": a,
                "distance_from_core_m": r,
                "footprint_radius_m": f,
                "mesh": "Map/POIs/SM_POI_%s.fbx" % n,
            }
            for n, b, a, r, f in POIS
        ],
    }
    os.makedirs(map_dir, exist_ok=True)
    with open(os.path.join(map_dir, "MapLayout.json"), "w",
              encoding="utf-8") as fh:
        json.dump(layout, fh, indent=2)
    print("  [layout] MapLayout.json written")


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    m = V.Manifest()
    m.merge_csv(os.path.join(root, "Documentation", "AssetManifest.csv"))
    build(root, m)
    m.write_csv(os.path.join(root, "Documentation", "AssetManifest.csv"))
