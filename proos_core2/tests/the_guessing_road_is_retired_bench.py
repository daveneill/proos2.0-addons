"""THE GUESSING ROAD IS RETIRED — and the guesses it saved are gone — register 1139 (1 Nov 2026).
Run: python3 tests/the_guessing_road_is_retired_bench.py

Dave 11:04 "yes" (take the guessing road out). READ ON HIS BOX: the plan road (858) answered "No 100%" with the Bedroom
volume at 100 %; "Turn Beck's Lamp off" on the Bedroom page with "Which room is Beck's Lamp in?"; it cost ~2.2 s before
every AI answer it handed on (1135); and it SAVED its guesses as instant sentences (863) — "No 100%" → Bedroom volume
100 %, "All of them" → every light in the house on, "Turn on" → Office lights on, "And a lot of" → Office lights off,
"Turn it up a bit" → always the Office. Those were live on the mic until switched off by hand at 11:0x.

DRIVEN: assist.chat() end to end with an AI key set and the assistant stood in (records that it had the turn); the plan
road stood in to record if it is ever asked; the recogniser answers no match (the box's answer for "No 100%").
  1. "No 100%" on the Bedroom page: the plan road is never asked; the assistant has the turn; nothing ran on the way
  2. "turn the bedroom lights on" — an exact sentence — is still instant (the exact roads are untouched)
  3. Core's boot retires ProOS's learned-sentence automation (want None through the one writer); a learned sentence an
     installer kept is refused when it fires, never replayed
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_noplan_")

from proos import assist as A   # noqa: E402
from proos import direct as D   # noqa: E402

passed = failed = 0


def ok(c, m):
    global passed, failed
    if c:
        passed += 1
        print("  ok  " + m)
    else:
        failed += 1
        print("  FAIL " + m)


A.load_config = lambda: {"provider": "openai", "api_key": "test", "model": "m"}
A._room_contents = lambda *a, **k: None
A.time.sleep = lambda s: None
A._fire_prerender = lambda t: None
A._hist_append = lambda *a, **k: None
A._sess_save = lambda *a, **k: None
PLANNED, AI, RAN = [], [], []
A._home_plan_turn = lambda *a, **k: PLANNED.append(a[4] if len(a) > 4 else a) or {"reply": "guessed"}


def _ai(*a, **k):
    AI.append(True)
    return {"reply": "the assistant answered", "actions": [], "trace": [], "timing": {"rounds": 1}, "provider": "openai"}


for _n in ("_chat_openai", "_openai_turn", "_turn_openai", "_chat_provider"):
    if hasattr(A, _n):
        setattr(A, _n, _ai)
LIGHTS = {"intent": {"name": "HassTurnOn"}, "slots": {"area": "bedroom", "domain": "light"},
          "details": {"area": {"value": "Bedroom"}, "domain": {"value": "light"}}, "targets": {}, "match": True,
          "source": "builtin"}


def ws(t, **f):
    if t == "conversation/agent/homeassistant/debug":
        s = " ".join(str(f.get("sentences", [""])[0]).lower().split())
        return {"results": [LIGHTS if s == "turn the bedroom lights on" else {"match": False}]}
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


class P:
    def load(self):
        return {"areas": {"bedroom": {"area_id": "bedroom", "committed": True}}}


_run = A.ToolRunner.run


def run(self, tool, args):
    RAN.append((tool, dict(args)))
    return {"ok": True}


def turn(text):
    PLANNED[:], AI[:], RAN[:] = [], [], []
    A._direct_cache["rooms"] = (0.0, None)
    D._LAST.update({"area": None, "ts": 0.0})
    A._LAST_TARGET.clear()
    A.ToolRunner.run = run
    try:
        return A.chat(Box(), ws, P(), {"id": "u", "name": "Dave", "is_owner": True}, text,
                      where={"area_id": "bedroom", "area_name": "Bedroom", "confidence": "certain"}, session="s")
    except Exception as e:                                       # noqa: BLE001
        return {"error": str(e)}
    finally:
        A.ToolRunner.run = _run


r = turn("No 100%")
ok(PLANNED == [], "1 · 'No 100%' on the Bedroom page: the guessing road is never asked")
ok(RAN == [], "  …nothing ran on the way to the assistant (was: Bedroom volume 100 %)")
r = turn("turn the bedroom lights on")
ok(RAN == [("area_control", {"area_id": "bedroom", "domain": "light", "action": "turn_on"})] and PLANNED == [],
   "2 · an exact sentence is still instant (%s)" % RAN)

srv = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
src = open(os.path.join(ROOT, "proos", "assist.py"), encoding="utf-8").read()
ok("_home_plan_turn(runner, client" not in src.split("def chat(", 1)[1], "3 · the turn no longer calls the plan road at all")
ok("voice_write(_client, _hpl.VOICE_LEARNED_ID, None)" in srv, "  …Core's boot retires ProOS's learned-sentence automation (the one writer, want None)")
from proos import project as PJ  # noqa: E402
calls = []


class C2:
    def _req(self, m, p, b=None):
        calls.append((m, p))
        if m == "GET":
            cfg = {"id": "proos_voice_learned", "variables": {"said": {}}}
            cfg["variables"]["proos_hash"] = PJ._voice_hash(cfg)
            return cfg
        return {}


res = PJ.voice_write(C2(), "proos_voice_learned", None)
ok(res.get("action") == "removed" and ("DELETE", "/api/config/automation/config/proos_voice_learned") in calls,
   "  …driven: ProOS's own copy is removed (%s)" % res.get("action"))
seg = srv.split('elif data.get("kind") == "plan":', 1)[1].split("elif data.get", 1)[0]
ok("learned sentences are retired" in seg and "run_calls" not in seg, "  …and one an installer kept is refused when it fires, never replayed")

print("\n%d checks passed, %d failed" % (passed, failed))
sys.exit(1 if failed else 0)
