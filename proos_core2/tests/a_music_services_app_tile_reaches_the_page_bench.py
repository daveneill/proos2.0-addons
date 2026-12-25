"""A TILE DAVE MAKES FOR ANY MUSIC SERVICE REACHES THE BOX AND THE MUSIC PAGE — register 1834.
Run: python3 tests/a_music_services_app_tile_reaches_the_page_bench.py

Dave, 9 Dec 2026 21:11: "Just put it back to my app tiles and I will make my own to upload into Pro Connect just make sure it
syncs to ALL the services Sonos supports that if I create a app tile for it it will sync when needed".
The Music page is back on app tiles (1832). This bench CONFIRMS, by driving the product's own parts, the road a tile of his takes:
  Connect's library  →  the box's mirror (every tile in the library, not only ones asked for)  →  Core serves it by the
  service's own name  →  the Music page asks by that same name.
THE RULE: the tile's file name is the service's name as Sonos gives it, lower case, every run of other characters one underscore
("Sonos Radio" → sonos_radio). The page and Core work that name out by the SAME rule, for any service.
"""
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import tempfile  # noqa: E402
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_mst_")
from proos import appart as A, tilesync as TS  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  got " + repr(got)[:400])


DASH = open(os.path.join(HERE, "..", "..", "deploy", "dashboard.html"), encoding="utf-8").read()
js = re.search(r"function _appSlug\(a\)\{ return String\(a\|\|''\)\.toLowerCase\(\)\.replace\(/(.+?)/g,'_'\)\.replace\(/\^_\+\|_\+\$/g,''\); \}", DASH)
check("the page and Core work a tile's name out by the same rule", [bool(js), js and js.group(1)], [True, "[^a-z0-9]+"])
SRC = open(os.path.join(HERE, "..", "proos", "appart.py"), encoding="utf-8").read()
check("… Core's rule, as written", 'return re.sub(r"[^a-z0-9]+", "_", (name or "").lower()).strip("_")' in SRC)
# names as Sonos gives them — the six on his speakers, and others it lists, with the awkward shapes
NAMES = ["Sonos Radio", "myTuner Radio", "Triple M", "Spotify", "Apple Music", "Audible", "Pandora", "TuneIn", "TuneIn (New)", "SiriusXM",
         "Amazon Music", "YouTube Music", "Calm Radio", "Radio Paradise", "Qobuz", "TIDAL", "Deezer", "iHeartRadio", "BBC Sounds",
         "Plex", "SoundCloud", "Napster", "7digital", "ABC Australia", "Classical Archives", "Mixcloud", "radio.net", "NTS Radio", "KKBOX"]
PNG = open(os.path.join(HERE, "..", "appart", "netflix.png"), "rb").read()
sha = hashlib.sha256(PNG).hexdigest() if not hasattr(TS, "_sha") else TS._sha(PNG)
have_before = {n: bool(A.tile_path(n)) for n in NAMES}
new = [n for n in NAMES if not have_before[n]]
check("most of these have no tile today (so the test means something)", len(new) >= 15)
manifest = {"live": True, "tiles": {A.slug(n): sha for n in new}, "hidden": [], "origins": {}, "brands": {}, "removed": []}
asked = []


def get_bytes(p):
    asked.append(p)
    return PNG


r = TS.sync(get_json=lambda p: manifest, get_bytes=get_bytes)
check("the box copies EVERY tile in Connect's library — none had to be asked for by this home", sorted(r.get("fetched") or []), sorted(A.slug(n) for n in new))
missing = [n for n in NAMES if not A.tile_path(n)]
check("after that, every one of those services finds its tile by its own name", missing, [])
check("… and Core would serve it at the address the Music page asks for", [os.path.basename(A.tile_path(n) or "")[:-4] == A._aliases().get(A.slug(n), A.slug(n)) for n in new].count(False), 0)
asked[:] = []
check("unchanged tiles are not fetched again", [TS.sync(get_json=lambda p: manifest, get_bytes=get_bytes).get("fetched"), asked], [[], []])
m2 = dict(manifest, tiles=dict(manifest["tiles"], brand_new_service=sha))
check("a tile added to the library later arrives at the next check", TS.sync(get_json=lambda p: m2, get_bytes=get_bytes).get("fetched"), ["brand_new_service"])
check("… and a service of that name finds it", bool(A.tile_path("Brand New Service")))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_mst2_")
check("while Connect's library is not switched on for every box, nothing is copied — said plainly", TS.sync(get_json=lambda p: dict(manifest, live=False), get_bytes=get_bytes), {"live": False})
SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("the box checks Connect's library by itself, on a timer", "_r = _ts_boot.sync()" in SRV and "time.sleep(_ck_boot.POLICY_TTL_S)" in SRV)
blk = DASH[DASH.index("<!-- ══ REGISTER 1806"):DASH.index("<!-- ══ REGISTER 1658")]
ta = re.search(r"tileArt:function\(n\)\{[\s\S]*?\} \}\}\);", blk).group(0)
check("the Music page's service tile is the app tile, asked for by the service's name", "_appArt(n)" in ta and "_spmLogo" not in ta)
print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
