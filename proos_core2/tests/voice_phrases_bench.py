"""TRIGGER PHRASES FOR SCENES AND ACTIVITIES — "movie time" — register 894 (stage 4 of the planned build, 16 Oct 2026).
Run: python3 tests/voice_phrases_bench.py

DRIVEN: the real voicephrases module with the platform stood in — an entity registry with a scene, a script and a
light, rooms, the platform's automation store and its registry-update call. Seen working is a phrase said to the box
and the scene running, read from Core's log — a MANUAL GATE (done on the box, register 894).
  1  a phrase becomes a bare sentence and a verb sentence; a scene's NAME alone never does
  2  a scene's phrase fires the proos_voice event (Core applies the scene with its companions); a script's runs it
  3  the phrase is written to the platform's own alias field; ProOS keeps no copy
  4  a room's name, or another thing's name or phrase, is refused with the reason; the thing's own phrases are kept
  5  one writer: written once, unchanged the second time, an installer's edit left alone, nothing to say removes it
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_vph_"))

from proos import voicephrases as V  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Box:
    def __init__(self):
        self.ents = [
            {"entity_id": "scene.movie_night", "name": None, "original_name": "Movie Night", "aliases": []},
            {"entity_id": "script.living_room_watch_tv", "name": "Living Room Watch TV", "aliases": []},
            {"entity_id": "light.lounge", "name": "Lounge Lamp", "aliases": ["the big lamp"]},
            {"entity_id": "scene.kitchen", "name": "Kitchen", "aliases": []},
        ]
        self.areas = [{"area_id": "living_room", "name": "Living Room", "aliases": ["lounge"]}]
        self.autos = {}
        self.calls = []

    def entity_registry(self):
        # AS THE PLATFORM DOES: the list leaves aliases out (its partial form) — found on Dave's box 16 Oct
        return [{k: v for k, v in e.items() if k != "aliases"} for e in json.loads(json.dumps(self.ents))]

    def extended(self, eids):
        return {e["entity_id"]: dict(e) for e in json.loads(json.dumps(self.ents)) if e["entity_id"] in eids}

    def area_registry(self):
        return self.areas

    def _req(self, m, path, body=None):
        self.calls.append((m, path))
        if path == "/api/states":
            return [{"entity_id": "scene.movie_night", "attributes": {"friendly_name": "Movie Night"}}]
        if path.startswith("/api/config/automation/config/"):
            k = path.rsplit("/", 1)[1]
            if m == "GET":
                if k not in self.autos:
                    raise RuntimeError("HTTP 404")
                return json.loads(json.dumps(self.autos[k]))
            if m == "POST":
                self.autos[k] = json.loads(json.dumps(body))
                return {"result": "ok"}
            if m == "DELETE":
                self.autos.pop(k, None)
                return {}
        return {}


B = Box()
V._extended = lambda client, eids: client.extended(list(eids or []))   # config/entity_registry/get_entries, stood in


def ws(t, **f):
    assert t == "config/entity_registry/update"
    for e in B.ents:
        if e["entity_id"] == f["entity_id"]:
            e["aliases"] = list(f["aliases"])
    return {}


# 1 · the sentences
check("1 · a phrase is said on its own, and with a verb", V.phrase_sentences("Movie Time"),
      ["movie time", "[please] (turn on|activate|start|run|play|set) [the] movie time [scene]"])
check("1 · nothing has a phrase yet → no automation (a scene's name alone never becomes a bare sentence)",
      V.voice_phrases_config(V.collect(B)), None)

# 3 · set phrases through the one setter → the platform's alias field
st, body = V.set_phrases(B, ws, "scene.movie_night", ["Movie Time", "movie night", "movie time"])
check("3 · the phrases are saved (a repeat dropped)", (st, body.get("phrases")), (200, ["Movie Time", "movie night"]))
check("3 · …to the platform's own alias field", next(e for e in B.ents if e["entity_id"] == "scene.movie_night")["aliases"],
      ["Movie Time", "movie night"])
cfg = B.autos.get("proos_voice_phrases") or {}
check("3 · …and the ONE phrases automation is written", bool(cfg.get("triggers")), True)
trg = cfg["triggers"][0]
check("1 · its trigger is the platform's own sentence trigger, id = the scene",
      (trg["trigger"], trg["id"], "movie time" in trg["command"], "movie night" in trg["command"]),
      ("conversation", "scene.movie_night", True, True))
check("1 · the name alone ('movie night' is ALSO the name here, so it is only there because it was given as a phrase)",
      "kitchen" in json.dumps(cfg), False)

# 2 · what the automation does
ch = cfg["actions"][0]["choose"][0]
check("2 · a scene's phrase fires proos_voice kind scene → Core applies it with its companions",
      (ch["sequence"][0]["event"], ch["sequence"][0]["event_data"]["kind"]), ("proos_voice", "scene"))
check("2 · a script's phrase runs the script (the default branch), exactly as a tap does",
      cfg["actions"][0]["default"][0]["action"], "script.turn_on")
check("2 · it answers in a few words — the thing's name", cfg["variables"]["said"]["scene.movie_night"]["say"], "Movie Night.")
check("2 · an activity answers the way every activity does — the room first (never \"ProOS · Living Room · TV Off.\")",
      V.phrase_said("ProOS \u00b7 Living Room \u00b7 TV Off"), "Living Room, TV Off.")

check("3 · the phrases are found though the registry LIST carries no aliases (read with get_entries)",
      [x[0] for x in V.collect(B)], ["scene.movie_night"])
B.ents.append({"entity_id": "scene.with_null", "name": "Null Kept", "aliases": [None, "old words"]})
V.set_phrases(B, ws, "scene.with_null", ["new words"])
check("3 · the platform's null alias (\"the entity's own name\") is kept, never dropped",
      next(e for e in B.ents if e["entity_id"] == "scene.with_null")["aliases"], [None, "new words"])
V.set_phrases(B, ws, "scene.with_null", [])

# 4 · refusals
check("4 · a room's name is refused, saying why", "room's name" in (V.set_phrases(B, ws, "script.living_room_watch_tv", ["living room"])[1].get("error") or ""), True)
check("4 · …and a room's own alias too", V.set_phrases(B, ws, "script.living_room_watch_tv", ["Lounge"])[0], 409)
st4, b4 = V.set_phrases(B, ws, "script.living_room_watch_tv", ["movie time"])
check("4 · another thing's phrase is refused, naming who has it", (st4, "Movie Night" in (b4.get("error") or "") or "scene.movie_night" in (b4.get("error") or "")), (409, True))
check("4 · a device's alias is refused", V.set_phrases(B, ws, "script.living_room_watch_tv", ["the big lamp"])[0], 409)
check("4 · a light can't be given scene phrases (scenes and activities only)", V.set_phrases(B, ws, "light.lounge", ["x"])[0], 400)
check("4 · a thing not on the box", V.set_phrases(B, ws, "scene.nope", ["x"])[0], 404)
check("4 · keeping a phrase it already has is never refused", V.set_phrases(B, ws, "scene.movie_night", ["Movie Time", "movie night"])[0], 200)

# 5 · the one writer
st5, b5 = V.set_phrases(B, ws, "script.living_room_watch_tv", ["tv time"])
check("5 · a second thing's phrase joins the same automation", sorted(t["id"] for t in B.autos["proos_voice_phrases"]["triggers"]),
      ["scene.movie_night", "script.living_room_watch_tv"])
check("5 · nothing changed → unchanged", V.voice_phrases(B).get("action"), "unchanged")
B.autos["proos_voice_phrases"]["alias"] = "Edited by the installer"
check("5 · an installer's edit is left alone", V.voice_phrases(B).get("action"), "kept_edited")
B.autos.pop("proos_voice_phrases")
V.set_phrases(B, ws, "scene.movie_night", [])
V.set_phrases(B, ws, "script.living_room_watch_tv", [])
check("5 · every phrase cleared → nothing written", "proos_voice_phrases" in B.autos, False)

# 6 · Core's side: the event is handled by the one scene apply path (spelling — the handler lives in main())
SRC = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("6 · (spelling) a kind=scene voice event runs assist.apply_scene — the dashboard tap's path",
      'data.get("kind") == "scene"' in SRC and "_assist.apply_scene(_client, _ws_call, project, _ma, data.get(\"entity_id\")" in SRC)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
