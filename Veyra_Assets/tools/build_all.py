"""Regenerates every Veyra asset from scratch into a clean manifest.

Usage (from the repo root):

  "<blender>/blender.exe" --background --factory-startup \
      --python Veyra_Assets/tools/build_all.py

Optional: pass category names after `--` to build a subset, e.g.
  ... --python .../build_all.py -- weapons props

The build is deterministic - every generator seeds from a fixed constant, so
the same Blender version produces byte-comparable geometry each run.
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import veyra_lib as V
import gen_weapons
import gen_building
import gen_characters
import gen_props
import gen_map
import gen_textures

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST_PATH = os.path.join(ROOT, "Documentation", "AssetManifest.csv")

STAGES = [
    ("characters", gen_characters.build, True),
    ("weapons", gen_weapons.build, True),
    ("building", gen_building.build, True),
    ("props", gen_props.build, True),
    ("map", gen_map.build, True),
    ("textures", gen_textures.build, False),   # takes no manifest
]


def main():
    argv = sys.argv
    selected = None
    if "--" in argv:
        wanted = [a.lower() for a in argv[argv.index("--") + 1:]]
        if wanted:
            selected = set(wanted)

    manifest = V.Manifest()
    if selected:
        # partial build: keep rows for the categories we are not rebuilding
        manifest.merge_csv(MANIFEST_PATH)

    started = time.time()
    for name, fn, takes_manifest in STAGES:
        if selected and name not in selected:
            continue
        stage_start = time.time()
        if takes_manifest:
            fn(ROOT, manifest)
        else:
            fn(ROOT)
        print("[stage] %-11s done in %.1fs" % (name, time.time() - stage_start))

    manifest.write_csv(MANIFEST_PATH)
    print("\n[build] %d assets in %.1fs"
          % (len(manifest.rows), time.time() - started))


if __name__ == "__main__":
    main()
