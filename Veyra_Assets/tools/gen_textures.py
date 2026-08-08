"""Generates base PBR texture sets (brief section 7).

Scope note, stated plainly: these are procedurally generated BASE maps -
tinted stylized noise with surface breakup, correct channel packing and
correct colour spaces. They are a valid, consistent foundation for an artist
to overpaint. They are NOT hand-painted texture art, and the brief's
hand-painted requirement is only partially met by them. See SetupNotes.md.

Every set is emitted at the resolution the manifest records for the assets
that use it: 2048 for hero surfaces, 1024 for props, 512 for small items.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import veyra_lib as V

P = V.PALETTE
SEED = 20250808


def _tileable_noise(res, cells, rng):
    """Value noise that wraps at the edges, so materials tile seamlessly."""
    grid = rng.random((cells, cells))
    grid = np.pad(grid, ((0, 1), (0, 1)), mode="wrap")
    coords = np.linspace(0, cells, res, endpoint=False)
    i0 = np.floor(coords).astype(int)
    t = coords - i0
    t = t * t * (3 - 2 * t)
    ty, tx = t[:, None], t[None, :]
    y0, x0 = i0[:, None], i0[None, :]
    g00 = grid[y0, x0]
    g10 = grid[y0 + 1, x0]
    g01 = grid[y0, x0 + 1]
    g11 = grid[y0 + 1, x0 + 1]
    return (g00 * (1 - ty) * (1 - tx) + g10 * ty * (1 - tx)
            + g01 * (1 - ty) * tx + g11 * ty * tx)


def _fbm(res, octaves=5, base=4, seed=SEED):
    rng = np.random.default_rng(seed)
    total = np.zeros((res, res))
    amp, norm = 1.0, 0.0
    for o in range(octaves):
        total += amp * _tileable_noise(res, base * (2 ** o), rng)
        norm += amp
        amp *= 0.5
    return total / norm


def _save(array, path, name, greyscale, depth=8, colorspace="Non-Color"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if array.ndim == 2:
        h, w = array.shape
        rgb = np.repeat(array[:, :, None], 3, axis=2)
    else:
        h, w, _ = array.shape
        rgb = array
    img = bpy.data.images.new(name, width=w, height=h, alpha=False,
                              float_buffer=True)
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[:, :, :3] = np.flipud(rgb).astype(np.float32)
    img.pixels.foreach_set(rgba.ravel())
    settings = bpy.context.scene.render.image_settings
    settings.file_format = "PNG"
    settings.color_mode = "BW" if greyscale else "RGB"
    settings.color_depth = str(depth)
    img.colorspace_settings.name = colorspace
    img.save_render(path)
    bpy.data.images.remove(img)


def _normal_from_height(height, strength=2.0):
    """Sobel-style derivative to a tangent-space normal map."""
    gy, gx = np.gradient(height * strength)
    nz = np.ones_like(height)
    length = np.sqrt(gx ** 2 + gy ** 2 + nz ** 2)
    normal = np.stack([-gx / length, -gy / length, nz / length], axis=2)
    return normal * 0.5 + 0.5      # encode -1..1 into 0..1


# material family -> (palette key, roughness base, metallic, emissive, res)
FAMILIES = [
    ("Crystal_Amber", "crystal_amber", 0.16, 0.0, True, 2048),
    ("Crystal_Cyan", "crystal_cyan", 0.16, 0.0, True, 2048),
    ("Crystal_Violet", "crystal_violet", 0.16, 0.0, True, 2048),
    ("Crystal_Lime", "crystal_lime", 0.16, 0.0, True, 1024),
    ("Crystal_Rose", "crystal_rose", 0.16, 0.0, True, 1024),
    ("Metal_Brass", "brass", 0.38, 0.90, False, 2048),
    ("Metal_Copper", "copper", 0.42, 0.85, False, 1024),
    ("Metal_SteelDark", "steel_dark", 0.45, 0.88, False, 2048),
    ("Metal_Starsteel", "starsteel", 0.26, 0.95, False, 2048),
    ("Metal_Rust", "rust", 0.78, 0.35, False, 1024),
    ("Stone_Grey", "stone_grey", 0.86, 0.0, False, 2048),
    ("Stone_Dark", "stone_dark", 0.82, 0.0, False, 1024),
    ("Stone_Obsidian", "obsidian", 0.34, 0.10, False, 1024),
    ("Sand_Gold", "sand_gold", 0.80, 0.0, False, 2048),
    ("Wood_Warm", "wood_warm", 0.72, 0.0, False, 2048),
    ("Foliage", "foliage", 0.68, 0.0, False, 1024),
    ("Foliage_Deep", "foliage_deep", 0.70, 0.0, False, 1024),
    ("Ice_Blue", "ice_blue", 0.22, 0.0, False, 2048),
    ("Fungal_Violet", "fungal_violet", 0.60, 0.0, True, 1024),
    ("Water_Teal", "water_teal", 0.14, 0.0, False, 1024),
    ("Cloth_Navy", "cloth_navy", 0.74, 0.0, False, 2048),
    ("Cloth_Cream", "cloth_cream", 0.76, 0.0, False, 1024),
    ("Leather_Tan", "leather_tan", 0.66, 0.0, False, 2048),
    ("Accent_Gold", "accent_gold", 0.30, 0.92, False, 1024),
    ("Accent_White", "accent_white", 0.40, 0.05, False, 1024),
    ("Plate_Black", "black_plate", 0.48, 0.30, False, 2048),
]


def build(out_root):
    print("\n=== TEXTURES (%d material families) ===" % len(FAMILIES))
    tex_root = os.path.join(out_root, "Textures")

    for index, (name, key, rough, metal, emissive, res) in enumerate(FAMILIES):
        seed = SEED + index * 17
        base = _fbm(res, 5, 4, seed)
        detail = _fbm(res, 6, 16, seed + 3)
        height = base * 0.7 + detail * 0.3

        # albedo: palette colour with value breakup, kept high-saturation
        colour = np.array(P[key], dtype=np.float32)
        shade = 0.78 + 0.34 * height
        albedo = colour[None, None, :] * shade[:, :, None]
        albedo = np.clip(albedo, 0.0, 1.0)

        roughness = np.clip(rough + (detail - 0.5) * 0.28, 0.02, 1.0)
        metallic = np.clip(np.full((res, res), metal)
                           + (base - 0.5) * (0.18 if metal > 0 else 0.0),
                           0.0, 1.0)
        normal = _normal_from_height(height, strength=3.0)

        folder = os.path.join(tex_root, name)
        _save(albedo, os.path.join(folder, "T_%s_BC.png" % name),
              "bc", greyscale=False, colorspace="sRGB")
        _save(normal, os.path.join(folder, "T_%s_N.png" % name),
              "n", greyscale=False, colorspace="Non-Color")
        _save(roughness, os.path.join(folder, "T_%s_R.png" % name),
              "r", greyscale=True, colorspace="Non-Color")
        _save(metallic, os.path.join(folder, "T_%s_M.png" % name),
              "m", greyscale=True, colorspace="Non-Color")

        if emissive:
            # emissive mask rides the noise crests so glow reads as veins
            mask = np.clip((height - 0.52) * 3.4, 0.0, 1.0)
            _save(mask, os.path.join(folder, "T_%s_E.png" % name),
                  "e", greyscale=True, colorspace="Non-Color")

        # ORM packed map - one sample instead of three in the UE material
        orm = np.stack([np.ones((res, res)), roughness, metallic], axis=2)
        _save(orm, os.path.join(folder, "T_%s_ORM.png" % name),
              "orm", greyscale=False, colorspace="Non-Color")

        print("  [texture] %-18s %dx%d  %s" % (name, res, res,
                                               "BC/N/R/M/ORM"
                                               + ("/E" if emissive else "")))


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    build(root)
