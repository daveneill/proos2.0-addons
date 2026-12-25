"""ROOMS AND DEVICES BY ID, NAMES FROM THE PLATFORM — a name is never a key,
never inferred, never invented.
Run: python3 tests/rooms_by_id_bench.py

13 Sep 2026, register 440 (Build C of the mirror programme). Dave: "the
whole concept was to use native HA … ProOS was a MIRROR … CONFIRM don't
ASSUME." Core filed devices into rooms by matching their NAMES against
area names, keyed the dashboard's nav layouts by room name, found the
site area by the word "Home", slugged a room's name into script ids when
it had no id, and showed the Master Log names it had invented from entity
ids. Rename a room or a device in the platform and each of those broke
in its own way. Now: a room is its area id, a device is its entity id,
and a name is read from the platform when it is shown.

RULES DRIVEN (the real modules, registries faked):
 1. sitearea: the site area is the one carrying the dashboard_system label —
    an area merely named "Home" is not it, a renamed labelled one still is
 2. navconfig.rekey: a name key becomes its area id, an id key stays, a key
    that is neither is a room that no longer exists and is dropped, and with
    no platform answer nothing is decided; load() migrates an old store once
    and saves it back; save() rekeys; navcaps the same
 3. watcher: _room_from_name is gone; a device's room is the area the
    platform holds for the DEVICE (id + name), else Unassigned — a device
    called "Bedroom Apple TV" with no area is NOT filed into Bedroom; a watch
    is named what the platform names the entity, else its id
 4. generator: room_slug is the area id or "" — never a slug of the name;
    a cluster without an id generates nothing; the marker stamps
    proos_area_id, not the name
 5. server._platform_name: the live friendly_name, else the id — never
    words made from the id
RULES PINNED (source, comments stripped):
 6. ctlbridge and provision find the site area through sitearea (no
    `== "home"` anywhere); the Master Log scope keys by area_id and takes
    names from _platform_name; the rediscover loop wakes on the platform's
    registry generation; sync rows carry area_id; the controller has no
    name-slug fallback; no module invents a name with .replace("_"," ")
    .title() from an entity id in the audited sites
"""
from __future__ import annotations

import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
TD = tempfile.mkdtemp()
os.environ["PROOS_DATA_DIR"] = TD

PASS = 0
FAIL = []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s  wanted %r got %r" % (name, want, got))


def bare(src: str) -> str:
    return "\n".join(l for l in src.splitlines() if not l.lstrip().startswith("#"))


def read(*p):
    return open(os.path.join(ROOT, *p), encoding="utf-8").read()


from proos import sitearea, navconfig, watcher, generator, netmap  # noqa: E402
from proos.discovery import AVCluster, Device  # noqa: E402

# 1 · sitearea
AREAS = [{"area_id": "lounge", "name": "Lounge", "labels": []},
         {"area_id": "home", "name": "Home", "labels": []},
         {"area_id": "services", "name": "Plant Room", "labels": ["dashboard_system"]}]
check("the site area is the one carrying the dashboard_system label, whatever its name",
      (sitearea.find(AREAS) or {}).get("area_id"), "services")
check("  …an area merely named Home is not it", sitearea.is_site(AREAS[1]), False)
check("  …no labelled area: None, never a name match", (sitearea.find(AREAS[:2]), sitearea.find_id([])), (None, None))
check("  …junk is safe", (sitearea.is_site(None), sitearea.is_site({})), (False, False))

# 2 · navconfig
navconfig.STORE = os.path.join(TD, "navconfig.json")
navconfig.CAPS_STORE = os.path.join(TD, "navcaps.json")
live = [{"area_id": "lounge", "name": "Lounge"}, {"area_id": "bedroom", "name": "Bedroom"}]
out, changed = navconfig.rekey({"Lounge": ["a"], "bedroom": ["b"], "Old Room": ["c"]}, live)
check("rekey: a name key becomes its id, an id key stays, a vanished room is dropped",
      (out, changed), ({"lounge": ["a"], "bedroom": ["b"]}, True))
out, changed = navconfig.rekey({"lounge": ["a"]}, live)
check("  …an id-keyed map is left exactly as it is", (out, changed), ({"lounge": ["a"]}, False))
out, changed = navconfig.rekey({"Lounge": ["a"]}, None)
check("  …with no platform answer nothing is decided", (out, changed), ({"Lounge": ["a"]}, False))
out, _ = navconfig.rekey({"Lounge": ["old"], "lounge": ["new"]}, live)
check("  …when both shapes exist the id key wins", out, {"lounge": ["new"]})
with open(navconfig.STORE, "w", encoding="utf-8") as fh:
    json.dump({"home": ["x"], "areas": {"Lounge": ["a", "b"], "Bedroom": ["c"]}, "offered": ["a"]}, fh)
got = navconfig.load(live)
check("load() migrates an old name-keyed store to ids", got.get("areas"), {"lounge": ["a", "b"], "bedroom": ["c"]})
check("  …and saves it back once", json.load(open(navconfig.STORE)).get("areas"), {"lounge": ["a", "b"], "bedroom": ["c"]})
check("  …home and offered untouched", (got.get("home"), got.get("offered")), (["x"], ["a"]))
saved = navconfig.save({"home": ["x"], "areas": {"Bedroom": ["z"]}}, live)
check("save() rekeys what a client sends", saved.get("areas"), {"bedroom": ["z"]})
navconfig.save_caps({"home": ["lights"], "rooms": {"Lounge": ["lights", "media"]}}, live)
check("navcaps the same — keyed by area id", navconfig.load_caps(live).get("rooms"), {"lounge": ["lights", "media"]})
with open(navconfig.CAPS_STORE, "w", encoding="utf-8") as fh:
    json.dump({"home": [], "rooms": {"Lounge": ["lights"]}}, fh)
check("  …and an old caps store migrates on load", navconfig.load_caps(live).get("rooms"), {"lounge": ["lights"]})

# 3 · watcher
check("_room_from_name is gone", hasattr(watcher, "_room_from_name"), False)
ENTRIES = [{"entry_id": "atv1", "domain": "apple_tv"}]
DEVICES = [{"id": "d1", "name": "Bedroom Apple TV", "area_id": None},
           {"id": "d2", "name": "Shield", "area_id": "lounge"},
           {"id": "d3", "name": None, "area_id": "lounge"}]
ENTS = [{"entity_id": "remote.bedroom_apple_tv", "device_id": "d1", "config_entry_id": "atv1", "platform": "apple_tv"},
        {"entity_id": "media_player.bedroom_apple_tv", "device_id": "d1", "config_entry_id": "atv1", "platform": "apple_tv"},
        {"entity_id": "remote.shield", "device_id": "d2", "config_entry_id": "atv1", "platform": "apple_tv"},
        {"entity_id": "remote.no_name_box", "device_id": "d3", "config_entry_id": "atv1", "platform": "apple_tv", "name": None, "original_name": None}]
_orig_lr, _orig_la = netmap.load_registries, netmap.load_areas
netmap.load_registries = lambda sd, c=None: (ENTRIES, DEVICES, ENTS)
netmap.load_areas = lambda sd, c=None: {"lounge": "Lounge", "bedroom": "Bedroom"}
try:
    ws = {w["entity"]: w for w in watcher.discover_watches("/nowhere")}
finally:
    netmap.load_registries, netmap.load_areas = _orig_lr, _orig_la
w1 = ws.get("remote.bedroom_apple_tv") or {}
# RE-PINNED 17 Dec 2026, register 1997 (Dave: a device with no room is not monitored — the platform's way): no longer
# "Unassigned"; not watched at all. The point of the check stands: never filed into Bedroom by its name.
check("a device with no area is not watched — 'Bedroom Apple TV' is NOT filed into Bedroom by its name (1997)",
      "remote.bedroom_apple_tv" in ws, False)
w2 = ws.get("remote.shield") or {}
check("  …a device with an area carries the platform's area id and its name", (w2.get("area_id"), w2.get("area")), ("lounge", "Lounge"))
w3 = ws.get("remote.no_name_box") or {}
check("  …a device the platform has not named is called by its entity id, never 'No Name Box'",
      w3.get("name"), "remote.no_name_box")
check("  …a named device keeps the platform's name", w2.get("name"), "Shield")


# 4 · generator
class _C:
    def __init__(self, area, area_id):
        self.area, self.area_id = area, area_id


check("room_slug is the area id", generator.room_slug(_C("Living Room", "living_room")), "living_room")
check("  …or nothing — never a slug of the name", generator.room_slug(_C("Study", "")), "")
cl = AVCluster(area="Study", area_id="", display=Device("media_player.study_tv", "Study TV", "samsungtv", None, "certified"))
check("  …a cluster without an id generates nothing", generator.build_room_scripts(None, cl), {})
m = generator._marker("display_on", None, "Study", "study")
check("  …the marker stamps the area id, not the name", (m.get("proos_area_id"), "proos_area" in m), ("study", False))

# 5 · server._platform_name (the module is heavy; read the function out and drive it)
SRV = read("server.py")
fn = SRV[SRV.index("def _platform_name(eid):"):SRV.index("def _activity_scope():")]
ns = {"_ha_stream": None}


class _S:
    def snapshot(self, ids):
        return {"light.a": {"missing": False, "attributes": {"friendly_name": "Hall Light"}},
                "light.b": {"missing": False, "attributes": {}},
                "light.c": {"missing": True, "attributes": {}}}


exec(fn, {"globals": lambda: ns}, ns)  # noqa: S102 — the real function, its globals faked
pn = ns["_platform_name"]
check("_platform_name with no stream answers the id", pn("light.a"), "light.a")
ns["_ha_stream"] = _S()
check("  …the platform's friendly_name when it has one", pn("light.a"), "Hall Light")
check("  …the id itself when it has none — never 'B'", (pn("light.b"), pn("light.c")), ("light.b", "light.c"))

# 6 · source pins
CB = bare(read("proos", "ctlbridge.py"))
PV = bare(read("proos", "provision.py"))
check("ctlbridge finds the site area through sitearea, never by name", ('== "home"' in CB, "sitearea" in CB), (False, True))
check("provision finds it by label first", "_sa.find(areas)" in PV and PV.index("_sa.find(areas)") < PV.index("SERVICES_AREA_NAME.lower()"))
S = bare(SRV)
scope = S[S.index("def _activity_scope():"):S.index("def _activity_record(")]
check("the Master Log scope keys by area_id and names from the platform",
      ('wt.get("area_id")' in scope, "_platform_name(" in scope, '_slug(wt.get("area")' in scope, '.title()' in scope), (True, True, False, False))
loop = S[S.index("def _watch_rediscover_loop():"):S.index("def _watch_rediscover_loop():") + 2500]
check("the rediscover loop wakes on the platform's registry generation", "registry_generation()" in loop)
SY = bare(read("proos", "sync.py"))
check("sync rows carry the area id", SY.count('"area_id"') >= 3)
CT = bare(read("proos", "controller.py"))
check("the controller has no name-slug fallback", "_slug(self.area)" in CT, False)
HM = bare(read("proos", "healthmon.py"))
WT = bare(read("proos", "watcher.py"))
check("no audited site invents a DEVICE name from an entity id",
      ('replace("_", " ").title()' in HM, "_pretty" in WT, "def _reg_name" in WT), (False, False, True))
NAV = bare(read("proos", "navconfig.py"))
check("navconfig re-keys on load and on save", "def rekey(" in NAV and NAV.count("rekey(") >= 5)

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
