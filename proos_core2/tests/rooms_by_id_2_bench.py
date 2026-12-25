"""ROOMS BY ID — the second half: the controller layer, discovery, sync and
the room routes address a room by its platform AREA ID on the way in.
Run: python3 tests/rooms_by_id_2_bench.py

13 Sep 2026, register 441 (Build C, second half). After 440 the store and
the glass were keyed by id, but a room still ENTERED Core by its name:
get_controller("Family Room"), discover_av(client, "Family Room"),
sync.list_areas() returning names, project._resolve_rec matching a stale
name copy, the add-on option `area: Family Room` building a controller for
a room a fresh box never had — and a room reached by name AND by id ran as
two controllers. Now a name is INPUT, resolved to an id once at the door
(server.resolve_area_id); every key below the door is an id.

RULES DRIVEN (the real functions, the platform faked):
 1. resolve_area_id: an id is itself, a name at the door becomes its id,
    an unknown key is None
 2. project._resolve_rec / committed_record / is_committed: by id only
 3. project.merge: a prior record is matched by id, never by name
 4. discovery.discover_av(client, area_id): the template is given the id,
    the cluster carries the id and the platform's LIVE name
 5. sync.list_areas: ids
 6. monitor.RoomHealth carries area_id beside the name
RULES PINNED (source, comments stripped):
 7. get_controller keys _controllers by the resolved id and raises for an
    unknown room; RoomController keeps area_id and re-reads its name;
    the boot room option defaults to nothing; the Dashboard and Pro
    address /rooms/… , fire_plan, regenerate and the journal by area id;
    Pro's _rhRec reads the record by id only
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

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


from proos import project, discovery, sync, monitor  # noqa: E402

AREAS = [{"area_id": "family_room", "name": "Family Room"}, {"area_id": "study", "name": "Study"}]


class Client:
    def area_registry(self):
        return AREAS

    def render_template(self, tpl):
        if "areas()" in tpl:
            return json.dumps(["family_room", "study"])
        if "area_name(" in tpl:
            return next((a["name"] for a in AREAS if json.dumps(a["area_id"]) in tpl), "")
        if '"family_room"' in tpl:
            return json.dumps([{"entity": "media_player.family_tv", "name": "Family TV", "integration": "samsungtv", "device_class": "tv"}])
        return "[]"


# 1 · resolve_area_id (read out of server.py and driven with a fake client)
SRV = read("server.py")
fn = SRV[SRV.index("def resolve_area_id(key: str):"):SRV.index("def get_controller(area)")]
ns = {"_client": Client()}
exec(fn, ns, ns)  # noqa: S102
ra = ns["resolve_area_id"]
check("an area id is itself", ra("study"), "study")
check("  …a NAME at the door becomes its id (case-blind)", (ra("Family Room"), ra("family room")), ("family_room", "family_room"))
check("  …an unknown key is None, never a guess", (ra("Cellar"), ra(""), ra(None)), (None, None, None))

# 2 · project resolvers by id only
PROJ = {"areas": {"family_room": {"area_id": "family_room", "name": "Family Room", "committed": True, "display": "media_player.family_tv"}}}
check("_resolve_rec by id", (project._resolve_rec(PROJ, "family_room") or {}).get("name"), "Family Room")
check("  …and NOT by name", project._resolve_rec(PROJ, "Family Room"), None)
check("  …is_committed / committed_record the same", (project.is_committed(PROJ, "Family Room"), project.is_committed(PROJ, "family_room")), (False, True))

# 3 · merge by id
existing = {"areas": {"Family Room": {"name": "Family Room", "committed": True, "display": "media_player.family_tv", "sources": []}}}
suggestion = {"areas": {"family_room": {"area_id": "family_room", "name": "Family Room", "candidates": {"display": ["x"]}, "display": None, "sources": [], "audio": []}}}
merged = project.merge(existing, suggestion)
check("merge matches a prior record by id, never by its name",
      (merged["areas"]["family_room"].get("committed"), sorted(merged["areas"].keys())), (None, ["Family Room", "family_room"]))
existing2 = {"areas": {"family_room": {"area_id": "family_room", "name": "Family Room", "committed": True, "display": "media_player.family_tv", "sources": []}}}
merged2 = project.merge(existing2, suggestion)
check("  …an id-keyed prior record merges and keeps its commitment", merged2["areas"]["family_room"].get("committed"), True)

# 4 · discovery by id
cl = discovery.discover_av(Client(), "family_room")
check("discover_av takes the area id and carries it", cl.area_id, "family_room")
check("  …the cluster's name is the platform's live name", cl.area, "Family Room")
check("  …a room the platform cannot name is called by its id", discovery.discover_av(Client(), "cellar").area, "cellar")

# 5 · sync
check("sync.list_areas answers ids", sync.list_areas(Client()), ["family_room", "study"])

# 6 · RoomHealth
h = monitor.RoomHealth(area="Family Room", status="ok", summary="", asserted=None, area_id="family_room")
check("RoomHealth carries the id beside the name", (h.to_dict().get("area_id"), h.to_dict().get("area")), ("family_room", "Family Room"))

# 7 · pins
S = bare(SRV)
gc = S[S.index("def get_controller(area)"):S.index("def get_controller(area)") + 900]
check("get_controller keys by the resolved id and refuses an unknown room",
      ("_controllers[aid] = RoomController(_client, aid" in gc, 'raise KeyError("no such room' in gc), (True, True))
CT = bare(read("proos", "controller.py"))
check("RoomController is keyed by area_id and re-reads its name",
      ("def __init__(self, client, area_id: str" in CT, "def _live_name(self)" in CT, "self.area = self._live_name()" in CT), (True, True, True))
check("  …every record lookup in the controller is by area_id",
      ("_resolve_rec(project.load(), self.area)" in CT, "_resolve_rec(_p.load(), self.area)" in CT, "discover_av(self.client, self.area)" in CT), (False, False, False))
CFG = read("config.yaml")
check("the boot room option assumes nothing", ("area: \"\"" in CFG, "area: str?" in CFG, "area: Family Room" in CFG), (True, True, False))
check('  …and server.py no longer defaults to "Family Room"', '"Family Room"' in S, False)
PJ = bare(read("proos", "project.py"))
check("project.py matches no record by name", ('ex.get(rec.get("name"))' in PJ, 'r.get("name") == key' in PJ, "present_names" in PJ), (False, False, False))
DASH = bare(read("apps", "dashboard.html"))
PRO = bare(read("apps", "pro.html"))
check("the Dashboard addresses rooms by id",
      ("proosFireActivity(r.name" in DASH, "proosLoadActs(r.name)" in DASH, "roomBase(r.name)" in DASH, "proosFireActivity(r.id" in DASH), (False, False, False, True))
check("  …and journals a failed command under the area id", "room:entityAreaMap[entity]||'music'" in DASH)
check("Pro addresses fire_plan and regenerate by id, and reads the record by id only",
      ("encodeURIComponent(_rhName())+'/fire_plan" in PRO, "{area:_roomHubArea,object_id" in PRO, "a[_roomHubArea]||a[_rhName()]" in PRO), (False, True, False))

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
