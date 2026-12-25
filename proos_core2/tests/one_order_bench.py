"""ONE ORDER FOR EVERY SENTENCE — stage 2 of the planned build (register 890, 15 Oct 2026).
Run: python3 tests/one_order_bench.py

The platform's own recogniser, as READ ON DAVE'S BOX 15 Oct 13:1x (conversation/agent/homeassistant/debug, which never
executes): "turn on the lights" / "close the shades" with no room → NOT matched; with "in the bedroom" → matched;
"turn them off" → NOT matched; "turn the bedroom lights off" → matched; "turn on the lights and close the shades" → NOT
matched (one request per sentence); "shades down in the living room" → NOT matched. Every answer below is that reading.

DRIVEN: assist.chat() end to end, no AI key (the instant roads only), the recogniser stood in with the box's answers,
the platform's agent and Assist's own tools recorded.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_order_")

from proos import assist as A   # noqa: E402
from proos import direct as D   # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


A.load_config = lambda: {"provider": "", "api_key": ""}
A._room_contents = lambda *a, **k: None
A.time.sleep = lambda s: None
if hasattr(A, "set_prerender"):
    A.set_prerender(lambda t: None)
A._fire_prerender = lambda t: None
A._hist_append = lambda *a, **k: None
A._sess_save = lambda *a, **k: None


def _b(intent, match, area=None, domain=None, dc=None, template=""):
    d, sl = {}, {}
    if area:
        d["area"] = {"name": "area", "value": area, "text": area.lower()}
        sl["area"] = area.lower()
    if domain:
        d["domain"] = {"name": "domain", "value": domain, "text": ""}
        sl["domain"] = domain
    if dc:
        d["device_class"] = {"name": "device_class", "value": dc[0], "text": dc[1]}
        sl["device_class"] = dc[1]
    return {"intent": {"name": intent}, "slots": sl, "details": d, "targets": {}, "match": match,
            "sentence_template": template, "unmatched_slots": {}, "source": "builtin"}


BOX = {   # as read on the box
    "turn on the lights": _b("HassTurnOn", False, domain="light"),
    "close the shades": _b("HassTurnOff", False, domain="cover", dc=("shade", "shades")),
    "turn them off": {"intent": {"name": "HassTurnOff"}, "slots": {}, "details": {}, "targets": {}, "match": False,
                      "sentence_template": "[<turn>] [<the>] {name} [to] off", "unmatched_slots": {"name": "them "}, "source": "builtin"},
    "turn on the lights and close the shades": _b("HassTurnOn", False, domain="light"),
    "turn on the lights in the bedroom": _b("HassTurnOn", True, "Bedroom", "light"),
    "close the shades in the bedroom": _b("HassTurnOff", True, "Bedroom", "cover", ("shade", "shades")),
    "turn the bedroom lights off": _b("HassTurnOff", True, "Bedroom", "light"),
    "lights off and shades down in the living room": _b("HassTurnOff", False, domain="light"),
    "lights off in the living room": _b("HassTurnOff", True, "Living Room", "light"),
    "shades down in the living room": _b("HassTurnOn", False, "Living Room"),
    "lights off": _b("HassTurnOff", False, domain="light"),
}
ASKED, AGENT, RAN = [], [], []


def ws(t, **f):
    if t == "conversation/agent/homeassistant/debug":
        s = " ".join(str(f.get("sentences", [""])[0]).lower().split())
        ASKED.append(s)
        return {"results": [BOX.get(s, {"match": False})]}
    if t == "conversation/process":
        AGENT.append(f.get("text"))
        return {"response": {"response_type": "action_done", "speech": {"plain": {"speech": "Closed the shades."}},
                             "data": {"success": [{"id": "cover.bedroom_shades"}], "failed": []}}}
    raise RuntimeError(t)


class Box:
    def area_registry(self):
        return [{"area_id": "bedroom", "name": "Bedroom"}, {"area_id": "living_room", "name": "Living Room"},
                {"area_id": "office", "name": "Office"}]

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
        return {"areas": {a: {"area_id": a, "committed": True} for a in ("bedroom", "living_room", "office")}}


_run = A.ToolRunner.run


def run(self, tool, args):
    RAN.append((tool, dict(args)))
    return {"ok": True}


A.ToolRunner.run = run


def turn(text, area="bedroom", conf="certain", session="s1"):
    ASKED[:], AGENT[:], RAN[:] = [], [], []
    A._direct_cache["rooms"] = (0.0, None)
    D._LAST.update({"area": None, "ts": 0.0})
    where = {"area_id": area, "area_name": area.title(), "confidence": conf} if area else {}
    return A.chat(Box(), ws, P(), {"id": "u", "is_owner": True}, text, where=where, session=session)


A._LAST_TARGET.clear()
r = turn("turn on the lights")
check("1 · 'turn on the lights' on the Bedroom page: the platform's OWN sentence with the page's room — the Bedroom's lights, instant, no AI",
      (RAN, r.get("provider")), ([("area_control", {"area_id": "bedroom", "domain": "light", "action": "turn_on"})], "direct"))
check("1 · …the words as said asked ONCE, then the completed sentence once", ASKED, ["turn on the lights", "turn on the lights in the bedroom"])
r = turn("close the shades")
check("2 · 'close the shades' on the Bedroom page: the platform's agent runs the COMPLETED sentence (shades are the platform's own)",
      (AGENT, RAN), (["close the shades in the Bedroom"], []))
r = turn("turn on the lights and close the shades")
check("3 · COMPOUND, both parts the platform's own: the Bedroom's lights by Assist's room tool AND the shades by the platform's agent, one reply",
      (RAN, AGENT, r.get("provider")),
      ([("area_control", {"area_id": "bedroom", "domain": "light", "action": "turn_on"})], ["close the shades in the Bedroom"], "direct"))
A._LAST_TARGET.clear()
turn("turn on the lights", session="s2")
check("4 · what was acted on is remembered for this conversation", A._LAST_TARGET.get(("u", "s2")), "the bedroom lights")
r = turn("turn them off", session="s2")
check("4 · 'turn them off' straight after: 'them' is the bedroom lights — the platform's sentence 'turn the bedroom lights off'",
      (RAN, ASKED[-1]), ([("area_control", {"area_id": "bedroom", "domain": "light", "action": "turn_off"})], "turn the bedroom lights off"))
r = turn("turn them off", session="s3")
check("4 · in a NEW conversation 'them' means nothing: no guess, nothing run", (RAN, AGENT), ([], []))
r = turn("turn on the lights", conf="guessed", session="s4")
check("5 · a GUESSED room never completes a sentence (ruling 5 Oct: certainty or nothing)", (RAN, AGENT), ([], []))
r = turn("turn on the lights", area=None, session="s5")
check("5 · no room at all: nothing completed, nothing run", (RAN, AGENT), ([], []))
r = turn("lights off and shades down in the living room", area="office", session="s6")
check("6 · a compound with ONE part the platform doesn't know ('shades down …'): NOTHING runs — not even the part it knew",
      (RAN, AGENT), ([], []))
check("6 · …the room named once ('in the living room') was carried to the part that named none", "lights off in the living room" in ASKED)
check("7 · a room the words name is never replaced by the page's ('lights off in the living room' from the Office page)",
      D._one("lights off in the living room", ("office", "Office"), lambda s: BOX.get(s.lower(), {"match": False}),
             [("bedroom", "Bedroom"), ("living_room", "Living Room"), ("office", "Office")], (), {"area_id": "office", "confidence": "certain"})["args"]["area_id"],
      "living_room")
check("8 · the phrase 'them' becomes, read from the platform's own answer", [D.phrase_of(BOX[k]) for k in ("turn on the lights in the bedroom", "close the shades in the bedroom", "turn on the lights")],
      ["the bedroom lights", "the bedroom shades", None])
A.ToolRunner.run = _run

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
