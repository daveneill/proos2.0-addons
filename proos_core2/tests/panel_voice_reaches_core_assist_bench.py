"""
THE PANEL'S VOICE REACHES CORE'S ASSIST — register 928 (door build 3).
run: python3 tests/panel_voice_reaches_core_assist_bench.py

Dave, 17 Oct 2026, 20:58: "hope its like the app assist when final version"; 21:04 "yes go". On the G-Flip
master the panel heard and transcribed every request (927c–e) but the platform's own agent answered them,
into a unit with no speaker. The platform's mechanism for plugging an assistant into its voice pipeline is a
conversation agent; the door integration Core already installs (register 351) now carries one, "ProOS Assist".

DRIVEN: the integration's GENERATED conversation.py (proos.door.files) is executed with the platform's modules
stood in (the platform is not installed here) and its async_process is called as the voice pipeline calls it,
against a stand-in Core that records what it was sent and answers as /assist/chat does.
"""
import asyncio
import json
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


CORE = "http://b333b432-proos-core:8770"
f = D.files(CORE)
check("the door carries the assistant: conversation.py is one of its files",
      "conversation.py" in D.DOOR_FILES and "conversation.py" in f)
check("…the door's build moved, so every box is told its door is out of date until its one restart",
      int(D.DOOR_BUILD) >= 3)
man = json.loads(f["manifest.json"])
check("…the platform loads its voice side first (manifest depends on conversation)", "conversation" in man["dependencies"])
init = f["__init__.py"].decode()
check("…and the entry sets the assistant up (and unloads it with the entry)",
      'async_forward_entry_setups(entry, ["conversation"])' in init
      and 'async_unload_platforms(entry, ["conversation"])' in init)
conv = f["conversation.py"].decode()
check("…Core's own address inside the box is written in", 'CORE = "%s"' % CORE in conv)


# ── the platform, stood in ────────────────────────────────────────────────
def _stub(name, **attrs):
    mod = types.ModuleType(name)
    for k, v in attrs.items():
        setattr(mod, k, v)
    sys.modules[name] = mod
    return mod


class _Timeout:
    def __init__(self, **kw):
        self.kw = kw


class _Entity:
    pass


class _Result:
    def __init__(self, response, conversation_id=None, continue_conversation=False):
        self.response, self.conversation_id = response, conversation_id


class _IntentResponse:
    def __init__(self, language):
        self.language, self.speech = language, None

    def async_set_speech(self, text):
        self.speech = text


class _Dev:
    def __init__(self, area_id):
        self.area_id = area_id


DEVICES = {"panel-dev": _Dev("office"), "loose-dev": _Dev(None)}


class _Registry:
    def async_get(self, device_id):
        return DEVICES.get(device_id)


aiohttp = _stub("aiohttp", ClientTimeout=_Timeout)
_stub("homeassistant")
_stub("homeassistant.components")
conversation = _stub("homeassistant.components.conversation", ConversationEntity=_Entity, ConversationResult=_Result)
sys.modules["homeassistant.components"].conversation = conversation
_stub("homeassistant.const", MATCH_ALL="*")
dr = _stub("homeassistant.helpers.device_registry", async_get=lambda hass: _Registry())
intent = _stub("homeassistant.helpers.intent", IntentResponse=_IntentResponse)
helpers = _stub("homeassistant.helpers", device_registry=dr, intent=intent)
SESSION = {}
_stub("homeassistant.helpers.aiohttp_client", async_get_clientsession=lambda hass: SESSION["s"])


class _User:
    def __init__(self, uid, name, system, groups):
        self.id, self.name, self.system_generated, self.groups, self.refresh_tokens = uid, name, system, groups, {}


class _Auth:
    def __init__(self):
        self.users, self.made, self.minted = {}, [], 0

    async def async_get_user(self, uid):
        return self.users.get(uid)

    async def async_create_system_user(self, name, group_ids=None):
        u = _User("u%d" % (len(self.users) + 1), name, True, list(group_ids or []))
        self.users[u.id] = u
        self.made.append(u)
        return u

    async def async_create_refresh_token(self, user):
        rt = types.SimpleNamespace(id="rt-" + user.id, user=user)
        user.refresh_tokens[rt.id] = rt
        return rt

    def async_create_access_token(self, rt):
        self.minted += 1
        return "access-%s-%d" % (rt.user.id, self.minted)


class _Entries:
    def __init__(self):
        self.updates = []

    def async_update_entry(self, entry, data=None):
        entry.data = data
        self.updates.append(data)


class _Hass:
    def __init__(self):
        self.auth, self.config_entries = _Auth(), _Entries()


class _Resp:
    def __init__(self, status, obj):
        self.status, self._obj = status, obj

    async def json(self, content_type=None):
        return self._obj

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False


class _Session:
    """A stand-in Core: records each request; answers like /assist/chat."""
    def __init__(self, status=200, answer=None, fail=False):
        self.status, self.answer, self.fail, self.calls = status, answer, fail, []

    def post(self, url, json=None, headers=None, timeout=None):
        self.calls.append({"url": url, "json": json, "headers": headers or {}, "timeout": timeout})
        if self.fail:
            raise ConnectionError("refused")
        return _Resp(self.status, self.answer)


mod = types.ModuleType("proos_conversation_under_test")
exec(compile(conv, "custom_components/proos/conversation.py", "exec"), mod.__dict__)


def said(text, device_id="panel-dev", conversation_id="c1"):
    return types.SimpleNamespace(text=text, context=None, conversation_id=conversation_id, device_id=device_id,
                                 satellite_id=None, language="en", agent_id="conversation.proos_assist")


hass = _Hass()
entry = types.SimpleNamespace(data={})
added = []
asyncio.run(mod.async_setup_entry(hass, entry, added.extend))
agent = added[0]
check("the platform gets one assistant named ProOS Assist (any language — Core decides)",
      len(added) == 1 and agent._attr_name == "ProOS Assist" and agent._attr_unique_id == "proos_assist"
      and agent.supported_languages == "*")

# 1 · a committed room with a speaker: Core acts, speaks through the room, the agent says nothing twice
SESSION["s"] = _Session(answer={"reply": "Office, Adele on Spotify.", "spoke": {"sent": True, "via": "media_player.office"}})
out = asyncio.run(agent.async_process(said("play adele")))
call = SESSION["s"].calls[0]
check("the words go to Core's own Assist inside the box", call["url"] == CORE + "/assist/chat" and call["json"]["text"] == "play adele")
check("…with the asking device's own room, as CERTAIN (a microphone knows its room — register 103)",
      call["json"].get("area_id") == "office" and call["json"].get("area_confidence") == "certain")
check("…and one conversation per panel, so a follow-up keeps its thread", call["json"]["session"] == "panel-panel-dev")
check("Core spoke it through the room's speaker → the agent returns no words (nothing said twice)", out.response.speech == "")
check("…the conversation id is handed back", out.conversation_id == "c1")
check("…and Core's slowest turn fits (an AI plan) — the wait is long enough", call["timeout"].kw.get("total", 0) >= 60)

# 2 · who asks: a platform system user — no password, not admin, not owner; made once, a fresh short sign-in each turn
u = hass.auth.made[0]
check("WHO ASKS: one platform system user, 'ProOS Panel', in the ordinary users group (not admin, not owner)",
      len(hass.auth.made) == 1 and u.name == "ProOS Panel" and u.system_generated and u.groups == ["system-users"])
check("…remembered in the entry (made once)", entry.data.get("panel_user") == u.id)
check("…its sign-in rides the request as a bearer token minted for this turn",
      call["headers"].get("Authorization") == "Bearer access-%s-1" % u.id)
SESSION["s"] = _Session(answer={"reply": "Done.", "spoke": {"sent": True}})
asyncio.run(agent.async_process(said("lights off")))
check("a second turn reuses the same user and mints a fresh token (no second user, no stored token)",
      len(hass.auth.made) == 1 and SESSION["s"].calls[0]["headers"]["Authorization"] == "Bearer access-%s-2" % u.id)
check("no password and no secret is written in any of the door's files",
      all(w not in (conv + init).lower() for w in ("password", "secret", "owner_secret")))

# 3 · Core could not speak it (no speaker in the room, voice off, room not commissioned) → the agent says it
SESSION["s"] = _Session(answer={"reply": "The Office has no speaker set up yet.", "spoke": {"sent": False, "why": "no committed speaker in this room"}})
out = asyncio.run(agent.async_process(said("what time is it")))
check("Core did not speak it → the agent returns the words, so a satellite with its own speaker still says them",
      out.response.speech == "The Office has no speaker set up yet.")

# 4 · a device with no room: no room is invented
SESSION["s"] = _Session(answer={"reply": "Which room?", "spoke": {"sent": False, "why": "no room context"}})
asyncio.run(agent.async_process(said("lights off", device_id="loose-dev")))
c = SESSION["s"].calls[0]["json"]
check("a device with no room in the registry sends NO room (Core asks, as for an app) — never a guessed one",
      "area_id" not in c and "area_confidence" not in c)
SESSION["s"] = _Session(answer={"reply": "Which room?", "spoke": {"sent": False}})
asyncio.run(agent.async_process(said("lights off", device_id=None, conversation_id="typed-1")))
c = SESSION["s"].calls[0]["json"]
check("typed in the platform's own assistant (no device) → no room, its own conversation thread",
      "area_id" not in c and c["session"] == "panel-typed-1")

# 4b · Core answers with a problem instead of a reply (read on the G-Flip, 21:55: no AI provider set)
SESSION["s"] = _Session(answer={"error": "Pro Assist AI is not configured — set provider + API key in Pro › Tech Tools",
                                "spoke": {"sent": False, "why": "no room context"}})
out = asyncio.run(agent.async_process(said("what rooms do you know about", device_id=None)))
check("Core answers with a problem (no AI set up) → Core's own words are said, never silence (read on the G-Flip 21:55)",
      out.response.speech.startswith("Pro Assist AI is not configured"))
SESSION["s"] = _Session(answer={"spoke": {"sent": False}})
out = asyncio.run(agent.async_process(said("hmm")))
check("an answer with neither words nor a problem → 'ProOS isn't answering right now.', not silence",
      out.response.speech == "ProOS isn't answering right now.")

# 5 · Core silent or refusing → said in words, never silence
SESSION["s"] = _Session(fail=True)
out = asyncio.run(agent.async_process(said("lights off")))
check("Core not answering → 'ProOS isn't answering right now.'", out.response.speech == "ProOS isn't answering right now.")
SESSION["s"] = _Session(status=401, answer={"error": "sign in required"})
out = asyncio.run(agent.async_process(said("lights off")))
check("Core refusing the sign-in → the same honest words, not an empty reply", out.response.speech == "ProOS isn't answering right now.")

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
