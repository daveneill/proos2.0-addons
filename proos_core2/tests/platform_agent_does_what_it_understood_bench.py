"""WHAT THE PLATFORM UNDERSTOOD, ITS OWN AGENT DOES — register 731.
Run: python3 tests/platform_agent_does_what_it_understood_bench.py

Dave, 9 Oct 2026 (design, stage A): "everything the installer commissions in Pro automatically
becomes an instant voice command, like Josh" — with no AI. Read in chat(): only the verbs ProOS maps
(a room on/off, a room's lights, volume, transport, a ProOS scene) were instant; every other sentence
the platform's own library recognised (blinds, heating, a fan, a named lamp, the weather) went to the
cloud model; and the AI-key check stood BEFORE the direct path, so with no key nothing was instant.

DRIVEN: assist.chat() end to end with the platform stood in — its recogniser (debug command) and its
own agent (conversation/process) — and the model booby-trapped.
 1. a recognised command ProOS has no meaning of its own for is done by the platform's agent, once,
    with the same sentence, and the platform's words are the answer; no model
 2. the act is in the turn's audit and trace
 3. ProOS's own verbs still go to ProOS's tools (the agent is not asked)
 4. a reading is answered at once; a question that is not a reading goes to Assist
 5. declined, nothing sent to the agent: music search (A5), timers, two instructions, a room not
    given to ProOS, several things with no room or name, a fuzzy or custom match
 6. the agent did nothing (no match / nothing it was told about) → Assist answers, as before
 7. the agent tried and failed → said plainly, never handed to the model to try again
 8. no AI key: commands still instant; anything else says the AI is not set up
 9. an unattended (engine) turn never reaches the agent
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "fixtures"))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_agent_")

from proos import assist as A                                    # noqa: E402
from proos import direct as D                                    # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


KEY = {"cfg": {"provider": "claude", "api_key": "k", "model": "m"}}
A.load_config = lambda: dict(KEY["cfg"])
A._room_contents = lambda *a, **k: None
if hasattr(A, "set_prerender"):
    A.set_prerender(lambda t: None)


class _P:
    def load(self):
        return {"areas": {"office": {"d": 1}, "family_room": {"d": 1}}}


class _C:
    def area_registry(self):
        return [{"area_id": "office", "name": "Office"}, {"area_id": "family_room", "name": "Family Room"},
                {"area_id": "services", "name": "Home"}]

    def entity_registry(self):
        return []

    def device_registry(self):
        return []

    def snapshot(self, x):
        return {}

    def _req(self, *a, **k):
        return []


def R(intent, slots=None, targets=(), source="builtin", fuzzy=False):
    slots = dict(slots or {})
    return {"intent": {"name": intent}, "slots": slots,
            "details": {k: {"name": k, "value": v, "text": str(v)} for k, v in slots.items()},
            "targets": {t: {"matched": True} for t in targets}, "match": True,
            "unmatched_slots": {}, "source": source, "fuzzy_match": fuzzy}


# What the platform's recogniser says for each sentence (shape as read from the box's debug command)
HEARD = {
    "close the blinds in the office": R("HassTurnOff", {"area": "Office", "domain": "cover"}, ["cover.office_blind"]),
    "set the office to 21 degrees": R("HassClimateSetTemperature", {"area": "Office", "temperature": 21}, ["climate.office"]),
    "turn on the desk lamp": R("HassTurnOn", {"name": "Desk Lamp"}, ["light.desk_lamp"]),
    "what's the weather like": R("HassGetWeather", {}, ["weather.forecast_home"]),
    "what's the temperature in the office?": R("HassClimateGetTemperature", {"area": "Office"}, ["climate.office"]),
    "is the desk lamp on?": R("HassGetState", {"name": "Desk Lamp", "state": "on"}, ["light.desk_lamp"]),
    "turn the office lights off": R("HassTurnOff", {"area": "Office", "domain": "light"}),
    "turn off the office": R("HassTurnOff", {"area": "Office"}),
    "play something relaxing in the office": R("HassMediaSearchAndPlay", {"area": "Office", "search_query": "something relaxing"}),
    "set a timer for 5 minutes": R("HassStartTimer", {"minutes": 5}),
    "close the blinds and turn on the desk lamp": R("HassTurnOff", {"domain": "cover"}, ["cover.office_blind"]),
    "close the blinds in the garage": R("HassTurnOff", {"area": "Garage", "domain": "cover"}, ["cover.garage"]),
    "close the blinds": R("HassTurnOff", {"domain": "cover"}, ["cover.office_blind", "cover.family_blind"]),
    "close the blind": R("HassTurnOff", {"domain": "cover"}, ["cover.office_blind"]),
    "turn on the desk lamb": R("HassTurnOn", {"name": "Desk Lamp"}, ["light.desk_lamp"], fuzzy=True),
    "movie time": R("HassTurnOn", {}, ["light.x"], source="custom"),
    "turn on the fan in the office": R("HassTurnOn", {"area": "Office", "domain": "fan"}, ["fan.office"]),
    "open the garage door in the family room": R("HassTurnOn", {"area": "Family Room", "domain": "cover"}, ["cover.x"]),
}
# What the platform's own agent answers
AGENT = {
    "close the blinds in the office": {"response_type": "action_done", "speech": {"plain": {"speech": "Closed the blinds"}},
                                       "data": {"success": [{"id": "cover.office_blind", "name": "Office Blind"}], "failed": []}},
    "set the office to 21 degrees": {"response_type": "action_done", "speech": {"plain": {"speech": "Temperature set to 21"}},
                                     "data": {"success": [{"id": "climate.office"}], "failed": []}},
    "turn on the desk lamp": {"response_type": "action_done", "speech": {"plain": {"speech": "Turned on the light"}},
                              "data": {"success": [{"id": "light.desk_lamp"}], "failed": []}},
    "what's the weather like": {"response_type": "query_answer", "speech": {"plain": {"speech": "18 °C and sunny"}}, "data": {}},
    "what's the temperature in the office?": {"response_type": "query_answer", "speech": {"plain": {"speech": "It is 22 °C"}}, "data": {}},
    "is the desk lamp on?": {"response_type": "query_answer", "speech": {"plain": {"speech": "Yes"}}, "data": {}},
    "close the blind": {"response_type": "action_done", "speech": {"plain": {"speech": "Closed the blind"}},
                        "data": {"success": [{"id": "cover.office_blind"}], "failed": []}},
    "turn on the fan in the office": {"response_type": "error", "speech": {"plain": {"speech": "Sorry, I am not aware of any fan in the Office"}},
                                      "data": {"code": "no_valid_targets"}},
    "open the garage door in the family room": {"response_type": "error", "speech": {"plain": {"speech": "Unexpected error"}},
                                                "data": {"code": "failed_to_handle"}},
}
SENT = []


def ws_call(msg_type, **f):
    if msg_type == "conversation/agent/homeassistant/debug":
        return {"results": [HEARD.get(" ".join(s.lower().split()).strip(" .!")) or {"match": False}
                            for s in f.get("sentences") or []]}
    if msg_type == "conversation/process":
        SENT.append((f.get("text"), f.get("agent_id")))
        return {"response": AGENT[f["text"]], "conversation_id": "c"}
    raise RuntimeError("unexpected ws command %s" % msg_type)


TOOLS = []


def _run(self, name, args):
    TOOLS.append(name)
    self.trace.append({"tool": name, "kind": "act"})
    self.actions.append({"tool": name})
    return {"ok": True}


A.ToolRunner.run = _run
MODEL = []


def _model(*a, **k):
    MODEL.append(1)
    return "the model answered", {}


A._chat_claude = _model
A._chat_openai = _model


def turn(text, user=None):
    SENT[:] = []
    TOOLS[:] = []
    MODEL[:] = []
    A._direct_cache["rooms"] = (0.0, None)
    A._direct_cache["scenes"] = (0.0, None)
    D._LAST.update({"area": None, "ts": 0.0})
    try:
        return A.chat(_C(), ws_call, _P(), user or {"id": "u", "is_owner": True}, text, session=text)
    except Exception as e:                                       # noqa: BLE001
        return {"crashed": repr(e)}


# 1 · 2
r = turn("close the blinds in the office")
check("1 · blinds in the Office: the platform's own agent does it", SENT, [("close the blinds in the office", "conversation.home_assistant")])
# re-pinned 1082b (Device Truth Review F6; Dave 30 Oct "3. yes"): the platform's "Closed the blinds" is its acceptance, not a
# reading — the stand-in devices here never report back, so the honest answer is "Sent."
check("1 · …and its answer is honest: sent, until the devices report", r.get("reply"), "Sent.")
check("1 · …no model", (MODEL, r.get("provider")), ([], "direct"))
check("2 · the act is in the turn's audit", [a.get("tool") for a in r.get("actions") or []], ["platform_command"])
check("2 · …and in its trace, as an act", [(t["tool"], t["kind"]) for t in r.get("trace") or []], [("platform_command", "act")])
check("2 · the timing names the platform's intent", (r.get("timing") or {}).get("model"), "direct:agent:HassTurnOff")
for q in ("set the office to 21 degrees", "turn on the desk lamp"):
    r = turn(q)
    check("1 · %s: done by the agent, no model" % q, (len(SENT), MODEL, bool(r.get("reply"))), (1, [], True))
# 3
for q, tool in (("turn the office lights off", "area_control"), ("turn off the office", "room_off")):
    r = turn(q)
    check("3 · %s: still ProOS's own tool (%s), the agent is not asked" % (q, tool), (TOOLS, SENT, MODEL), ([tool], [], []))
# 4
for q, said in (("what's the weather like", "18 °C and sunny"), ("what's the temperature in the office?", "It is 22 °C"),
                ("is the desk lamp on?", "Yes")):
    r = turn(q)
    check("4 · a reading (%s) is answered at once from the platform" % q, (r.get("reply"), MODEL, len(SENT)), (said, [], 1))
    check("4 · …a reading is not an act in the audit", r.get("actions"), [])
# 5
# RE-PINNED WITH CAUSE, REGISTER 735 (A5, Dave 9 Oct "finish everything as you advised"): music is no
# longer declined to Assist — it is ProOS's own one-step music_search_play. What this case pinned still
# holds: the platform's AGENT is not given it (nothing sent), and the model is not asked.
r = turn("play something relaxing in the office")
check("5 · music: never the platform's agent, and no model — ProOS's own one-step music_search_play (735)",
      (SENT, MODEL, TOOLS, r.get("provider")), ([], [], ["music_search_play"], "direct"))
for q, why in (("set a timer for 5 minutes", "a timer needs the speaker you talk to"),
               ("close the blinds and turn on the desk lamp", "two instructions"),
               ("close the blinds in the garage", "a room not given to ProOS"),
               ("close the blinds", "several things, no room said which"),
               ("turn on the desk lamb", "a fuzzy match"),
               ("movie time", "a custom sentence")):
    r = turn(q)
    check("5 · declined (%s): nothing sent to the agent, Assist answers" % why, (SENT, MODEL, r.get("provider")), ([], [1], "claude"))
r = turn("close the blind")
check("5 · one thing by itself, no room needed: the agent does it", (len(SENT), r.get("reply"), MODEL), (1, "Sent.", []))
# 6
r = turn("turn on the fan in the office")
check("6 · the agent found nothing it was told about: Assist answers, as before", (len(SENT), MODEL, r.get("reply")), (1, [1], "the model answered"))
check("6 · …and nothing is in the audit", r.get("actions"), [])
# 7
r = turn("open the garage door in the family room")
check("7 · the agent tried and failed: said plainly", r.get("reply"), "Unexpected error")
check("7 · …never handed to the model to try a second time", (MODEL, len(SENT)), ([], 1))
check("7 · …the trace carries the failure", [t.get("error") for t in r.get("trace") or []], [True])
# 8
KEY["cfg"] = {"provider": "", "api_key": ""}
r = turn("close the blinds in the office")
check("8 · NO AI KEY: a command is still done at once", (r.get("reply"), len(SENT)), ("Sent.", 1))
r = turn("turn off the office")
check("8 · …and ProOS's own verbs too", TOOLS, ["room_off"])
r = turn("what should I cook tonight")
check("8 · …anything else says the AI is not set up", "not configured" in str(r.get("error")), True)
KEY["cfg"] = {"provider": "claude", "api_key": "k", "model": "m"}
# 7b · the connection to the agent broke: whether it acted is unknown, so it is not done twice
_ws = ws_call


def ws_call(msg_type, **f):                                      # noqa: F811
    if msg_type == "conversation/process":
        SENT.append((f.get("text"), f.get("agent_id")))
        raise ConnectionError("WS handshake closed")
    return _ws(msg_type, **f)


r = turn("close the blinds in the office")
check("7 · the agent could not be reached: told plainly, not handed to the model", (r.get("reply"), MODEL), ("I couldn't do that just then.", []))
ws_call = _ws
# 9
runner = A.ToolRunner(_C(), ws_call, _P(), {"id": "e", "engine": True})
SENT[:] = []
check("9 · an unattended (engine) turn never reaches the agent", (runner.platform_command("close the blinds in the office"), SENT), (None, []))
# READ
src = open(os.path.join(HERE, "..", "proos", "assist.py"), encoding="utf-8").read()
check("the model is never offered the agent as a tool (not a t_ tool)", "def t_platform_command" not in src)
check("the stale 'No fast-path any more' comment is gone", "# No fast-path any more (A3, 6 Aug)" not in src)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
