"""CONNECT'S "FETCH MISSING ARTWORK" KNOWS WHERE TO LOOK — register 1825.
Run: python3 tests/connects_fetch_knows_where_to_look_bench.py

Dave, 9 Dec 2026 20:14: "I have done a fetch and it returns nothing" (ProOS Connect › App Tiles › Fetch Missing Artwork, for the
music services Sonos Radio, myTuner Radio, Triple M reported wanted by his box).
READ IN THE CODE (Connect itself could not be read — the tab I hold is not signed in): the button asks Connect's lookup for each
wanted name BY NAME ONLY; the lookup needs a domain from CONNECT'S OWN copy of the pack's domain list or its brand store.
My fault, 1822: I added the three domains to the box's copy (core/appart/domains.json) and not to Connect's (connect/relay/appart) —
"the same files" (register 1350) were no longer the same. So Connect answers "no domain known" for each: nothing fetched.
THE RULE:
  · Connect's copy of the pack's lists is the box's copy, byte for byte (so a domain added once is known in both places)
  · when a wanted name arrived WITH a domain (an installer typed one on a room page), the fetch uses it
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CORE = os.path.join(HERE, "..")
RELAY = os.path.join(CORE, "..", "connect", "relay")
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  got " + repr(got)[:300])


def rb(*p):
    return open(os.path.join(*p), "rb").read()


for f in ("domains.json", "aliases.json", "packages.json"):
    check("Connect's %s is the box's, byte for byte" % f, rb(RELAY, "appart", f) == rb(CORE, "appart", f))
# RE-PINNED, register 1828 (Dave 9 Dec 2026 20:38: "yes remove from the brandfetch"): the three music-service domains are gone from
# both copies — a music service's tile comes from Sonos's own list. The rule that the two copies are the same file stands.
JS = open(os.path.join(RELAY, "tiles_manager.js"), encoding="utf-8").read()
fetch = JS[JS.index("async function tilesFetch(whole){"):JS.index("// register 1098: channel logos uploaded")]
check("a wanted name that came with a domain is looked up at that domain", "body:JSON.stringify({app:m.slug,domain:m.domain||''})" in fetch)
check("what could not be found is still named, with why", "Not found:" in fetch and "fail.push(m.slug+(s.error?' — '+s.error:''))" in fetch)
sys.path.insert(0, CORE)
import tempfile  # noqa: E402
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_cf_")
from proos import appart as A  # noqa: E402
old = A._BUNDLED
A._BUNDLED = os.path.join(RELAY, "appart")
try:
    check("driven with Connect's own pack: a favourite or a station has no address, and says so plainly", A.fetch_source("80s Mix", "x").get("error"),
          "no domain known for '80s_mix' — add it to appart/domains.json")
finally:
    A._BUNDLED = old
print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
