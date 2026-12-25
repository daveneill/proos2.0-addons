"""HOUSE RULES ARE KEPT — told once, by anyone, followed on every road — register 1137 (1 Nov 2026).
Run: python3 tests/house_rules_are_kept_bench.py

Dave 10:07 "it doesnt learn I told it before not to do something and it said it leared but then did it"; 10:31 "it can
NOT make mistakes if it does then it does remember what it did wrong". READ ON THE BOX (Heard, 9:44–9:47): "If I say
lamps I mean only lamps" → memory_set (one person only, and only the AI reads it); then "Turn lamps on" on the Bedroom
page → the instant road ("turn lamps on in the Bedroom" is the platform's HassTurnOn, all lights — its <light> rule is
"light|lights|lighting|lamp|lamps") → every Bedroom light. The platform keeps no memory of what anyone told its
assistant, so the rule is ProOS's: the same store, a key for the home.

DRIVEN: assist.chat() end to end (no AI key: only the quick roads can act), the recogniser stood in with the box's own
answers, Assist's tools recorded; the real memory_set.
  1. before any rule: "turn lamps on" on the Bedroom page switches every Bedroom light (the defect, as on the box)
  2. Dave tells it, as a house rule with its words; a rule with no words is refused (it could never be applied)
  3. ANOTHER person (the dashboard and Pro are two people to Assist) says "turn lamps on": no quick road takes it —
     nothing runs, the recogniser is not even asked; "turn the lamp off" too (lamp ~ lamps)
  4. "turn on the lights" is not covered by that rule — still instant
  5. every person's turn carries the home's rules to the AI; the memory page shows them
  6. forgotten → the quick road is back (a forget is real)
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_rules_")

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


A.load_config = lambda: {"provider": "", "api_key": ""}
A._room_contents = lambda *a, **k: None
A.time.sleep = lambda s: None
A._fire_prerender = lambda t: None
A._hist_append = lambda *a, **k: None
A._sess_save = lambda *a, **k: None


def _b(intent, match, area=None, domain=None):
    d, sl = {}, {}
    if area:
        d["area"] = {"name": "area", "value": area, "text": area.lower()}
        sl["area"] = area.lower()
    if domain:
        d["domain"] = {"name": "domain", "value": domain, "text": ""}
        sl["domain"] = domain
    return {"intent": {"name": intent}, "slots": sl, "details": d, "targets": {}, "match": match,
            "sentence_template": "", "unmatched_slots": {}, "source": "builtin"}


BOX = {"turn lamps on": _b("HassTurnOn", False, domain="light"),
       "turn lamps on in the bedroom": _b("HassTurnOn", True, "Bedroom", "light"),
       "turn the lamp off": _b("HassTurnOff", False, domain="light"),
       "turn the lamp off in the bedroom": _b("HassTurnOff", True, "Bedroom", "light"),
       "turn on the lights": _b("HassTurnOn", False, domain="light"),
       "turn on the lights in the bedroom": _b("HassTurnOn", True, "Bedroom", "light")}
ASKED, RAN = [], []


def ws(t, **f):
    if t == "conversation/agent/homeassistant/debug":
        s = " ".join(str(f.get("sentences", [""])[0]).lower().split())
        ASKED.append(s)
        return {"results": [BOX.get(s, {"match": False})]}
    if t == "conversation/process":
        return {"response": {"response_type": "error", "speech": {"plain": {"speech": "no"}}, "data": {}}}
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


DAVE = {"id": "dave_app", "name": "Dave", "is_owner": True}
OTHER = {"id": "dave_pro", "name": "Dave", "is_owner": True}


def turn(text, user=OTHER, session="s"):
    ASKED[:], RAN[:] = [], []
    A._direct_cache["rooms"] = (0.0, None)
    D._LAST.update({"area": None, "ts": 0.0})
    A._LAST_TARGET.clear()
    A.ToolRunner.run = run
    try:
        return A.chat(Box(), ws, P(), user, text, where={"area_id": "bedroom", "area_name": "Bedroom", "confidence": "certain"},
                      session=session)
    finally:
        A.ToolRunner.run = _run


ALL_ON = ("area_control", {"area_id": "bedroom", "domain": "light", "action": "turn_on"})
turn("turn lamps on")
ok(RAN == [ALL_ON], "1 · before any rule: 'turn lamps on' switches EVERY Bedroom light — the defect as seen on the box (%s)" % RAN)

runner = A.ToolRunner(Box(), ws, P(), DAVE)
bad = runner.t_memory_set({"fact": "lamps means only the lamps", "house": True})
ok("error" in bad, "2 · a house rule with no words is refused — it could never be applied (%s)" % bad.get("error", "")[:50])
good = runner.t_memory_set({"fact": "'lamps' means only the lamps (Bec's Lamp, Dave's Lamp) — never the main light",
                            "house": True, "words": ["lamp", "Lamps"]})
ok(good.get("ok") and len(A.house_rules()) == 1 and A.house_rules()[0]["words"] == ["lamp", "lamps"],
   "  …told as a house rule with its words, kept once for the home")

turn("turn lamps on")
ok(RAN == [] and ASKED == [], "3 · another person says 'turn lamps on': no quick road takes it — nothing ran, the recogniser not even asked")
turn("turn the lamp off")
ok(RAN == [] and ASKED == [], "  …'turn the lamp off' too (lamp ~ lamps)")
turn("turn on the lights")
ok(RAN == [ALL_ON], "4 · 'turn on the lights' is not covered by that rule — still instant")
W = {"area_id": "bedroom", "area_name": "Bedroom", "confidence": "certain"}
tr = A.try_it(Box(), ws, P(), OTHER, "turn lamps on in the bedroom", where=W)
ok(tr.get("road") == "ai" and "house rule" in (tr.get("why") or ""),
   "  …and Pro's Try a Command says so (register 1138): %s — %s" % (tr.get("road"), (tr.get("why") or "")[:40]))
tr2 = A.try_it(Box(), ws, P(), OTHER, "turn on the lights in the bedroom", where=W)
ok(tr2.get("road") == "instant", "  …while 'turn on the lights in the bedroom' still reads instant there")

ctx = A._system_context(OTHER, {})
ok("HOUSE RULES" in ctx and "never the main light" in ctx, "5 · the other person's turn carries the home's rule to the AI")
ok("never the main light" in (A.memory_view("someone_else").get("house_rules") or [""])[0], "  …and the memory page shows it")

runner.t_memory_set({"fact": "lamps", "forget": True})
turn("turn lamps on")
ok(A.house_rules() == [] and RAN == [ALL_ON], "6 · forgotten → gone, and the quick road is back")

print("\n%d checks passed, %d failed" % (passed, failed))
sys.exit(1 if failed else 0)
