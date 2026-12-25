"""Brand tiles the card uses sit centred, at Apple's scale — run: python3 tests/brand_tiles_sit_centred_bench.py

Register 1090. Dave 30 Oct 14:26 on the Activities card: "the icons need to be centre vertically and Nvidia shield icon
too big". DRIVEN: Core's own appart.tile_path resolves the tiles exactly as it serves them, then their pixels are read (PIL) — the bright part of each tile is its logo — and checks the
Shield tile against Apple TV's (the reference tile the pack already had): the logo centred in the 600x360 tile, and no
bigger than Apple's logo by more than a little. Fails on 1.0.1215: the Shield logo filled 500 of 600 pixels, high.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", __import__("tempfile").mkdtemp(prefix="proos_tiles_"))
from proos import appart as A   # noqa: E402
A._BUNDLED = os.path.join(HERE, "..", "appart")   # the pack as it ships in the image, resolved by Core's own tile_path
PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s\n        wanted %r\n        got    %r" % (name, want, got))


def logo_box(path):
    im = Image.open(path).convert("RGB")
    return im.size, im.point(lambda v: 255 if v > 60 else 0).convert("L").getbbox()


check("Core serves a Shield tile from the pack", bool(A.tile_path("shield")), True)
check("Core folds the TV maker as the integration reports it (\"Samsung Electronics\") onto the samsung slug",
      A._aliases().get(A.slug("Samsung Electronics")), "samsung")
(aw, ah), a = logo_box(A.tile_path("apple_tv"))
(sw, sh), s = logo_box(A.tile_path("shield"))
check("the Shield tile is the pack's tile size (600x360)", (sw, sh), (600, 360))
cx, cy = (s[0] + s[2]) / 2, (s[1] + s[3]) / 2
check("the Shield logo is centred across (within 4 px)", abs(cx - sw / 2) <= 4, True)
check("the Shield logo is centred top to bottom (within 4 px) — Dave: \"centre vertically\"", abs(cy - sh / 2) <= 4, True)
check("the Shield logo is no wider than Apple TV's by more than 15%% (Apple %d px, Shield %d px)" % (a[2] - a[0], s[2] - s[0]),
      (s[2] - s[0]) <= 1.15 * (a[2] - a[0]), True)
check("…and no taller than Apple TV's (Apple %d px, Shield %d px)" % (a[3] - a[1], s[3] - s[1]), (s[3] - s[1]) <= (a[3] - a[1]), True)

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
