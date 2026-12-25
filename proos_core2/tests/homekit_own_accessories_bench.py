"""TVS, RECEIVERS, PROJECTORS, LOCKS AND ACTIVITY REMOTES ARE THEIR OWN APPLE HOME ACCESSORIES — register 970p.
Run: python3 tests/homekit_own_accessories_bench.py

Dave, 22 Oct 17:38: "when I add a TV say Bedroom tv i turn it on but it never shows to add in Apple Home".
The platform's bridge silently skips every entity that "must be paired in accessory mode"; Pro put them on it.

DRIVEN (proos/homekitacc.py loaded with importlib, the platform's flows faked step by step as its code answers):
 1. needs_own mirrors the platform's state_needs_accessory_mode exactly
 2. create walks the platform's own setup (user → pairing → created) and Configure (init accessory → accessory)
    steps; a camera gets copy + sound; a refusal half-way removes the half-made entry and closes the flow
 3. plan / reconcile: only missing ones are made; only ProOS's own are removed; an accessory made in the
    platform's pages is never duplicated or removed; a light is refused (it belongs on the bridge)
 4. name_entries names each new entry after its device (the platform's mDNS rule, unique), titles it
    "ProOS · <device>", and touches nothing else in the store
 5. a restart is asked for only when a name was written
PINNED (source): Core's two bridge writers skip accessory entries when not told which entry; the routes exist.
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
spec = importlib.util.spec_from_file_location("homekitacc", os.path.join(ROOT, "proos", "homekitacc.py"))
hk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hk)

passed, failed = 0, []


def check(name, ok):
    global passed
    if ok:
        passed += 1
        print("PASS  " + name)
    else:
        failed.append(name)
        print("FAIL  " + name)


# 1 — the platform's rule
check("a TV, receiver and projector need their own accessory",
      all(hk.needs_own("media_player.x", {"device_class": d}) for d in ("tv", "receiver", "projector")))
check("a speaker does not", not hk.needs_own("media_player.x", {"device_class": "speaker"})
      and not hk.needs_own("media_player.x", {}))
check("a lock and a camera do", hk.needs_own("lock.front", {}) and hk.needs_own("camera.drive", {}))
check("an activity remote does; a plain remote does not",
      hk.needs_own("remote.harmony", {"supported_features": 4}) and not hk.needs_own("remote.ir", {"supported_features": 1}))
check("a light or switch does not", not hk.needs_own("light.a", {}) and not hk.needs_own("switch.a", {}))


# 2 — the platform's flows, faked as its code answers
class Platform:
    def __init__(self, refuse_at=None, camera=False):
        self.calls, self.refuse_at, self.camera, self.n = [], refuse_at, camera, 0

    def req(self, method, path, body):
        self.calls.append((method, path, body))
        if method == "DELETE":
            return {}
        if path == hk.FLOW:
            return {"type": "form", "step_id": "user", "flow_id": "f1"}
        if path == hk.FLOW + "/f1":
            if body == {"include_domains": [hk.SEED_DOMAIN]}:
                return {"type": "form", "step_id": "pairing", "flow_id": "f1"}
            if body == {}:
                return {"type": "create_entry", "result": {"entry_id": "NEW1"}}
        if path == hk.OFLOW:
            return {"type": "form", "step_id": "init", "flow_id": "o1"}
        if path == hk.OFLOW + "/o1":
            if body.get("mode") == "accessory":
                if self.refuse_at == "accessory":
                    return {"type": "form", "step_id": "init", "errors": {"base": "no"}}
                return {"type": "form", "step_id": "accessory", "flow_id": "o1"}
            if "entities" in body:
                if self.camera:
                    return {"type": "form", "step_id": "cameras", "flow_id": "o1"}
                return {"type": "create_entry", "result": True}
            if "camera_copy" in body:
                return {"type": "create_entry", "result": True}
        return {"type": "abort", "reason": "unexpected"}


p = Platform()
eid = hk.create("media_player.bedroom_tv", p.req)
posts = [(m, path, b) for m, path, b in p.calls if m == "POST"]
check("create returns the platform's new entry id", eid == "NEW1")
check("  ...setup flow: started for homekit, seeded with a domain that spawns no extra accessories",
      posts[0][2].get("handler") == "homekit" and posts[1][2] == {"include_domains": ["light"]} and posts[2][2] == {})
check("  ...Configure flow on THAT entry: accessory mode, include, the TV's own domain",
      posts[3][2] == {"handler": "NEW1"}
      and posts[4][2] == {"mode": "accessory", "include_exclude_mode": "include", "domains": ["media_player"]})
check("  ...exactly the one device", posts[5][2] == {"entities": "media_player.bedroom_tv"})
check("  ...nothing deleted on success", not [c for c in p.calls if c[0] == "DELETE"])

pc = Platform(camera=True)
hk.create("camera.front_door", pc.req)
check("a camera's Configure step copies its video and switches its sound on (the doorbell's visitor is heard)",
      any(b == {"camera_copy": ["camera.front_door"], "camera_audio": ["camera.front_door"]} for _, _, b in pc.calls))

pr = Platform(refuse_at="accessory")
try:
    hk.create("lock.front", pr.req)
    raised = False
except RuntimeError:
    raised = True
dels = [path for m, path, _ in pr.calls if m == "DELETE"]
check("a refusal half-way raises (never reported as made)", raised)
check("  ...and the half-made entry is removed and the flow closed",
      "/api/config/config_entries/entry/NEW1" in dels and hk.OFLOW + "/o1" in dels)

# 3 — plan and reconcile
entries = [
    {"domain": "homekit", "entry_id": "BR", "title": "ProOS Apple Home", "options": {"mode": "bridge",
     "filter": {"include_entities": ["light.a", "media_player.bedroom_tv"]}}},
    {"domain": "homekit", "entry_id": "OLD", "title": "ProOS · Lounge TV", "options": {"mode": "accessory",
     "filter": {"include_entities": ["media_player.lounge_tv"]}}},
    {"domain": "homekit", "entry_id": "HA1", "title": "Garage Lock:21066", "data": {"mode": "accessory",
     "filter": {"include_entities": ["lock.garage"]}}},
]
acc = hk.accessories(entries)
check("the bridge is not an accessory, even with a TV in its list (the platform skips it there)",
      "media_player.bedroom_tv" not in acc and not hk.is_accessory_entry(entries[0]))
check("an accessory made in the platform's own pages is seen (mode in its data)", acc.get("lock.garage", {}).get("ours") is False)
mk, rm = hk.plan(["media_player.bedroom_tv", "lock.garage"], entries)
check("only the missing one is made; the platform's own lock accessory is not duplicated", mk == ["media_player.bedroom_tv"])
check("ProOS's own accessory no longer wanted is removed; the platform's is never touched", rm == ["OLD"])

TD = tempfile.mkdtemp()
STORE = os.path.join(TD, "core.config_entries")
store = {"data": {"entries": entries + [
    {"domain": "homekit", "entry_id": "NEW1", "title": "HASS Bridge:21070", "data": {"name": "HASS Bridge 4F"},
     "options": {"mode": "accessory", "filter": {"include_entities": ["media_player.bedroom_tv"]}}},
    {"domain": "sonos", "entry_id": "S1", "title": "Sonos", "data": {}}]}}
json.dump(store, open(STORE, "w"))
attrs = {"media_player.bedroom_tv": {"device_class": "tv", "friendly_name": "Bedroom TV"},
         "light.a": {"friendly_name": "A"}}
slept = []
p2 = Platform()
res = hk.reconcile(["media_player.bedroom_tv", "light.a"], entries, p2.req, lambda e: attrs.get(e, {}),
                   slept.append, STORE)
check("reconcile makes the TV, removes ProOS's stale one, refuses the light (it belongs on the bridge)",
      res["created"] == ["media_player.bedroom_tv"] and res["removed"] == ["OLD"] and res["refused"] == ["light.a"])
check("  ...lets the platform's pending save land before writing (968w)", slept == [3])
after = json.load(open(STORE))["data"]["entries"]
new = [e for e in after if e["entry_id"] == "NEW1"][0]
check("the new entry is named after the device for the Home app, and titled ProOS · <device>",
      new["data"]["name"] == "Bedroom TV" and new["title"] == "ProOS · Bedroom TV")
check("  ...nothing else in the store changed",
      [e for e in after if e["entry_id"] != "NEW1"] == [e for e in store["data"]["entries"] if e["entry_id"] != "NEW1"])
check("a restart is asked for (the names load at start)", res["restart"] is True)
res0 = hk.reconcile(["lock.garage"], entries[:1] + entries[2:], Platform().req, lambda e: {}, slept.append, STORE)
check("nothing new to name → no restart", res0["restart"] is False and res0["created"] == [])

# 3b — camera alerts (970q)
class GroupPlatform(Platform):
    def req(self, method, path, body):
        if path == hk.FLOW and (body or {}).get("handler") == "group":
            self.calls.append((method, path, body))
            return {"type": "menu", "step_id": "user", "flow_id": "g1"}
        if path == hk.FLOW + "/g1":
            self.calls.append((method, path, body))
            if body == {"next_step_id": "binary_sensor"}:
                return {"type": "form", "step_id": "binary_sensor", "flow_id": "g1"}
            if (body or {}).get("name", "").startswith(hk.GROUP_PREFIX):
                return {"type": "create_entry", "result": {"entry_id": "GRP1"}}
            return {}
        return Platform.req(self, method, path, body)


cam = "camera.driveway"
cam_entries = entries[:1] + [{"domain": "homekit", "entry_id": "CAMACC", "title": "ProOS · Driveway",
    "options": {"mode": "accessory", "filter": {"include_entities": [cam]},
                "entity_config": {cam: {"video_codec": "copy", "support_audio": True}}}}]
json.dump({"data": {"entries": cam_entries}}, open(STORE, "w"))
gp = GroupPlatform()
lookups = []
res = hk.reconcile([cam], cam_entries, gp.req, lambda e: {}, lambda s: None, STORE,
                   alerts={cam: ["binary_sensor.driveway_person_detected", "binary_sensor.driveway_vehicle_detected"]},
                   group_entries=[], entity_of_entry=lambda i: (lookups.append(i), "binary_sensor.proos_alerts_driveway")[1])
gcreate = [b for m, p_, b in gp.calls if p_ == hk.FLOW + "/g1" and (b or {}).get("name")]
check("People + Vehicles: one group through the platform's own helper flow (menu → binary sensor), both members, any-of",
      gcreate and gcreate[0]["entities"] == ["binary_sensor.driveway_person_detected", "binary_sensor.driveway_vehicle_detected"]
      and gcreate[0]["all"] is False and gcreate[0]["name"] == hk.GROUP_PREFIX + cam)
ce = [e for e in json.load(open(STORE))["data"]["entries"] if e["entry_id"] == "CAMACC"][0]
check("  ...the camera's accessory is linked to the group, its copy and sound kept",
      ce["options"]["entity_config"][cam] == {"video_codec": "copy", "support_audio": True,
                                              "linked_motion_sensor": "binary_sensor.proos_alerts_driveway"})
check("  ...and the home restarts once so the link loads", res["restart"] is True and res["alerts_set"] == 1)

one = hk.reconcile([cam], cam_entries, Platform().req, lambda e: {}, lambda s: None, STORE,
                   alerts={cam: ["binary_sensor.driveway_person_detected"]}, group_entries=[])
ce = [e for e in json.load(open(STORE))["data"]["entries"] if e["entry_id"] == "CAMACC"][0]
check("People alone: linked directly, no group", ce["options"]["entity_config"][cam]["linked_motion_sensor"]
      == "binary_sensor.driveway_person_detected" and not one["groups_made"])

linked = [dict(cam_entries[1], options=dict(cam_entries[1]["options"], entity_config={cam: {"linked_motion_sensor": "x"}}))]
gp2 = Platform()
anym = hk.reconcile([cam], entries[:1] + linked, gp2.req, lambda e: {}, lambda s: None, STORE,
                    alerts={cam: []}, group_entries=[{"domain": "group", "entry_id": "OLDG", "title": hk.GROUP_PREFIX + cam,
                                                      "options": {"entities": ["a", "b"]}}])
ce = [e for e in json.load(open(STORE))["data"]["entries"] if e["entry_id"] == "CAMACC"][0]
check("Any Motion: the link is taken off (the platform's own motion link returns) and ProOS's group is removed",
      "linked_motion_sensor" not in ce["options"]["entity_config"][cam] and anym["groups_removed"] == ["OLDG"])
pk = hk.reconcile([cam], cam_entries, Platform().req, lambda e: {}, lambda s: None, STORE,
                  alerts={cam: ["event.front_door_package", "binary_sensor.x_person_detected"]}, group_entries=[])
check("Packages combined with another alert is refused and said (it is an event, a group cannot hold it)",
      cam in pk["errors"] and "packages" in pk["errors"][cam])
same = hk.reconcile([cam], [entries[0], dict(cam_entries[1], options=dict(cam_entries[1]["options"],
                    entity_config={cam: {"linked_motion_sensor": "binary_sensor.driveway_person_detected"}}))],
                    Platform().req, lambda e: {}, lambda s: None, STORE,
                    alerts={cam: ["binary_sensor.driveway_person_detected"]}, group_entries=[])
check("an unchanged choice writes nothing and restarts nothing", same["restart"] is False and same["alerts_set"] == 0)
gone = hk.reconcile([], cam_entries, Platform().req, lambda e: {}, lambda s: None, STORE, alerts={},
                    group_entries=[{"domain": "group", "entry_id": "OLDG2", "title": hk.GROUP_PREFIX + cam, "options": {}}])
check("a camera switched off keeps no alert group", gone["groups_removed"] == ["OLDG2"])

json.dump({"data": {"entries": [{"domain": "homekit", "entry_id": "NEW1", "title": "x", "data": {"name": "HASS Bridge 9"},
            "options": {"mode": "accessory", "filter": {"include_entities": ["camera.alfresco_high"]}}}]}}, open(STORE, "w"))
hk.reconcile(["camera.alfresco_high"], [], Platform(camera=True).req,
             lambda e: {"friendly_name": "Alfresco High resolution channel"}, lambda s: None, STORE,
             names_for={"camera.alfresco_high": "Alfresco"})
nm = json.load(open(STORE))["data"]["entries"][0]
check("970r: a camera's accessory is named after the camera (Pro's name), not its stream",
      nm["data"]["name"] == "Alfresco" and nm["title"] == "ProOS · Alfresco")

# 4 — the name rule
check("the platform's mDNS rule: letters, digits, spaces", hk.mdns_name("Kid's TV (Lounge).1") == "Kid s TV Lounge 1")
check("a taken name gets a number", hk.unique_name("Bedroom TV", {"Bedroom TV", "Bedroom TV 2"}) == "Bedroom TV 3")

# PINNED — Core
src = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
check("Core's bridge rename skips accessory entries when not told which entry",
      len(re.findall(r"if not entry_id and _hkacc\.is_accessory_entry\(e\):", src)) == 2)
check("Core has the accessories routes (read and make)", src.count('parts == ["homekit", "accessories"]') == 2)
check("\"expose nothing\" is written in the same pass as the names, before the one restart",
      '_homekit_expose([], entry_id=clear)' in src)

print("\n%d passed, %d failed" % (passed, len(failed)))
raise SystemExit(1 if failed else 0)
