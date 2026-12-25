"""A QUESTION KEEPS THE ROOM'S MICROPHONE OPEN — register 936 (door build 4).
run: python3 tests/a_question_keeps_the_mic_open_bench.py

Dave, 18 Oct 2026, 07:38: "It answers on Hey Jarvis but then doesnt continue listening … do i need to say hay
Jarvis before every ask ??"; 07:44: "it would make sense to have mic open after a question"; 07:57: "All needs to
be done so go". Read on the G-Flip: every turn ended with continue_conversation false. The platform's mechanism:
a conversation agent's result carries continue_conversation, and the room's microphone listens again without the
wake word — the platform's own assistants set it when the reply ends in a question. When Core spoke the question
through the room's speaker the turn is held for about as long as the question takes to say, so the microphone
does not open while the speaker is still asking.

DRIVEN: the door's GENERATED conversation.py with the platform stood in, its async_process called as the voice
pipeline calls it, against a stand-in Core; the wait is recorded, not slept.
"""
import asyncio
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import door as D                                      # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


def _stub(name, **attrs):
    mod = types.ModuleType(name)
    for k, v in attrs.items():
        setattr(mod, k, v)
    sys.modules[name] = mod
    return mod


class _Result:
    def __init__(self, response, conversation_id=None, continue_conversation=False):
        self.response, self.conversation_id, self.continue_conversation = response, conversation_id, continue_conversation


class _IntentResponse:
    def __init__(self, language):
        self.speech = None

    def async_set_speech(self, text):
        self.speech = text


class _Registry:
    def async_get(self, device_id):
        return types.SimpleNamespace(area_id="office")


_stub("aiohttp", ClientTimeout=lambda **kw: kw)
_stub("homeassistant")
_stub("homeassistant.components")
conv_mod = _stub("homeassistant.components.conversation", ConversationEntity=object, ConversationResult=_Result)
sys.modules["homeassistant.components"].conversation = conv_mod
_stub("homeassistant.const", MATCH_ALL="*")
dr = _stub("homeassistant.helpers.device_registry", async_get=lambda hass: _Registry())
it = _stub("homeassistant.helpers.intent", IntentResponse=_IntentResponse)
_stub("homeassistant.helpers", device_registry=dr, intent=it)
SESSION = {}
_stub("homeassistant.helpers.aiohttp_client", async_get_clientsession=lambda hass: SESSION["s"])


class _Resp:
    def __init__(self, obj):
        self._obj, self.status = obj, 200

    async def json(self, content_type=None):
        return self._obj

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False


class _Core:
    def __init__(self, answer):
        self.answer = answer

    def post(self, url, json=None, headers=None, timeout=None):
        return _Resp(self.answer)


conv = D.files("http://core:8770")["conversation.py"].decode()
mod = types.ModuleType("door_conversation_under_test")
exec(compile(conv, "conversation.py", "exec"), mod.__dict__)
WAITS = []


async def _fake_sleep(s):
    WAITS.append(s)
mod.asyncio = types.SimpleNamespace(sleep=_fake_sleep)

agent = mod.ProOSAssist(None, types.SimpleNamespace(data={}))


async def _tok():
    return "t"
agent._panel_token = _tok


def turn(answer):
    WAITS.clear()
    SESSION["s"] = _Core(answer)
    return asyncio.run(agent.async_process(types.SimpleNamespace(
        text="x", conversation_id="c1", device_id="panel-dev", language="en")))


q = "Do you mean the office lights or the lamp?"
out = turn({"reply": q, "spoke": {"sent": True}})
check("Pro Assist asks a question → the room's microphone listens again, no wake word", out.continue_conversation is True)
check("  …the conversation carries on as the same one", out.conversation_id == "c1")
want = min(mod.SAY_MAX_S, mod.SAY_START_S + mod.SAY_WORD_S * len(q.split()))
check("  …and, spoken through the room's speaker, the turn waits about as long as the question takes to say (%.1f s)" % want,
      WAITS == [want])
out = turn({"reply": "The office lights are on.", "spoke": {"sent": True}})
check("an answer that asks nothing → back to the wake word, no wait", (out.continue_conversation, WAITS) == (False, []))
out = turn({"reply": "Which room?", "spoke": {"sent": False}})
check("a question said by the platform itself (no room speaker) → listens again, no extra wait (the platform waits for its own speech)",
      (out.continue_conversation, WAITS, out.response.speech) == (True, [], "Which room?"))
out = turn({"error": "Pro Assist AI is not configured"})
check("a problem, said in Core's words → never left listening", out.continue_conversation is False)
long_q = "Shall I " + "really " * 60 + "do it?"
turn({"reply": long_q, "spoke": {"sent": True}})
check("  …a very long question never holds a turn longer than the ceiling", WAITS == [mod.SAY_MAX_S])
# 970ww (24 Oct): when Core measured the question's own audio it says how long it takes (spoke.say_s) — the door holds
# exactly that; the estimate above stays for when it could not. Re-pinned: build 4 → 5 (the hold now reads say_s).
turn({"reply": q, "spoke": {"sent": True, "say_s": 3.6}})
check("  …when Core measured the question (say_s), the turn waits exactly that long", WAITS == [3.6])
turn({"reply": q, "spoke": {"sent": True, "say_s": "soon"}})
check("  …a say_s that is not a number is ignored: the estimate stands", WAITS == [want])
turn({"reply": q, "spoke": {"sent": True, "say_s": 99}})
check("  …and a measured hold never passes the ceiling either", WAITS == [mod.SAY_MAX_S])
check("the door's build moved to 5 (4 = the question keeps the mic open; 5 = the measured hold), so every box installs it",
      D.DOOR_BUILD == "5")

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
