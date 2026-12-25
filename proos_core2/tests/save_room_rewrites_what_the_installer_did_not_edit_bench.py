#!/usr/bin/env python3
"""REGISTER 1554 (Dave 28 Nov 2026 18:08, three pictures — the Family Room changed from Art Mode to "Full off — screen off",
Save Room, "✓ Verified", and TV Off still holding "Rest on art": "I need it to be that it cant get over ridden if edited by
installer but if save room or AI built it then it can be over ridden with a save room or test room"; 18:12 "go" to: a Save
Room that changes nothing leaves an AI-fitted activity alone; start-up never replaces an AI-fitted activity).

WHO AN ACTIVITY BELONGS TO, read from the activity itself:
  installer  — Pro's editor stamped it, or its steps are not the generator's and not the steps Assist wrote
  assist     — its steps are exactly the steps Assist wrote (or the steps its test was passed on)
  generator  — its steps are exactly what the generator wrote
"""
import copy, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import generator as G
from proos import activitytest as AT

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "\n        got  %r\n        want %r" % (got, want))


OID = "proos_family_room_tv_off"


def gen(steps):
    cfg = {"alias": "ProOS · Family Room · TV Off", "icon": "mdi:power", "mode": "single", "sequence": steps,
           "variables": {"proos_kind": "tv_off"}}
    cfg["variables"]["proos_hash"] = G._content_hash(cfg)
    return cfg


ART = [{"alias": "Rest on art", "action": "switch.turn_on", "target": {"entity_id": "switch.tv_art"}}]
FULL = [{"alias": "Screen off", "action": "media_player.turn_off", "target": {"entity_id": "media_player.tv"}}]
FITTED = [{"alias": "Sleep Apple TV", "action": "remote.turn_off", "target": {"entity_id": "remote.atv"}}] + ART
HAND = [{"alias": "My own step", "delay": 2}] + ART


class Box:
    def __init__(self, cfg):
        self.s = {OID: copy.deepcopy(cfg)} if cfg else {}
        self.wrote = []

    def render_template(self, _t):
        return json.dumps(["script." + o for o in self.s])

    def get_script(self, oid):
        return copy.deepcopy(self.s.get(oid))

    def upsert_script(self, oid, cfg):
        self.s[oid] = copy.deepcopy(cfg)
        self.wrote.append(oid)

    def delete_script(self, oid):
        return self.s.pop(oid, None) is not None


class Cluster:
    area = "Family Room"
    area_id = "family_room"


G.room_slug = lambda c: "family_room"
NOW = {"steps": ART}
G.build_room_scripts = lambda client, cluster, comm=None: {OID: gen(NOW["steps"])}


def save_room(box):
    return G.generate(box, Cluster(), {}, overwrite=True)


def start_up(box):
    return G.generate(box, Cluster(), {}, overwrite=False)


def steps(box):
    return box.s[OID]["sequence"]


def tested(cfg):
    c = copy.deepcopy(cfg)
    c["variables"]["proos_tested"] = {"at": "2026-11-20T10:00:00", "hash": G._content_hash(c), "by": "assist"}
    return c


# ── who it belongs to ──
check("owner · the generator's own steps", G.owner(gen(ART)), "generator")
check("owner · the generator's steps, proved by Prove the Room — still the generator's (this was the lock)", G.owner(tested(gen(ART))), "generator")
b = Box(gen(ART)); AT.rewrite(b, OID, FITTED, why="the Apple TV must sleep first")
check("owner · Assist rewrote it", G.owner(b.s[OID]), "assist")
hand = copy.deepcopy(gen(ART)); hand["sequence"] = HAND
check("owner · steps changed by hand, no mark at all — the installer's", G.owner(hand), "installer")
b2 = Box(gen(ART)); AT.rewrite(b2, OID, FITTED); b2.s[OID]["sequence"] = HAND
check("owner · the installer edited it AFTER Assist — the installer's, not Assist's", G.owner(b2.s[OID]), "installer")
st = copy.deepcopy(gen(ART)); st["variables"]["proos_edited_by"] = "installer"
check("owner · Pro's editor stamped it — the installer's", G.owner(st), "installer")
old = copy.deepcopy(gen(ART)); old["sequence"] = FITTED; old["variables"]["proos_built_by"] = "assist"
old = tested(old)
check("owner · built by Assist before this build (no record of its steps) but its test still stands — Assist's", G.owner(old), "assist")
old2 = copy.deepcopy(gen(ART)); old2["sequence"] = FITTED; old2["variables"]["proos_built_by"] = "assist"
check("owner · built by Assist before this build, nothing to prove the steps are still Assist's — kept safe as the installer's", G.owner(old2), "installer")

# ── DAVE'S CASE: generated, proved, then the room's setting changes ──
NOW["steps"] = ART
box = Box(tested(gen(ART)))
NOW["steps"] = FULL
r = save_room(box)
check("Save Room · a generated activity that was PROVED is rewritten when the room's setting changes (his Family Room)",
      (steps(box), OID in r["refreshed"]), (FULL, True))
check("  …and reads untested — new steps are untested steps", bool(box.s[OID]["variables"].get("proos_tested")), False)

# ── nothing changed ──
NOW["steps"] = ART
box = Box(tested(gen(ART)))
r = save_room(box)
check("Save Room · nothing changed: a proved activity keeps its steps AND its proof", (box.wrote, AT.is_tested(box.s[OID]), OID in r["kept"]), ([], True, True))
box = Box(gen(ART)); AT.rewrite(box, OID, FITTED); box.wrote = []
r = save_room(box)
check("Save Room · nothing changed: an activity Assist fitted is left alone", (box.wrote, steps(box)), ([], FITTED))

# ── Assist built it, the room's setting changes ──
box = Box(gen(ART)); AT.rewrite(box, OID, FITTED); box.wrote = []
NOW["steps"] = FULL
r = save_room(box)
check("Save Room · the setting changed: an activity Assist fitted IS rewritten", (steps(box), OID in r["refreshed"]), (FULL, True))
box = Box(gen(ART)); AT.rewrite(box, OID, FITTED); box.wrote = []
r = start_up(box)
check("Start-up · the same change never replaces an activity Assist fitted (only Save Room does)", (box.wrote, steps(box)), ([], FITTED))
box = Box(tested(gen(ART)))
r = start_up(box)
check("Start-up · a generated activity still heals itself, as it always did", steps(box), FULL)

# ── the installer's ──
for label, mk in (("edited by hand", lambda: hand), ("stamped by Pro's editor", lambda: st), ("edited after Assist", lambda: b2.s[OID])):
    box = Box(mk()); before = copy.deepcopy(box.s[OID])
    save_room(box); start_up(box)
    check("Installer · %s: Save Room and start-up leave it exactly as it was" % label, (box.wrote, box.s[OID] == before), ([], True))
box = Box(hand)
try:
    AT.rewrite(box, OID, FITTED)
    refused = False
except ValueError as e:
    refused = "installer" in str(e).lower()
check("Installer · Assist (and Prove the Room) will not rewrite an activity the installer edited — it says why", (refused, steps(box)), (True, HAND))

# ── absent ──
box = Box(None); NOW["steps"] = FULL
r = save_room(box)
check("an activity that is missing is created", (steps(box), OID in r["created"]), (FULL, True))

# ── Pro's editor leaves the installer's mark, only when something was changed ──
P = open(os.path.join(HERE, "..", "..", "deploy", "pro.html"), encoding="utf-8", errors="replace").read()
i = P.find("async function saveCfg(){")
blk = P[i:i + 2600]
check("Pro · saving an edited ProOS activity stamps it the installer's", ("proos_edited_by" in blk and "'installer'" in blk and "proos_kind" in blk), True)
check("Pro · …only when the name or the steps were changed — opening and saving as it was stamps nothing", "_cfgChanged(" in blk and "function _cfgChanged(" in P, True)
SRV = open(os.path.join(HERE, "..", "proos", "project.py"), encoding="utf-8").read()
j = SRV.find("def regenerate_activity(")
check("Reset to generated (one activity, asked first) still replaces it whoever it belongs to", "client.upsert_script(object_id, cfg)" in SRV[j:j + 900], True)

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
