"""A MUSIC SERVICE'S TILE COMES FROM SONOS, NOT FROM THE APP-TILE ROAD — register 1828 (re-pins 1822, with cause).
Run: python3 tests/music_services_have_tiles_bench.py

RE-PINNED, 9 Dec 2026. 1822 counted the home's music services as "apps this home has" so they would be audited in App Tiles,
reported to ProOS Connect as wanted, and fetched from Brandfetch by a curated domain. That was a detour of mine: Sonos itself
publishes every service's logo (1826), Core now uses it (1827), and Dave saw the three tiles filled on his box (20:38).
Dave, 20:38, asked whether that road should come out: "yes remove from the brandfetch".
THE RULE NOW:
  · a music service is NOT one of "the apps this home has": it is not audited in App Tiles and not reported to Connect as wanted
  · no curated Brandfetch domain is kept for a service that exists only as a music service
  · the TV apps' road is exactly as it was; a speaker's favourites still are not apps (1824)
  · the service's tile is his app tile, mirrored from ProOS Connect (re-pinned 1835; it is not Sonos's picture either)
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  got " + repr(got)[:300])


site = re.search(r"def _site_app_names\(\):.*?\n    return sorted\(names\)", SRV, re.S).group(0)
check("the home's music services are not counted among the apps this home has", "_music_service_names" in site, False)
check("… and the reading that fed them is gone, not left unused", "_music_service_names" in SRV or "_MUSIC_NAMES" in SRV, False)
check("the TV apps' reading is as it was, and a speaker's favourites still are not apps", ["source_list" in site, "_atv_apps_of" in site, "_spm0.can_speak(e)" in site], [True, True, True])
check("the two roads that use the list are unchanged", "_appart.audit(_site_app_names())" in SRV and "_ts_boot.report_wanted(_site_app_names())" in SRV)
for where in (("appart",), ("..", "connect", "relay", "appart")):
    D = json.load(open(os.path.join(HERE, "..", *where, "domains.json"), encoding="utf-8"))
    check("no Brandfetch domain is kept for a music-only service (%s)" % ("the box" if len(where) == 1 else "Connect"),
          [k for k in ("sonos_radio", "mytuner_radio", "triple_m") if k in D], [])
# RE-PINNED AGAIN, register 1835 (Dave 9 Dec 2026 21:11 and 21:19): the tile does not come from Sonos's list either — that fetch is
# removed. A music service's tile is HIS app tile, uploaded to ProOS Connect and mirrored to the box
# (tests/a_music_services_app_tile_reaches_the_page_bench.py proves that road).
check("the service's tile is his app tile, and Core reads no logo list of Sonos's",
      [os.path.exists(os.path.join(HERE, "..", "proos", "sonoslogos.py")), os.path.exists(os.path.join(HERE, "a_music_services_app_tile_reaches_the_page_bench.py"))], [False, True])
print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
