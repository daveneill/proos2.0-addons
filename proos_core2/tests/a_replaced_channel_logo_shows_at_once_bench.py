"""A replaced channel logo shows at once — run: python3 tests/a_replaced_channel_logo_shows_at_once_bench.py

Register 1106. Dave 31 Oct 07:33: "when I update a logo it does not update on the dashboard even after a refresh and update
dashboards". READ: Core served every tile "public, max-age=300" — a device may keep it five minutes without asking, so a
replaced channel logo stayed old on the dashboard. DRIVEN: Core's own appart.cache_for / tile_etag / etag_matches — a
channel logo is asked about every time (no-cache) and answered "unchanged" (304) only while its bytes are the same; app
tiles keep their five-minute cache. WIRING (source read, named as such): the tile route uses them.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", __import__("tempfile").mkdtemp(prefix="proos_cl_"))
from proos import appart as A   # noqa: E402
PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s\n        wanted %r\n        got    %r" % (name, want, got))


check("a channel logo is asked about every time it is shown", getattr(A, "cache_for", lambda s: None)("channel_nine"), "no-cache")
check("an app tile keeps its five-minute cache", getattr(A, "cache_for", lambda s: None)("netflix"), "public, max-age=300")
old, new = b"\x89PNG old logo bytes" * 10, b"\x89PNG new logo bytes" * 10
e_old = getattr(A, "tile_etag", lambda d: "")(old)
check("the same logo is answered 'unchanged'", getattr(A, "etag_matches", lambda e, h: False)(e_old, e_old), True)
check("…also when a front end hands the tag back marked weak", getattr(A, "etag_matches", lambda e, h: False)(e_old, "W/" + e_old), True)
check("a replaced logo is NOT 'unchanged' — the device gets the new one", getattr(A, "etag_matches", lambda e, h: True)(getattr(A, "tile_etag", lambda d: "")(new), e_old), False)
src = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
seg = src[src.find('parts[0] == "apps" and parts[1] == "art" and parts[2] == "tile"'):][:2600]
check("wiring: the tile route sends each tile's own cache rule and tag, and 304 for an unchanged one",
      "_appart.cache_for(" in seg and "_appart.tile_etag(" in seg and "_appart.etag_matches(" in seg and "send_response(304)" in seg, True)
print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
