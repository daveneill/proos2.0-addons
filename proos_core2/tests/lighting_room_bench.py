"""LIGHTS-ONLY ROOMS ARE ROOMS — record, save, and a MEASURED verdict.
Run: python3 tests/lighting_room_bench.py

24 Aug 2026, register 280; Dave's press and ruling. He assigned two WiZ
lights to Jarrod's Room — watched two ways on Health — and the room
page refused to save it: "Add a device first." Read to the root: the
record scan (project.suggest) only created a record where the AV scan
found a display/source/speaker, so a lights-only room had NO record;
the save door requires the record; the verdict engine serves only
saved rooms — hence "No reading" on a fully-measured room. Dave's law
stands and rules the fix: "MEMBERSHIP IS THE ROOM'S ASSIGNMENT" and
"MONITORING IS MEMBERSHIP; commissioning earns activities." AV ROLES
remain strict opt-in exactly as v1.0.74 ruled (roles are choices);
non-role membership (lights) is assignment — the same law the env map
and Assist already speak.

DRIVEN — the real functions:
 1. project.suggest with a stub home: a lights-only area now earns a
    record (kind "lighting", empty AV slots, no candidates); an AV area
    is untouched; an EMPTY area still earns nothing
 2. project._derive_kind: committed display -> tv; committed AV members
    -> music (unchanged, dated 1 Aug law kept); committed stored-hint
    lighting with NO AV members -> lighting; committed legacy record
    with nothing -> music EXACTLY AS BEFORE (a keep is measured: no
    existing record changes kind)
 3. ctlbridge._publish_lighting: any light on -> 'on'; all off ->
    'off'; ALL unreadable or none assigned -> publishes NOTHING (a room
    ProOS cannot read says so; it never invents)
RULES PINNED (source, comments stripped — spelling tests, named so):
 4. the sweep branches kind=='lighting' to _publish_lighting
"""
import os
import re
import sys
import json
import inspect
import tempfile
import types

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_lr_"))
os.environ.setdefault("PROOS_PROJECT_PATH", os.path.join(
    tempfile.mkdtemp(prefix="proos_lr2_"), "project.json"))

from proos import project as pj                                  # noqa: E402
from proos import ctlbridge as cb                                # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# ── a stub home: one AV room, one lights-only room, one empty room ─────────
class Client:
    # RE-PINNED 13 Sep 2026 (register 441): the walk is by AREA ID — the
    # stub answers areas() with ids, area_name(id) with the name, and the AV
    # template is keyed by the id.
    def render_template(self, tpl):
        if "areas()" in tpl:                         # sync.list_areas -> ids
            return json.dumps(["family_room", "jarrod_s_room", "garage"])
        if "area_name(" in tpl:                      # the live name for an id
            for aid, name in (("family_room", "Family Room"),
                              ("jarrod_s_room", "Jarrod's Room"),
                              ("garage", "Garage")):
                if aid in tpl:
                    return name
            return ""
        # the AV discovery template: only the Family Room has AV
        if '"family_room"' in tpl:
            return json.dumps([{"entity": "media_player.family_tv",
                                "name": "Family TV",
                                "integration": "samsungtv",
                                "device_class": "tv"}])
        return "[]"

    def area_registry(self):
        return [{"area_id": "family_room", "name": "Family Room"},
                {"area_id": "jarrod_s_room", "name": "Jarrod's Room"},
                {"area_id": "garage", "name": "Garage"}]

    def device_registry(self):
        return [{"id": "d1", "area_id": "jarrod_s_room"}]

    def entity_registry(self):
        return [{"entity_id": "light.wiz_a", "device_id": "d1",
                 "area_id": None},
                {"entity_id": "light.wiz_b", "device_id": None,
                 "area_id": "jarrod_s_room"},
                {"entity_id": "sensor.wiz_a_power", "device_id": "d1",
                 "area_id": None}]


# ── 1 · suggest ────────────────────────────────────────────────────────────
sug = pj.suggest(Client())
areas = sug.get("areas") or {}
check("SUGGEST: the lights-only room earns a record",
      "jarrod_s_room" in areas)
rec = areas.get("jarrod_s_room") or {}
check("  ...kind 'lighting', empty AV slots, nothing auto-joined",
      (rec.get("kind"), rec.get("display"), rec.get("sources"),
       rec.get("audio"), rec.get("candidates")),
      ("lighting", None, [], [], {}))
check("  ...named from the live registry", rec.get("name"), "Jarrod's Room")
check("  ...the AV room is untouched (candidates offered, opt-in law)",
      bool((areas.get("family_room") or {}).get("candidates", {})
           .get("display")))
check("  ...and the EMPTY room still earns nothing", "garage" in areas,
      False)

# ── 2 · _derive_kind ───────────────────────────────────────────────────────
r = {"committed": True, "display": "media_player.tv"}
pj._derive_kind(r)
check("KIND: committed display -> tv (unchanged)", r["kind"], "tv")
r = {"committed": True, "display": None, "audio": ["media_player.amp"]}
pj._derive_kind(r)
check("  ...committed audio members -> music (unchanged, 1 Aug law)",
      r["kind"], "music")
r = {"committed": True, "display": None, "kind": "lighting"}
pj._derive_kind(r)
check("  ...stored lighting hint + no AV members -> lighting",
      r["kind"], "lighting")
r = {"committed": True, "display": None}
pj._derive_kind(r)
check("  ...a legacy empty record stays music — NO existing record "
      "changes kind (a keep is measured)", r["kind"], "music")
r = {"committed": True, "display": None, "kind": "lighting",
     "sources": ["media_player.atv"]}
pj._derive_kind(r)
check("  ...a lighting hint with AV members committed -> music, the "
      "members outrank the hint", r["kind"], "music")

# ── 3 · _publish_lighting ──────────────────────────────────────────────────
def drive(lights, states):
    pubs = []
    self = types.SimpleNamespace(
        _env_map=lambda: {"jarrod_s_room": lights},
        _publish=lambda eid, state, attrs: pubs.append((eid, state, attrs)))
    cb.ActivityPublisher._publish_lighting(self, "Jarrod's Room", "jarrod_s_room",
                                   {"kind": "lighting"}, states)
    return pubs


p = drive(["light.wiz_a", "light.wiz_b"],
          {"light.wiz_a": {"state": "off"}, "light.wiz_b": {"state": "off"}})
check("VERDICT: all lights off -> 'off' — measured, not guessed",
      [(e, s) for e, s, _ in p],
      [("sensor.proos_activity_jarrod_s_room", "off")])
check("  ...with the evidence in the attributes",
      (p[0][2].get("basis"), p[0][2].get("lights"), p[0][2].get("lights_on")),
      ("lighting", 2, 0))
# 25 Aug (reg 281, Dave's press on the installed build): "it says room is
# on in Jarrod's Room — this is misleading as it's just lights." The ONE
# SPEAKER law (3 Aug) means Core serves the words: the lighting verdict
# carries sentence + label so every surface says LIGHTS, never room-on.
check("  ...off: silent sentence, Off chip (327)",
      (p[0][2].get("sentence"), p[0][2].get("label")), (None, "Off"))
p = drive(["light.wiz_a", "light.wiz_b"],
          {"light.wiz_a": {"state": "on"}, "light.wiz_b": {"state": "off"}})
check("  ...any light on -> 'on'",
      [(e, s) for e, s, _ in p],
      [("sensor.proos_activity_jarrod_s_room", "on")])
# LIGHTS ARE NOT WORDS (register 327; Dave: "not included across the board
# default in summary"): the chip says Lights On, the sentence is SILENT
# (deliberate null, which both pages honour), no home clause/word — and the
# fact is still published, because Assist and the counts read facts.
check("  ...the chip says LIGHTS, never room-on (reg 281) — and the sentence is silent (327)",
      (p[0][2].get("sentence"), p[0][2].get("label")),
      (None, "Lights On"))
check("  ...no home clause and no home word — lights are not summary words",
      (p[0][2].get("home_clause"), p[0][2].get("home_word")), (None, None))
check("  ...but the FACT is served, with its room (Assist reads facts)",
      p[0][2].get("home_fact"),
      {"kind": "lights", "what": None, "where": "Jarrod's Room", "area_id": "jarrod_s_room"})

# the clause is composed by the ONE sentence engine, not inline here
from proos import sentence as _sent                              # noqa: E402
check("SENTENCE ENGINE: possessive rooms take no article",
      _sent.lighting_clause(True, "Jarrod's Room"),
      "The lights are on in Jarrod's Room")
check("  ...ordinary rooms do", _sent.lighting_clause(True, "Study"),
      "The lights are on in the Study")
check("  ...and lights off says NOTHING on the home line",
      _sent.lighting_clause(False, "Study"), None)
p = drive(["light.wiz_a"], {"light.wiz_a": {"state": "unavailable"}})
check("  ...ALL unreadable -> publishes NOTHING (never invents)", p, [])
p = drive([], {})
check("  ...no lights assigned -> publishes NOTHING", p, [])
p = drive(["light.wiz_a", "light.wiz_b"],
          {"light.wiz_a": {"state": "unavailable"},
           "light.wiz_b": {"state": "on"}},)
check("  ...one unreadable + one on -> 'on' from the readable one",
      [(e, s) for e, s, _ in p],
      [("sensor.proos_activity_jarrod_s_room", "on")])

# ── 4 · the sweep branch (source pin, spelling test named so) ──────────────
SRC = re.sub(r"#[^\n]*", "", inspect.getsource(cb.ActivityPublisher._sweep_rooms))
check("PIN: the sweep branches kind=='lighting' to _publish_lighting",
      "lighting" in SRC and "_publish_lighting" in SRC)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
