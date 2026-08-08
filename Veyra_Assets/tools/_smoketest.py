"""Verifies the veyra_lib primitives, UV/LOD/collision path and FBX export."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import veyra_lib as V

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "_smoketest")

V.reset_scene()
man = V.Manifest()

mat = V.make_material("MI_Test_Crystal", V.PALETTE["crystal_cyan"],
                      roughness=0.15, emissive=V.PALETTE["crystal_cyan"])

body = V.add_box("body", size=(1.0, 1.0, 0.4), loc=(0, 0, 0.2))
shard = V.add_crystal("shard", radius=0.3, height=1.4, sides=6, loc=(0, 0, 1.1))
asset = V.join([body, shard], "SM_SmokeTest")
V.assign_material(asset, mat)

V.finalize_asset(asset, "SM_SmokeTest", OUT, man, category="Test",
                 collision="hull", texture_res=1024, notes="smoke test")

man.write_csv(os.path.join(OUT, "manifest.csv"))

files = []
for root, _dirs, names in os.walk(OUT):
    for n in names:
        p = os.path.join(root, n)
        files.append("%s (%d bytes)" % (os.path.relpath(p, OUT), os.path.getsize(p)))
print("SMOKETEST_FILES:", sorted(files))
print("SMOKETEST_OK")
