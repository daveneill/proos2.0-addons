"""HEARD — every sentence and how it was understood (stage 5 of the planned build, 16 Oct 2026).
Run: python3 tests/heard_bench.py

Josh's installers tune by reading what was heard; Pro › Diagnostics › Heard reads /assist/heard. This drives the
record end to end: a real instant-road turn through assist.chat() writes its road and what it matched at the
moment it ran; heard_view() then lists every login's turns since a time, newest first, with names, and a turn
kept before the road was recorded says "not recorded" instead of a guess.
"""
import json
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_heard_")

from proos import assist as A   # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# 1 · the record keeps the road when given one, and nothing when not
A._hist_append({"id": "u1"}, "s", "old sentence", "Done.", None)
time.sleep(0.01)
A._hist_append({"id": "u1"}, "s", "tv off", "Bedroom, TV Off.", {"area_name": "Bedroom"},
               {"road": "instant", "matched": "activity:bedroom_tv_off", "tools": ["room_activity"]})
time.sleep(0.01)
A._hist_append({"id": "u2"}, "s", "make it cosy", "Lights at 30%.", None, {"road": "ai", "tools": ["area_control"]})
rows = [json.loads(l) for l in open(A._hist_path("u1"))]
check("1 · a turn given its road keeps it, word for word", rows[1].get("how"), {"road": "instant", "matched": "activity:bedroom_tv_off", "tools": ["room_activity"]})
check("1 · a turn written without one keeps none (never a guessed road)", "how" in rows[0], False)

# 2 · heard_view: every login, newest first, names, since
h = A.heard_view(0, names={"u1": "Dave", "u2": "Installer"})
check("2 · every login's sentences in one list", h["total"], 3)
check("2 · newest first", [x["said"] for x in h["heard"]], ["make it cosy", "tv off", "old sentence"])
check("2 · each row names who said it (the login's name, not its id)", [x["who"] for x in h["heard"]], ["Installer", "Dave", "Dave"])
check("2 · the room it was said in rides along", h["heard"][1]["where"], "Bedroom")
check("2 · a turn from before roads were recorded says so — never a guess", h["heard"][2]["how"], {"road": "not recorded"})
cut = h["heard"][1]["ts"]
check("2 · since= keeps only what was said at or after it", [x["said"] for x in A.heard_view(cut)["heard"]], ["make it cosy", "tv off"])

# 3 · _how_of reads the runner's own actions: names only, each once
class R:
    actions = [{"tool": "area_control", "target": "bedroom", "action": "turn_on"}, {"tool": "area_control"}, {"tool": "media_play", "query": "adele"}]
check("3 · the tools that ran, by name, each once, never their arguments", A._how_of(R(), "plan", "music"), {"road": "plan", "matched": "music", "tools": ["area_control", "media_play"]})

# 4 · end to end: a real instant-road turn through chat() records its road
A.load_config = lambda: {"provider": "", "api_key": ""}
A._room_contents = lambda *a, **k: None
A.time.sleep = lambda s: None
if hasattr(A, "set_prerender"):
    A.set_prerender(lambda t: None)
A._fire_prerender = lambda t: None
A._sess_save = lambda *a, **k: None


def ws(t, **f):
    if t == "conversation/agent/homeassistant/debug":
        s = " ".join(str(f.get("sentences", [""])[0]).lower().split())
        if s == "turn on the lights in the bedroom":
            return {"results": [{"intent": {"name": "HassTurnOn"}, "match": True, "slots": {"area": "bedroom", "domain": "light"},
                                 "details": {"area": {"name": "area", "value": "Bedroom", "text": "bedroom"}, "domain": {"name": "domain", "value": "light", "text": ""}},
                                 "targets": {}, "sentence_template": "", "unmatched_slots": {}, "source": "builtin"}]}
        return {"results": [{"match": False}]}
    raise RuntimeError(t)


class Box:
    def area_registry(self):
        return [{"area_id": "bedroom", "name": "Bedroom"}]

    def device_registry(self):
        return []

    def entity_registry(self):
        return []

    def snapshot(self, eids):
        return {}

    def _req(self, m, p, b=None):
        return {}


class Pj:
    def load(self):
        return {"areas": {"bedroom": {"area_id": "bedroom", "committed": True}}}


_run = A.ToolRunner.run


def run(self, tool, args):
    self._audit(tool, target=args.get("area_id"))
    return {"ok": True}


A.ToolRunner.run = run
A._direct_cache["rooms"] = (0.0, None)
r = A.chat(Box(), ws, Pj(), {"id": "u3", "is_owner": True}, "turn on the lights",
           where={"area_id": "bedroom", "area_name": "Bedroom", "confidence": "certain"}, session="h1")
A.ToolRunner.run = _run
last = [json.loads(l) for l in open(A._hist_path("u3"))][-1] if os.path.exists(A._hist_path("u3")) else {}
check("4 · a real turn on the instant road (no AI) was answered", r.get("provider"), "direct")
check("4 · …and the record says so: road instant, the tool that ran", ((last.get("how") or {}).get("road"), (last.get("how") or {}).get("tools")), ("instant", ["area_control"]))

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
