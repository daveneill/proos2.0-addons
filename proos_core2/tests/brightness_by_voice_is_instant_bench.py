"""BRIGHTNESS BY VOICE IS INSTANT — register 1133 (1 Nov 2026).
Run: python3 tests/brightness_by_voice_is_instant_bench.py

Dave 09:40: "Yes I want all those as above made instant" (docs/ProOS_Voice_Instant_vs_AI_2026-11-01.md). Read on the box:
"set the office brightness to 30" is the platform's own HassLightSet; "set the bedroom lights to 50%" and "dim the family
room lights to 30 percent" match nothing, so they went to the cloud AI (10–17 s).

DRIVEN with the platform's OWN matcher (hassil) and OWN English library (home-assistant-intents), merged exactly the way
the platform merges a custom_sentences file (default_agent.py: merge_dict of the file into the library):
  1. without ProOS's file the everyday sentences miss (the gap is real)
  2. with it each one is HassLightSet with the right room and level
  3. it steals nothing: "turn on the office lights" is still on/off, "set the bedroom lights to blue" is still not brightness
And ProOS's own code:
  4. direct.platform_can_take takes a match from en/proos.yaml (the platform's agent does it at once) and refuses the same
     match from any other custom file (the installer's)
  5. the writer writes the file and asks the platform to re-read its sentences once; a second boot changes nothing; a file
     the installer edited is left alone
  6. WIRING: Core's boot writes it, beside the other voice sentence writers
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from proos import voicephrasebook as vpb, direct  # noqa: E402

passed = failed = 0


def ok(c, m):
    global passed, failed
    if c:
        passed += 1
        print("  ok  " + m)
    else:
        failed += 1
        print("  FAIL " + m)


ROOMS = ["Bedroom", "Office", "Family Room", "Kitchen", "Living Room"]
SAID = [("set the bedroom lights to 50%", "Bedroom", 50), ("set the bedroom lights to 50 percent", "Bedroom", 50),
        ("dim the family room lights to 30 percent", "Family Room", 30), ("dim the bedroom lights to 30%", "Bedroom", 30),
        ("brighten the office lights to 80%", "Office", 80), ("turn the kitchen lights down to 20%", "Kitchen", 20),
        ("set the lights to 40% in the bedroom", "Bedroom", 40), ("dim the bedroom to 30%", "Bedroom", 30),
        ("bedroom lights to 50%", "Bedroom", 50)]

try:
    from hassil import Intents, recognize
    from hassil.intents import TextSlotList
    from hassil.util import merge_dict
    from home_assistant_intents import get_intents
except Exception:                                                # noqa: BLE001
    Intents = None
if Intents is None:
    print("  NOT RUN — checks 1–3 need the platform's matcher: pip install hassil home-assistant-intents")
else:
    import copy
    base = get_intents("en")
    lists = {"area": TextSlotList.from_strings(ROOMS), "name": TextSlotList.from_strings(["Bec's Lamp", "Bedroom TV"]),
             "floor": TextSlotList.from_strings(["Upstairs"])}
    plain = Intents.from_dict(copy.deepcopy(base))
    withp = copy.deepcopy(base)
    import json
    body = vpb.render().split("\n", 1)[1]
    merge_dict(withp, json.loads(body))
    withp = Intents.from_dict(withp)

    def rec(s, I):
        r = recognize(s, I, slot_lists=lists)
        return (r.intent.name, {k: v.value for k, v in r.entities.items()}) if r else None

    misses = [s for s, _, _ in SAID if rec(s, plain) is None]
    ok(len(misses) == len(SAID), "1 · without ProOS's file the platform misses %d of %d everyday sentences" % (len(misses), len(SAID)))
    for s, room, lvl in SAID:
        r = rec(s, withp)
        ok(r and r[0] == "HassLightSet" and r[1].get("area") == room and int(r[1].get("brightness") or -1) == lvl
           and r[1].get("domain") == "light", "2 · %-44s → %s" % ('"' + s + '"', r))
    r = rec("turn on the office lights", withp)
    ok(r and r[0] == "HassTurnOn", "3 · steals nothing: \"turn on the office lights\" is still %s" % (r and r[0]))
    r = rec("set the bedroom lights to blue", withp)
    ok(not r or r[1].get("brightness") is None, "  …and \"set the bedroom lights to blue\" is not brightness (%s)" % (r and r[0]))

# 4 · ProOS's own reading of the match
m = {"match": True, "intent": {"name": "HassLightSet"}, "source": "custom", "file": "en/proos.yaml",
     "details": {"area": {"value": "Bedroom"}, "brightness": {"value": 50}, "domain": {"value": "light"}},
     "targets": {"light.a": {}, "light.b": {}}}
rooms = [("bedroom", "Bedroom", [])]
ok(direct.platform_can_take(m, "set the bedroom lights to 50%", rooms) == "HassLightSet",
   "4 · a match from en/proos.yaml goes to the platform's own agent at once (no AI)")
other = dict(m, file="en/my_house.yaml")
ok(direct.platform_can_take(other, "set the bedroom lights to 50%", rooms) is None,
   "  …the same match from the installer's own file is not ProOS's to act on")

# 5 · the writer
calls = []


class C:
    def _req(self, method, path, body=None):
        calls.append((method, path))
        return {}


with tempfile.TemporaryDirectory() as d:
    a = vpb.write(C(), base=d)
    p = vpb.path_in(d)
    ok(a.get("action") == "written" and os.path.isfile(p) and calls == [("POST", "/api/services/conversation/reload")],
       "5 · written to custom_sentences/en/proos.yaml and the platform asked to re-read its sentences (%s)" % a.get("action"))
    b = vpb.write(C(), base=d)
    ok(b.get("action") == "unchanged" and len(calls) == 1, "  …a second boot changes nothing and asks nothing")
    with open(p, "a", encoding="utf-8") as f:
        f.write("\n")
    with open(p, encoding="utf-8") as f:
        edited = f.read()
    c = vpb.write(C(), base=d)
    with open(p, encoding="utf-8") as f:
        ok(c.get("action") == "kept_edited" and f.read() == edited, "  …a file the installer edited is left alone")

src = open(os.path.join(os.path.dirname(HERE), "server.py"), encoding="utf-8").read()
ok("_vpb.write(_client)" in src and src.index("_vpb.write(_client)") > src.index("_vwx.voice_weather(_client)"),
   "6 · WIRING: Core's boot writes it, beside the other voice sentence writers")
zl = open(os.path.join(os.path.dirname(HERE), "zipfiles.txt"), encoding="utf-8").read().split()
ok("proos/voicephrasebook.py" in zl, "  …and the module ships in the Core zip (zipfiles.txt)")

print("\n%d checks passed, %d failed" % (passed, failed))
sys.exit(1 if failed else 0)
