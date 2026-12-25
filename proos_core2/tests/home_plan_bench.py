"""THE HOME CATALOGUE ROAD — one AI call, one plan, held to what the home has, learned when it worked — register 858
(the Assist plan, build 6). Run: python3 tests/home_plan_bench.py

DRIVEN: the real homeplan with the platform stood in (the sentence automations ProOS wrote, as the catalogue) and the AI
stood in by its own answer shape; the calls run through a runner stood in. On the box: "lights off and play some jazz in the
office" with the times read from the log, then the same words again in ~150 ms — a MANUAL GATE.
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_hp_"))

from proos import homeplan as H  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


STORE = {
    "/api/config/automation/config/proos_voice_activities": {"variables": {"said": {"script.proos_office_watch_apple_tv": "Office, Apple TV."}}},
    "/api/config/automation/config/proos_voice_apps": {"variables": {"said": {"bedroom|Netflix": {"say": "Bedroom, Netflix.", "area": "bedroom", "app": "Netflix", "device": "media_player.bedroom_tv", "room": "Bedroom"}}}},
    "/api/config/automation/config/proos_voice_favourites": {"variables": {"said": {"office|1": {"say": "Office, Bec's Top 100.", "area": "office", "entity_id": "media_player.office_office", "name": "Bec's Top 100", "media_content_id": "FV:2/16", "media_content_type": "favorite_item_id", "room": "Office"}}}},
}


class Client:
    def _req(self, m, path, body=None):
        if m == "GET":
            if path in STORE:
                return json.loads(json.dumps(STORE[path]))
            raise RuntimeError("HTTP 404")
        if m == "POST":
            STORE[path] = json.loads(json.dumps(body))
        return {}


ROOMS = [("office", "Office"), ("bedroom", "Bedroom")]
SCENES = [("Movie Night", "scene.proos_movie_night")]
cat = H.catalogue(Client(), None, "office", ROOMS, SCENES, has_lights=True, has_covers=False)
check("1 · the catalogue is what the home has, by id, for THIS room: scenes, the room's activities and favourites; another room's apps left out",
      [[s["id"] for s in cat["scenes"]], [a["id"] for a in cat["activities"]], [f["name"] for f in cat["favourites"]], cat["apps"], cat["lights"]],
      [["scene.proos_movie_night"], ["script.proos_office_watch_apple_tv"], ["Bec's Top 100"], [], True])
check("1 · the favourite's play data rides hidden (never sent to the AI)", "_favs" in cat and "FV:2/16" not in H.prompt("x", cat), True)
cat_all = H.catalogue(Client(), None, None, ROOMS, SCENES, has_lights=True)
check("1 · no room known: the whole home, apps included", [a["app"] for a in cat_all["apps"]], ["Netflix"])
check("2 · the AI's whole world is the prompt: the request and the catalogue, a closed set of acts, JSON only",
      ["lights off and jazz" in H.prompt("lights off and jazz", cat), '"search_play"' in H.prompt("x", cat), "Answer ONLY with JSON" in H.prompt("x", cat)], [True, True, True])
check("2 · a follow-up: the last exchange rides along, so 'louder' is read against it (build 7)",
      "Just before this they said 'play pink in the office'" in H.prompt("louder", cat, ("play pink in the office", "Office, pink.")), True)
plan = H.parse('{"do": [{"lights": "off"}, {"search_play": "smooth jazz"}], "say": "Office, lights off, jazz coming."}', cat)
check("3 · a plan parsed: several steps in order (a compound request), the words to say", plan,
      {"do": [{"lights": "off"}, {"search_play": "smooth jazz"}], "say": "Office, lights off, jazz coming."})
check("3 · an id the home hasn't got is refused outright — nothing invented",
      [H.parse('{"do": [{"scene": "scene.made_up"}], "say": "x"}', cat), H.parse('{"do": [{"favourite": "office|9"}]}', cat), H.parse("Sure! I'd turn the lights off.", cat)], [None, None, None])
check("3 · a plan may name another room, but only a real one", [H.parse('{"do": [{"lights": "off", "room": "bedroom"}]}', cat)["do"], H.parse('{"do": [{"lights": "off", "room": "garage"}]}', cat)],
      [[{"lights": "off", "room": "bedroom"}], None])
check("3 · too many steps, a bad volume, an unknown act: refused", [H.parse('{"do": [{"lights":"off"}]*5}', cat), H.parse('{"do": [{"volume": 140}]}', cat), H.parse('{"do": [{"unlock": true}]}', cat)], [None, None, None])
calls = H.calls_for(plan, cat)
check("4 · the plan as the exact tool calls it means — the assistant's own tools, the current room filled in",
      calls, [("area_control", {"area_id": "office", "domain": "light", "action": "turn_off"}), ("music_search_play", {"area_id": "office", "query": "smooth jazz"})])
# RE-PINNED, register 863: the app step carries the DEVICE the instant sentence chose — a launch with no device came back
# "which device?" and was counted as done (seen on the box 14 Oct 10:34)
check("4 · a favourite step carries its play data; an app step the room's app AND its device", [H.calls_for(H.parse('{"do":[{"favourite":"office|1"}]}', cat), cat)[0][1]["media_content_id"],
      H.calls_for(H.parse('{"do":[{"app":"bedroom|Netflix"}]}', cat_all), cat_all)[0]], ["FV:2/16", ("app_launch", {"area_id": "bedroom", "app": "Netflix", "device": "media_player.bedroom_tv"})])
RAN = []


class Runner:
    def run(self, tool, args):
        RAN.append((tool, args))
        return {"ok": True} if tool != "music_search_play" or args["query"] != "nothing" else {"error": "Spotify found nothing for nothing"}


ok, results, needs = H.run_calls(Runner(), calls, lambda d: {"ok": True})
check("5 · the calls run in order through the runner; ok when every one answered", [ok, [t for t, a in RAN], needs], [True, ["area_control", "music_search_play"], None])
ok, results, needs = H.run_calls(Runner(), [("ask", "Which room?")], lambda d: {"ok": True})
check("5 · a plan that asks stops and hands the question back", [ok, needs], [False, ("ask", "Which room?")])
ok, results, needs = H.run_calls(Runner(), [("music_search_play", {"area_id": "office", "query": "nothing"})], lambda d: {"ok": True})
check("5 · a failed step stops the plan with the tool's own words", [ok, results[-1]["result"]["error"]], [False, "Spotify found nothing for nothing"])


class Chooser:
    def run(self, tool, args):
        return {"needs_choice": True, "app": "Netflix", "options": [{"entity_id": "media_player.bedroom_tv", "name": "Bedroom TV"}, {"entity_id": "media_player.bedroom_apple_tv", "name": "Apple TV"}]}


ok, results, needs = H.run_calls(Chooser(), [("app_launch", {"area_id": "bedroom", "app": "Netflix"})], lambda d: {"ok": True})
check("5 · register 863: 'which device?' is NOT done — the plan fails with the question as its reason (14 Oct: it was counted as done, said 'Bedroom, Netflix.', did nothing, and was learned)",
      [ok, results[-1]["result"]["error"]], [False, "Netflix is on Bedroom TV and Apple TV — which one?"])


class Silent:
    def run(self, tool, args):
        return {}


ok, results, needs = H.run_calls(Silent(), [("app_launch", {"area_id": "bedroom", "app": "Netflix", "device": "x"})], lambda d: {"ok": True})
check("5 · an empty answer is not done either", [ok, results[-1]["result"]["error"]], [False, "app launch didn't say it was done"])
check("5 · what counts as done: ok, a question asked, a hand-off", [H.done({"ok": True}), H.done({"asked": True, "say": "which?"}), H.done({"handoff": "platform"}), H.done({"needs_choice": True}), H.done(None)], [True, True, True, False, False])
r = H.learn(Client(), "Lights off and play some jazz in the office", [list(c) for c in calls], "Office, lights off, jazz coming.")
cfg = STORE["/api/config/automation/config/proos_voice_learned"]
check("6 · a plan that worked is learned as an instant sentence: the exact words, the exact calls, the reply at once",
      [r["action"], cfg["triggers"][0]["command"], cfg["actions"][0]["event_data"]["kind"], json.loads(json.dumps(cfg["variables"]["said"]["learned|1"]["steps"]))[0][0]],
      ["written", ["lights off and play some jazz in the office"], "plan", "area_control"])
H.learn(Client(), "lights off and play some jazz in the office", [["area_control", {"x": 1}]], "Office, done.")
cfg = STORE["/api/config/automation/config/proos_voice_learned"]
check("6 · the same words learned again replace the old plan — one sentence, one plan", [len(cfg["triggers"]), cfg["variables"]["said"]["learned|1"]["say"]], [1, "Office, done."])
# register 863: a learned step must be replayable — an app launch names its device; the dud is pruned at boot
STORE["/api/config/automation/config/proos_voice_learned"] = H.learned_config([
    {"text": "Play top 100", "steps": [["favourite", {"media_content_id": "FV:2/16"}]], "say": "Office, playing Bec's Top 100."},
    {"text": "Turn on Netflix in the bedroom", "steps": [["app_launch", {"area_id": "bedroom", "app": "Netflix"}]], "say": "Bedroom, Netflix."}])
pr = H.prune(Client())
cfg = STORE["/api/config/automation/config/proos_voice_learned"]
check("6 · prune: the learned sentence whose app launch names no device is dropped; the favourite stays",
      [pr["action"], pr["dropped"], pr["kept"], [t["command"] for t in cfg["triggers"]]], ["written", ["Turn on Netflix in the bedroom"], 1, [["play top 100"]]])
check("6 · prune again: unchanged (nothing written)", H.prune(Client())["action"], "unchanged")
cfg["variables"]["proos_hash"] = "edited-by-hand"
STORE["/api/config/automation/config/proos_voice_learned"] = cfg
check("6 · a list the installer edited by hand is left alone", H.prune(Client())["action"], "kept_edited")
src = open(os.path.join(ROOT, "proos", "assist.py"), encoding="utf-8").read()
srv = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
# RE-PINNED 1139 (Dave 1 Nov, "yes" to taking the guessing road out): the road is NO LONGER in the turn, and a learned
# sentence is refused, never replayed. Read on his box: it set the Bedroom volume to 100 % on "No 100%", asked which room
# on a room page, and saved its guesses as instant sentences. The module still ships (its catalogue and step checks are
# read by other roads); what now covers the case — the assistant — is pinned in the_guessing_road_is_retired_bench.
check("7 · the plan road is retired from the turn (1139); a learned sentence is refused, never replayed; the module ships",
      ["_planned = _home_plan_turn(" not in src, 'data.get("kind") == "plan"' in srv,
       "learned sentences are retired" in srv,
       "proos/homeplan.py" in open(os.path.join(ROOT, "zipfiles.txt")).read()], [True, True, True, True])
print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
