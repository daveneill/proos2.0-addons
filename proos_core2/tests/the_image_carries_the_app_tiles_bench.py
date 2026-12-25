"""THE IMAGE CARRIES THE APP TILES AND THE BRAND LOOKUP (register 969k, 20 Oct 2026).

Dave, 20:52: "I'm missing all my app shortcuts tiles there is nothing in the toolbox … it's not syncing with brandfetch..
this need to be sorted and a part of the new image before commission". The tiles had lived only in the old box's
/data/appart_tiles and the Brandfetch key only in its add-on options, so a fresh box had neither. DRIVES proos/appart.py.
"""
import os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); CORE = os.path.dirname(HERE)
sys.path.insert(0, CORE)
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp()        # a brand-new box: nothing stored
from proos import appart as A
A._BUNDLED = os.path.join(CORE, "appart")
A._UPLOADED = os.path.join(os.environ["PROOS_DATA_DIR"], "appart_tiles")

passed = 0; failed = []
def check(name, cond):
    global passed
    if cond: passed += 1; print("  ok    " + name)
    else: failed.append(name); print("  FAIL  " + name)

lt = A.list_tiles()
tiles = lt.get("tiles", [])
check("A brand-new box already lists the shipped tiles (54 brought across from the old home unit)", len(tiles) >= 54)
for name in ("Netflix", "Disney+", "Prime Video", "Kayo", "Stan", "ABC iview", "7plus", "SBS On Demand", "YouTube", "Spotify", "Apple TV", "BINGE"):
    check("…%s has its tile with nothing stored on the box" % name, A.tile_path(name) is not None)
check("…HBO (taught on the old box) shows the HBO Max tile", (A.tile_path("HBO") or "").endswith("hbo_max.png"))
check("…an alias still finds its one tile (Paramount+ → paramount)", (A.tile_path("Paramount+") or "").endswith("paramount.png"))
check("The brand lookup works on a new box: the image carries the Protech fleet key", len(A.client_id("")) >= 10)
check("…and a box's own key still wins", A.client_id("  box-own-key  ") == "box-own-key")
check("Every shipped tile is listed in the zip (none left behind)",
      all(("appart/%s.png" % f[:-4]) in open(os.path.join(CORE, "zipfiles.txt")).read().split() for f in os.listdir(A._BUNDLED) if f.endswith(".png")))

print("\n%d passed, %d failed" % (passed, len(failed)))
sys.exit(1 if failed else 0)
