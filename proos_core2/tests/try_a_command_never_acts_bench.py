"""PRO'S TRY A COMMAND: WHICH ROAD, WHAT IT WOULD DO — AND NOTHING IS SWITCHED — register 736.
Run: python3 tests/try_a_command_never_acts_bench.py

Dave's design, 9 Oct 2026 (stage A, step 6): the installer types what someone would say and sees whether it
is instant or goes to the AI, and what it would do. DRIVEN: assist.try_it over the platform's recogniser
stood in with the box's own verbatim answers (register 734); every service call, every agent call and every
tool run is a failure here — a dry run that acts is not a dry run.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_try_")

from proos import assist as A  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


ACTED = []
A.load_config = lambda: {"provider": "", "api_key": ""}
A.ToolRunner.run = lambda self, n, a: ACTED.append(("run", n)) or {}
A.ToolRunner.t_scenes_list = lambda self, a: {"scenes": []}

HEARD = {
    "turn off the family room": {"intent": {"name": "HassTurnOff"}, "slots": {"name": "family room"},
                                 "details": {"name": {"name": "name", "value": "Family Room", "text": "family room"}},
                                 "targets": {"media_player.family_room_family_room": {"matched": True}}, "match": True,
                                 "sentence_template": "<turn> off [<the>] {name}", "source": "builtin"},
    "turn off the bedroom tv": {"match": True, "source": "trigger", "sentence_template": "turn off [the] bedroom tv"},
    "what time is it": {"intent": {"name": "HassGetCurrentTime"}, "slots": {}, "details": {}, "targets": {}, "match": True,
                        "sentence_template": "what time is it [[right] now]", "source": "builtin"},
    "play something relaxing in the office": {"intent": {"name": "HassMediaSearchAndPlay"},
                                              "slots": {"search_query": "something relaxing", "area": "office"},
                                              "details": {"search_query": {"name": "search_query", "value": "something relaxing"},
                                                          "area": {"name": "area", "value": "Office"}},
                                              "targets": {}, "match": True, "source": "builtin"},
    "turn on the siren": {"intent": {"name": "HassTurnOn"}, "slots": {}, "details": {}, "targets": {}, "match": False,
                          "unmatched_slots": {"name": "siren"}, "source": "builtin"},
}


def ws(t, **f):
    if t == "conversation/agent/homeassistant/debug":
        return {"results": [HEARD.get(f["sentences"][0])]}
    ACTED.append(("ws", t))
    raise AssertionError("a dry run sent %s" % t)


class Box:
    def area_registry(self):
        return [{"area_id": "family_room", "name": "Family Room"}, {"area_id": "office", "name": "Office"}]

    def _req(self, method, path, payload=None):
        ACTED.append((method, path))
        return {}


class P:
    def load(self):
        return {"areas": {"family_room": {"d": 1}, "office": {"d": 1}}}


def t(text):
    A._direct_cache["rooms"] = (0.0, None)
    A._direct_cache["scenes"] = (0.0, None)
    return A.try_it(Box(), ws, P(), {"id": "u", "is_owner": True}, text)


r = t("turn off the family room")
check("1 · 'turn off the family room': instant, ProOS's own room off", (r["road"], r["by"], r["detail"]["tool"]), ("instant", "ProOS", "room_off"))
check("1 · …and what it would say", r["says"] in ("Family Room, off.", "Family Room is off."))
r = t("turn off the bedroom tv")
check("2 · an activity's sentence: instant, named by its sentence", (r["road"], r["by"]), ("instant", "Activity sentence"))
r = t("what time is it")
check("3 · a reading: instant, the built-in agent (never the platform's name on the glass)", (r["road"], r["by"]), ("instant", "Built-in sentences"))
r = t("play something relaxing in the office")
check("4 · music: instant, ProOS's one-step search and play", (r["road"], r["detail"]["tool"]), ("instant", "music_search_play"))
r = t("turn on the siren")
check("5 · the siren: not instant (hidden from voice), and why", (r["road"], r["why"]), ("ai", "no sentence on this box matches it"))
check("5 · …and it says when there is no AI key to answer it", r["ai_ready"], False)
r = t("what should I cook tonight")
check("6 · free speech goes to the AI", r["road"], "ai")
check("7 · NOTHING WAS SWITCHED: no tool ran, no service was called, the agent was never asked", ACTED, [])
check("8 · an empty box asks for a sentence", t("")["error"], "type a sentence")
srv = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("READ · Core serves it to Pro, signed in only", 'if parts == ["assist", "tryit"]:' in srv and "_assist.try_it(" in srv)
pro = open(os.path.join(HERE, "..", "apps", "pro.html"), encoding="utf-8").read()
check("READ · Pro's Assist page has the Try a Command box, calling it", "Try a Command" in pro and "/assist/tryit" in pro)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
