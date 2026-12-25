"""EVERY COMMITTED ACTIVITY HAS ITS OWN INSTANT SENTENCES — register 733.
Run: python3 tests/every_activity_has_its_sentences_bench.py

Dave, 9 Oct 2026 (design stage A, step 4): "everything the installer commissions in Pro automatically
becomes an instant voice command, like Josh". Read on his box: activities are scripts named
"ProOS · Bedroom · Watch Apple TV" (Bedroom: Display On, TV Off, Watch Apple TV, Watch TV; Family Room:
Display On, TV Off, Watch TV), which no built-in sentence can say.

DRIVEN: project.voice_activities over a platform stood in (its automation config endpoint recorded),
the stored activities as activities_status serves them, and direct.platform_can_take for the
platform's recognition of a sentence trigger.
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_vact_"))

from proos import project as P  # noqa: E402
from proos import direct as D  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


def A(room_slug, key, label, kind):
    eid = "script.proos_%s_%s" % (room_slug, key)
    return {"entity_id": eid, "object_id": eid[7:], "label": label, "kind": kind}


ACTS = {
    "bedroom": [A("bedroom", "display_on", "Display On", "display_on"), A("bedroom", "tv_off", "TV Off", "tv_off"),
                A("bedroom", "watch_apple_tv", "Watch Apple TV", "watch_source"),
                A("bedroom", "watch_tv", "Watch TV", "watch_tv")],
    "family_room": [A("family_room", "watch_tv", "Watch TV", "watch_tv"),
                    A("family_room", "tv_off", "TV Off", "tv_off")],
    "office": [A("office", "watch_tv", "Watch TV", "watch_tv")],
}
P.activities_status = lambda client, project, area: {"activities": list(ACTS.get(area, []))}
PROJECT = {"areas": {"bedroom": {"committed": True, "display": "media_player.bedroom_tv"},
                     "family_room": {"committed": True, "display": "media_player.family_room_tv"},
                     "office": {"committed": False, "display": "media_player.office_tv"},   # not committed
                     "study": {"committed": True}}}                                        # no display


class Box:
    def __init__(self):
        self.store, self.calls = None, []

    def area_registry(self):
        return [{"area_id": "bedroom", "name": "Bedroom"}, {"area_id": "family_room", "name": "Family Room"},
                {"area_id": "office", "name": "Office"}]

    def _req(self, method, path, payload=None):
        if path != "/api/config/automation/config/proos_voice_activities":
            raise RuntimeError("HTTP 404: not found")      # the not-set-up sentences (897) are their own bench, below
        self.calls.append((method, path))
        if method == "GET":
            if self.store is None:
                raise RuntimeError("HTTP 404: not found")
            return json.loads(json.dumps(self.store))
        if method == "POST":
            self.store = json.loads(json.dumps(payload))
            return {"result": "ok"}
        if method == "DELETE":
            self.store = None
            return {"result": "ok"}


box = Box()
out = P.voice_activities(box, PROJECT)
check("1 · written to the platform as one automation", (out.get("action"), [c[0] for c in box.calls]), ("written", ["GET", "POST"]))
cfg = box.store or {}
trig = {t["id"]: t for t in cfg.get("triggers") or []}
check("1 · triggered by the platform's own conversation trigger", {t["trigger"] for t in trig.values()}, {"conversation"})
check("1 · every committed room's activities, and only those (no uncommitted Office, no room without a display)",
      sorted(trig), sorted(a["entity_id"] for a in ACTS["bedroom"] + ACTS["family_room"]))
check("2 · 'watch apple tv in the bedroom' and 'bedroom watch apple tv'",
      trig["script.proos_bedroom_watch_apple_tv"]["command"], ["watch apple tv in [the] bedroom", "[the] bedroom watch apple tv"])
check("2 · TV Off carries the ways people say it",
      trig["script.proos_family_room_tv_off"]["command"],
      ["tv off in [the] family room", "[the] family room tv off", "turn [the] tv off in [the] family room",
       "turn off [the] tv in [the] family room", "turn [the] family room tv off", "turn off [the] family room tv"])
check("2 · each sentence belongs to one activity only",
      len([s for t in trig.values() for s in t["command"]]), len({s for t in trig.values() for s in t["command"]}))
_twin = P.voice_activities_config([("Bedroom", [A("bedroom", "watch_tv", "Watch TV", "watch_tv"),
                                                A("bedroom", "watch_tv_2", "Watch TV", "watch_tv")])])
check("2 · two activities with the same words: the sentence goes to the first only, never both",
      [t["id"] for t in _twin["triggers"]], ["script.proos_bedroom_watch_tv"])
check("3 · it runs the activity's own script (what a tap does)",
      cfg["actions"][0], {"action": "script.turn_on", "target": {"entity_id": "{{ trigger.id }}"}})
check("3 · …and answers in a few words, the room first",
      (cfg["variables"]["said"]["script.proos_bedroom_watch_apple_tv"], cfg["variables"]["said"]["script.proos_bedroom_tv_off"],
       cfg["actions"][1]), ("Bedroom, Apple TV.", "Bedroom, TV Off.", {"set_conversation_response": "{{ said[trigger.id] }}"}))
check("3 · several at once never queue behind each other", cfg.get("mode"), "parallel")
# 4 · unchanged: nothing written
box.calls = []
check("4 · a second start with nothing changed writes nothing",
      (P.voice_activities(box, PROJECT).get("action"), box.calls), ("unchanged", [("GET", "/api/config/automation/config/proos_voice_activities")]))
# 5 · a new activity: rewritten
ACTS["family_room"].append(A("family_room", "watch_apple_tv", "Watch Apple TV", "watch_source"))
box.calls = []
r = P.voice_activities(box, PROJECT)
check("5 · a newly commissioned activity is added", (r.get("action"), "script.proos_family_room_watch_apple_tv" in
      {t["id"] for t in box.store["triggers"]}), ("written", True))
# 6 · installer edit protected
box.store["triggers"][0]["command"].append("telly time")
box.calls = []
ACTS["bedroom"].pop(0)
r = P.voice_activities(box, PROJECT)
check("6 · an installer's edit in the platform is never overwritten", (r.get("action"), [c[0] for c in box.calls]), ("kept_edited", ["GET"]))
# 7 · nothing left: an unedited one is removed
box.store = None
P.voice_activities(box, PROJECT)
saved = dict(ACTS)
for k in ACTS:
    ACTS[k] = []
box.calls = []
r = P.voice_activities(box, PROJECT)
check("7 · no activities at all: ProOS's own unedited sentences are removed", (r.get("action"), box.store), ("removed", None))
ACTS.update(saved)
# 8 · names a template cannot hold
check("8 · template characters never reach the platform (a label like 'Watch [Kids] TV')",
      P.activity_sentences("Ryan's Room", "Watch (Kids) TV | x"), ["watch kids tv x in [the] ryan's room", "[the] ryan's room watch kids tv x"])
check("8 · an unnamed room or activity gets no sentence", (P.activity_sentences("", "Watch TV"), P.activity_sentences("Bedroom", "")), ([], []))
# 9 · the fast road takes the platform's sentence trigger
rec = {"match": True, "source": "trigger", "sentence_template": "watch apple tv in [the] bedroom"}
check("9 · the platform's recognition of a sentence trigger goes to its agent at once", D.platform_can_take(rec, "watch apple tv in the bedroom"), "trigger")
check("9 · …but a near miss (fuzzy) does not", D.platform_can_take(dict(rec, fuzzy_match=True), "watch apple tv in the bedrom"), None)
check("9 · 'turn off the bedroom tv' is no longer the TV alone: the trigger wins before the built-in sentence",
      D.platform_can_take({"match": True, "source": "trigger"}, "turn off the bedroom tv"), "trigger")
# READ
srv = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
i_gen, i_va = srv.find('project.generate_committed(_client, saved'), srv.find('project.voice_activities(_client, saved)')
check("commissioning writes the sentences, after the activities are generated", -1 < i_gen < i_va)
check("Core writes them at every start, and logs what it did",
      "_va = project.voice_activities(_client, project.load())" in srv and '"voice_activities"' in srv)

# 10 · REGISTER 897 (seen on the box 16 Oct: "watch apple tv in the family room" got the platform's "not aware of any
# device called…" — the room's Apple TV is in the room but not one of its sources): ProOS says why, and does nothing
class Box2:
    def __init__(self):
        self.store = {}

    def device_registry(self):
        return [{"id": "d_atv", "area_id": "family_room"}, {"id": "d_sh", "area_id": "family_room"},
                {"id": "d_batv", "area_id": "bedroom"}, {"id": "d_sonos", "area_id": "family_room"}]

    def entity_registry(self):
        return [{"entity_id": "media_player.family_room_apple_tv", "device_id": "d_atv", "platform": "apple_tv", "name": None,
                 "original_name": "Family Room Apple TV"},
                {"entity_id": "media_player.family_room_shield", "device_id": "d_sh", "platform": "androidtv_remote",
                 "name": "Family Room Shield ", "original_name": None},
                {"entity_id": "media_player.bedroom_apple_tv", "device_id": "d_batv", "platform": "apple_tv",
                 "original_name": "Bedroom Apple TV"},
                {"entity_id": "media_player.family_room_sonos", "device_id": "d_sonos", "platform": "sonos", "original_name": "Family Room"}]

    def _req(self, method, path, payload=None):
        if path == "/api/states":
            return []
        k = path.rsplit("/", 1)[1]
        if method == "GET":
            if k not in self.store:
                raise RuntimeError("HTTP 404")
            return json.loads(json.dumps(self.store[k]))
        if method == "POST":
            self.store[k] = json.loads(json.dumps(payload))
            return {}
        if method == "DELETE":
            self.store.pop(k, None)
            return {}


PROJ2 = {"areas": {"family_room": {"committed": True, "display": "media_player.family_room_tv", "sources": [],
                                   "audio": ["media_player.family_room_sonos"]},
                   "bedroom": {"committed": True, "display": "media_player.bedroom_tv", "sources": ["media_player.bedroom_apple_tv"]}}}
b2 = Box2()
names2 = {"family_room": "Family Room", "bedroom": "Bedroom"}
miss = P.missing_sources(b2, PROJ2, names2)
check("10 · a video source in the room but not one of its sources is found, named without the room's name",
      sorted(miss), [("Family Room", "Apple TV", "media_player.family_room_apple_tv"), ("Family Room", "Shield", "media_player.family_room_shield")])
check("10 · a committed source (the Bedroom's Apple TV) and a speaker are never listed",
      [m for m in miss if "bedroom" in m[2] or "sonos" in m[2]], [])
r = P.voice_missing(b2, PROJ2, names2)
cfg2 = b2.store.get("proos_voice_not_set_up") or {}
t2 = {t["id"]: t for t in cfg2.get("triggers") or []}
check("10 · written as ProOS's own automation", r.get("action"), "written")
check("10 · 'watch apple tv in the family room' is a sentence there",
      "watch apple tv in [the] family room" in t2["media_player.family_room_apple_tv|family room"]["command"], True)
check("10 · it does NOTHING but answer, in words that say why and where to fix it",
      (cfg2["actions"], cfg2["variables"]["said"]["media_player.family_room_apple_tv|family room"]),
      ([{"set_conversation_response": "{{ said[trigger.id] }}"}],
       "The Family Room's Apple TV isn't set up as a source — add it to the room in Pro."))
check("10 · a sentence an activity already has is never taken (the activity acts)",
      P.voice_missing_config([("Bedroom", "Apple TV", "media_player.x")], taken={"watch apple tv in [the] bedroom"})["triggers"][0]["command"],
      ["[the] bedroom watch apple tv", "apple tv in [the] bedroom"])
PROJ2["areas"]["family_room"]["sources"] = ["media_player.family_room_apple_tv", "media_player.family_room_shield"]
check("10 · once both are commissioned, nothing to say: ProOS's own sentences are removed",
      (P.voice_missing(b2, PROJ2, names2).get("action"), "proos_voice_not_set_up" in b2.store), ("removed", False))

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
