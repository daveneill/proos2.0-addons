"""ONE list for room pictures — Core serves it, nobody keeps a copy.
Run: python3 tests/room_photos_route_bench.py

B3 (22 Aug 2026). The same fact — which curated picture a room gets — lived
in three places: core/proos/roomart.py (the real one: it writes the picture
into the area at commit and serves Pro's style grid), the dashboard's own
ROOM_PHOTOS map (25 URLs that DISAGREED with Core's for the same kinds), and
Pro's offline _RA_LOCAL strip (9 copies). Same fault, same fix as the scene
list on 19 Aug: the list lives in roomart.py only, and Core serves it.

 1. roomart.catalog() rows mirror ROOM_KINDS exactly — same order, same
    keywords, same urls. Derived, not a fourth copy.
 2. GET /rooms/photos serves that catalog plus the DEFAULT photo, found by
    name (DEFAULT_PHOTO), never by position.
 3. every served row is complete: keywords, icon, url — the dashboard
    matches names against THIS list, so a hollow row is a silent dark tile.
"""
import io
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_rp_"))

import server as srv                                             # noqa: E402
from proos import roomart                                        # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# ── 1 · the catalog is ROOM_KINDS, derived, in order ────────────────────────
cat = roomart.catalog() if hasattr(roomart, "catalog") else None
check("roomart.catalog() exists", cat is not None)
check("one row per ROOM_KINDS entry, in order",
      [(tuple(c["keywords"]), c["icon"], c["url"]) for c in (cat or [])],
      [(tuple(keys), icon, url) for keys, icon, url in roomart.ROOM_KINDS])

# ── 2 · the route serves it ─────────────────────────────────────────────────
def get(path):
    h = object.__new__(srv.Handler)
    h.path = path
    h.headers = {}
    h.rfile = io.BytesIO(b"")
    resp = {}
    h._send = lambda code, obj=None, **k: resp.update(code=code, obj=obj)
    h._auth = lambda: True
    h._user = None
    h.do_GET()
    return resp


r = get("/rooms/photos")
check("GET /rooms/photos answers", r.get("code"), 200)
obj = r.get("obj") or {}
check("  ...the served catalog IS roomart's, not a copy",
      obj.get("catalog"), cat)
check("  ...the default rides along, found by NAME (DEFAULT_PHOTO)",
      obj.get("default"), roomart.DEFAULT_PHOTO)

# ── 3 · every row is whole ──────────────────────────────────────────────────
hollow = [c for c in (obj.get("catalog") or [])
          if not (c.get("url", "").startswith("http")
                  and isinstance(c.get("keywords"), list) and c["keywords"]
                  and all(isinstance(k, str) and k for k in c["keywords"])
                  and isinstance(c.get("icon"), str) and c["icon"])]
check("no hollow rows — keywords, icon and a real url on every one",
      hollow, [])

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
