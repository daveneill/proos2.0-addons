"""THE FAST ROAD RECOGNISES WITH THE PLATFORM'S OWN SENTENCES — Dave's rulings of
5 Oct 2026 ("replace it now"; "act instantly only when the room is certain").
Run: python3 tests/fast_road_platform_bench.py

The platform's recogniser is stood in for by tests/fixtures/platform_sentences.py,
which returns the platform's own result shape. BEHAVIOUR:
 1. each platform intent maps to ONE of Assist's own tools, with exact arguments
 2. a room named in the sentence acts; the room the person is in acts ONLY when it is
    CERTAIN; a guessed room is a miss, so Assist asks which room
 3. a room ProOS hasn't commissioned, a named device, a question, two instructions,
    no match, a fuzzy match, a custom sentence: all misses — the full Assist answers
 4. a scene is matched by the platform's own target, never by a near name
 5. every hit names a tool the model also drives, and says its sentence from the one
    phrasebook
 6. driven through chat(): the platform's recognition runs the tool with no model; no
    platform connection means no fast road
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "fixtures"))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_fast_"))
from proos import assist as A  # noqa: E402
from proos import direct as D  # noqa: E402
import platform_sentences as PS  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


ROOMS = [("kitchen", "Kitchen"), ("office", "Office"), ("study", "Study"), ("bedroom", "Bedroom")]
AREAS = ["Kitchen", "Office", "Study", "Bedroom", "Garage"]          # Garage: not commissioned
SCENES = [("Movie", "scene.movie"), ("Good Night", "scene.good_night")]
CERTAIN = {"area_id": "office", "area_name": "Office", "confidence": "certain"}
GUESS = {"area_id": "office", "area_name": "Office", "confidence": "probable"}


def R(t, where=None, rooms=ROOMS, scenes=SCENES):
    return D.resolve_platform(PS.recognise(t, AREAS, scenes), t, where, rooms, scenes)


# 1
MUST = [
    ("turn the kitchen off", "room_off", {"area_id": "kitchen"}),
    ("kitchen on", "room_on", {"area_id": "kitchen"}),
    ("kitchen lights off", "area_control", {"area_id": "kitchen", "domain": "light", "action": "turn_off"}),
    ("lights on in the bedroom", "area_control", {"area_id": "bedroom", "domain": "light", "action": "turn_on"}),
    ("set the volume to 30 in the study", "room_volume", {"area_id": "study", "action": "set", "level": 30}),
    ("turn the office down", "room_volume", {"area_id": "office", "action": "down"}),
    ("office volume up", "room_volume", {"area_id": "office", "action": "up"}),
    ("mute the kitchen", "room_volume", {"area_id": "kitchen", "action": "mute"}),
    ("unmute the office", "room_volume", {"area_id": "office", "action": "unmute"}),
    ("pause the office", "room_media", {"area_id": "office", "action": "pause"}),
    ("next in the study", "room_media", {"area_id": "study", "action": "next"}),
    ("movie", "scene_apply", {"scene_entity_id": "scene.movie"}),
]
for text, tool, args in MUST:
    got = R(text) or {}
    check("1 · %-36s → %s" % ('"' + text + '"', tool), (got.get("tool"), got.get("args")), (tool, args))

# 2
check("2 · the room the person is in acts when it is CERTAIN", (R("lights off", CERTAIN) or {}).get("args"),
      {"area_id": "office", "domain": "light", "action": "turn_off"})
check("2 · a GUESSED room is a miss — Assist asks which room", R("lights off", GUESS), None)
check("2 · no room at all is a miss", R("lights off", None), None)
check("2 · a room named in the sentence wins over where the person is",
      (R("kitchen lights off", CERTAIN) or {}).get("args", {}).get("area_id"), "kitchen")

# 3
for miss in ("turn the garage off", "what is playing in the office?", "turn the kitchen off and mute the office",
             "make the office warmer", "the kitchen"):
    check("3 · miss → the full Assist: %r" % miss, R(miss), None)
rec = PS.recognise("turn the kitchen off", AREAS)
check("3 · a fuzzy match is a miss", D.resolve_platform(dict(rec, fuzzy_match=True), "turn the kitchen off", None, ROOMS, ()), None)
check("3 · a custom sentence is a miss", D.resolve_platform(dict(rec, source="custom"), "turn the kitchen off", None, ROOMS, ()), None)
check("3 · an incomplete match is a miss", D.resolve_platform(dict(rec, match=False), "turn the kitchen off", None, ROOMS, ()), None)
named = {"intent": {"name": "HassTurnOff"}, "slots": {"name": "Kitchen Lamp"}, "match": True, "source": "builtin",
         "details": {"name": {"value": "Kitchen Lamp"}}, "targets": {"light.kitchen_lamp": {"matched": True}}}
check("3 · a named device is Assist's judgement, not the fast road's", D.resolve_platform(named, "kitchen lamp off", CERTAIN, ROOMS, ()), None)
check("3 · nothing recognised is a miss", D.resolve_platform(None, "x", CERTAIN, ROOMS, ()), None)

# 4
near = {"intent": {"name": "HassTurnOn"}, "slots": {"name": "Movies"}, "match": True, "source": "builtin",
        "details": {"name": {"value": "Movies"}}, "targets": {"scene.movie_night": {"matched": True}}}
check("4 · a scene the home doesn't have by that target is a miss", D.resolve_platform(near, "movies", None, ROOMS, SCENES), None)

# 5
tools = {t["name"] for t in A.TOOLS}
hits = [R(t) for t, _, _ in MUST]
check("5 · every hit names a tool the model drives", all(h and h["tool"] in tools for h in hits))
D._LAST.update({"area": None, "ts": 0.0})
check("5 · and says it from the one phrasebook", (R("turn the kitchen off") or {}).get("say") in {"Kitchen, off.", "Kitchen is off."})


# 6
class _P:
    def load(self):
        return {"areas": {a: {"committed": True} for a, _ in ROOMS}}


class _C:
    def area_registry(self):
        return [{"area_id": a, "name": n} for a, n in ROOMS]

    def entity_registry(self):
        return []

    def device_registry(self):
        return []

    def snapshot(self, x):
        return {}

    def _req(self, *a, **k):
        return []


RAN = []
A.ToolRunner.run = lambda self, name, args: (RAN.append((name, dict(args))) or {"ok": True})
A.load_config = lambda: {"provider": "claude", "api_key": "k", "model": "m"}
_model = []
A._chat_claude = lambda *a, **k: (_model.append(1) or ("model answer", []))
if hasattr(A, "_direct_cache"):
    A._direct_cache["rooms"] = (0.0, None)
    A._direct_cache["scenes"] = (0.0, None)
out = A.chat(_C(), PS.ws_call_for(AREAS, SCENES), _P(), {"id": "u", "is_owner": True}, "turn the kitchen off")
check("6 · through chat(): the platform's recognition runs the tool", RAN[:1], [("room_off", {"area_id": "kitchen"})])
check("6 · …with no model round trip", (out.get("provider"), _model), ("direct", []))
RAN.clear()
try:
    A.chat(_C(), None, _P(), {"id": "u2", "is_owner": True}, "turn the kitchen off")
except Exception:                                                # noqa: BLE001
    pass
check("6 · no platform connection: no fast road", [r for r in RAN if r[0] == "room_off"], [])

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
