"""
Ghost activity-sensor bench — run: python3 tests/ghost_sensor_bench.py

KNOWN ISSUE #2 (audit 2026-08-05): Core POSTs bare `sensor.proos_activity_<slug>`
states and NEVER removed them. A deleted room — or the site area, which is not a
room (its monitored publish is skipped) — left its sensor in HA forever, still
visible to Assist and any Savant/C4 overlay. Registered as `stale_activity_
sensors`, not built.

THE FIX PINNED (Stage 6): after the sweep, delete any activity sensor whose slug
is not a CURRENT non-site area. Conservative: a real room always carries its
immutable area_id in the registry, so a transient publish failure never deletes a
live room's sensor — and nothing is pruned when the area registry can't be read.
"""
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, ROOT)
from proos.ctlbridge import ActivityPublisher                     # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


TV_DISP = "media_player.bedroom_tv"
TV_ATV = "media_player.bedroom_apple_tv"
SPK = "media_player.study_study"
PROJECT = {"areas": {
    "Bedroom": {"name": "Bedroom", "area_id": "bedroom", "kind": "tv",
                "committed": True, "display": TV_DISP, "sources": [TV_ATV],
                "audio": [], "speakers": []},
    "Study": {"name": "Study", "area_id": "study", "kind": "music",
              "committed": True, "display": None, "sources": [],
              "audio": [], "speakers": [SPK]},
}}
AREAS = [{"area_id": "bedroom", "name": "Bedroom"},
         {"area_id": "study", "name": "Study"},
         # RE-PINNED 13 Sep 2026 (register 440): the SITE area is known by its
         # dashboard_system label, never by its name
         {"area_id": "services", "name": "Home", "labels": ["dashboard_system"]}]   # the SITE area (not a room)


class FakeClient:
    def __init__(self, areas):
        self.calls = []                 # (method, last-path-segment)
        self._areas = areas

    def _req(self, method, path, payload=None):
        self.calls.append((method, path.rsplit("/", 1)[-1]))
        return [] if method == "GET" else {}

    def render_template(self, *_a, **_k):
        return "[]"

    def area_registry(self):
        return self._areas

    def device_registry(self):
        return []

    def entity_registry(self):
        return []

    def deletes(self):
        return [e for (m, e) in self.calls if m == "DELETE"]


def make_activity():
    a = types.SimpleNamespace()
    a.key, a.source_eid = "watch_apple_tv", TV_ATV
    a.route = {"select_source": "HDMI 1"}
    a.audio_witness = None
    a.provisional = False
    a.label = "Watch Apple TV"
    a.targets = [types.SimpleNamespace(entity_id=TV_DISP)]
    a.summary = lambda snap: types.SimpleNamespace(ok=True)
    return a


def get_controller(area_name):
    ctrl = types.SimpleNamespace()
    ctrl.activities = ({"watch_apple_tv": make_activity()}
                       if area_name == "Bedroom" else {})
    return ctrl


def build(areas):
    client = FakeClient(areas)
    pub = ActivityPublisher(client, types.SimpleNamespace(load=lambda: PROJECT),
                            get_controller, enabled=lambda: True, witnesses={})
    return pub, client


def snap_with_ghosts():
    return {
        TV_DISP: {"state": "on", "attributes": {"source": "HDMI 1"}},
        TV_ATV: {"state": "playing", "attributes": {}},
        SPK: {"state": "playing", "attributes": {"media_title": "X"}},
        "sensor.proos_activity_bedroom": {"state": "on", "attributes": {}},
        "sensor.proos_activity_study": {"state": "playing", "attributes": {}},
        "sensor.proos_activity_services": {"state": "off", "attributes": {}},   # site ghost
        "sensor.proos_activity_old_lounge": {"state": "off", "attributes": {}}, # deleted room
        "sensor.some_other_thing": {"state": "on", "attributes": {}},
    }


# ── 1. the pure detector ────────────────────────────────────────────────────
_gs = getattr(ActivityPublisher, "_ghost_sensors", None)
check("_ghost_sensors helper exists", callable(_gs))
if callable(_gs):
    got = set(_gs({"sensor.proos_activity_a": {}, "sensor.proos_activity_b": {},
                   "light.x": {}}, {"a"}))
    check("only activity sensors outside the valid set are ghosts",
          got == {"sensor.proos_activity_b"})

# ── 2. the sweep deletes the ghosts, keeps the live rooms ───────────────────
pub, client = build(AREAS)
pub._sweep_rooms(snap_with_ghosts())
d = set(client.deletes())
check("the deleted-room ghost is removed", "sensor.proos_activity_old_lounge" in d)
check("the site-area ghost (Home) is removed", "sensor.proos_activity_services" in d)
check("a live committed room's sensor is NOT deleted",
      "sensor.proos_activity_bedroom" not in d
      and "sensor.proos_activity_study" not in d)
check("a non-ProOS sensor is never touched",
      "sensor.some_other_thing" not in d)

# ── 3. safety: never prune when the area registry can't be read ─────────────
pub2, client2 = build([])                 # empty/failed registry
pub2._sweep_rooms(snap_with_ghosts())
check("nothing is pruned on an empty/failed area registry",
      client2.deletes() == [])

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
