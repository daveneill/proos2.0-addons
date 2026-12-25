"""ONE chosen voice for the product — engine and voice are the
installer's choice, read from the box, never hardcoded.
Run: python3 tests/voice_default_bench.py

DAVE'S ASK (16 Aug 2026): "I would want to select a default voice for
ProOS." Measured on his box the same hour: TWO speech engines installed
(a cloud engine and a translate engine) — and Core simply grabbed
whichever enumerated first. A product voice cannot be an accident of
enumeration.

THE RULE: the engines are READ from the box (tts.* entities, cached on
the existing TTL); the engine's VOICES are read from the engine itself
(the platform's own voices API, probed across the box's language and
the common English locales, the language REPORTED); the installer's
choice is persisted, journaled, and honored — and when the chosen
engine is missing from the box, the fallback to first-found is SAID,
never silent.

DRIVEN — the real helpers and routes with fakes:
 1. the engines are read from the box, both listed
 2. no choice made → first-found serves (today's behaviour, kept)
 3. the chosen engine is honored when present
 4. a chosen engine MISSING from the box falls back AND SAYS SO
 5. the chosen voice rides the speak call WITH ITS LANGUAGE — only with
    its own engine (register 345, 6 Sep 2026: proven on Dave's box with
    four sentences through the Office Sonos — the engine applies a voice
    only when told the language too; sent alone, "Darren" was Annette
    every time since 16 Aug)
 6. no choice → no voice option invented on the call; a voice the
    engine does not offer is no choice either
 7. GET /voice/status reads voices from the engine, language reported;
    an engine that answers no voices is SAID, not dressed as empty
 8. POST /voice/default: anonymous refused; installer sets it,
    persisted + journaled to site, attributed
 9. POST with an engine the box doesn't have → 400, said
10. POST saves the voice's LANGUAGE with it (read from the engine); a
    voice the engine doesn't offer → 400, said
11. a record from before the language (voice, no language) is healed
    on first speak — read from the engine once, saved back
"""
import io
import json
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
_DATA = tempfile.mkdtemp(prefix="proos_vdf_")
os.environ["PROOS_DATA_DIR"] = _DATA

import server as srv                                             # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# stubs so the OLD file runs RED, not crashing
for _n, _v in (("_voice_load", lambda: {}), ("_voice_save", lambda s: s),
               ("_tts_engines", lambda: [])):
    if not hasattr(srv, _n):
        setattr(srv, _n, _v)
if not hasattr(srv, "_tts_cache"):
    srv._tts_cache = {"ts": 0.0, "engine": None}


class FakeClient:
    def __init__(self):
        self.calls = []

    def _req(self, method, path, payload=None):
        if path == "/api/states":
            return [{"entity_id": "tts.cloud_say"},
                    {"entity_id": "tts.piper"},
                    {"entity_id": "light.x"}]
        if path == "/api/config":
            return {"language": "en"}
        return {}

    def call_service(self, domain, service, entity_id, data=None):
        self.calls.append((domain, service, entity_id, dict(data or {})))


def fake_ws(msg_type, **fields):
    # the engine's own voices API: answers for en-AU only
    if msg_type == "tts/engine/voices":
        if fields.get("language") == "en-AU":
            return {"voices": [{"voice_id": "natasha", "name": "Natasha"},
                               {"voice_id": "william", "name": "William"}]}
        raise RuntimeError("language not supported")
    raise RuntimeError("unexpected ws %r" % msg_type)


PROJ = {"areas": {"bedroom": {
    "committed": True, "area_id": "bedroom", "name": "Bedroom",
    "audio": ["media_player.bedroom_sonos"]}}}


class FakeProject:
    def load(self, *a, **k):
        return PROJ

    def save(self, p, *a, **k):
        return p


def rig(settings=None):
    srv._client = FakeClient()
    srv.project = FakeProject()
    srv._ws_call = fake_ws
    srv._tts_cache.update({"ts": 0.0, "engine": None, "engines": []})
    vp = os.path.join(_DATA, "voice.json")
    if os.path.exists(vp):
        os.remove(vp)
    if settings is not None:
        with open(vp, "w", encoding="utf-8") as fh:
            json.dump(settings, fh)
    return srv._client


# 1-2 · engines read; first-found without a choice
c = rig()
check("the engines are read from the box, both listed",
      srv._tts_engines(), ["tts.cloud_say", "tts.piper"])
# RE-PINNED 18 Oct 2026, register 933: Dave's 9 Oct ruling "local British first, Ryan
# fallback" -- with no choice, the product's own engine (Piper here) serves before
# first-found; first-found is still the last resort (driven in
# the_local_voice_first_never_google_translate_bench.py).
check("no choice made: the product's local engine serves before first-found (register 933)",
      srv._tts_engine(), "tts.piper")

# 3-4 · the choice honored; a missing choice falls back AND says so
rig(settings={"engine": "tts.piper", "voice": "william", "language": "en-AU"})
check("the chosen engine is honored", srv._tts_engine(), "tts.piper")
rig(settings={"engine": "tts.gone", "voice": "alan"})
check("a chosen engine missing from the box falls back — to the product's engine (register 933)",
      srv._tts_engine(), "tts.piper")

# 5-6 · the voice rides the speak call WITH ITS LANGUAGE — only with its own engine
c = rig(settings={"engine": "tts.piper", "voice": "william", "language": "en-AU"})
out = srv._assist_speak({"area_id": "bedroom"}, "hello")
check("the chosen voice rides the speak call with its own engine — AND its language (register 345)",
      (out.get("sent"), out.get("voice"), out.get("language"),
       (c.calls[0][3] if c.calls else {}).get("options"),
       (c.calls[0][3] if c.calls else {}).get("language")),
      (True, "william", "en-AU", {"voice": "william"}, "en-AU"))
# 11 · a record from before the language is healed on first speak
c = rig(settings={"engine": "tts.piper", "voice": "william"})
out = srv._assist_speak({"area_id": "bedroom"}, "hello")
check("a choice saved before the language is healed on first speak — read from the engine, saved back",
      ((c.calls[0][3] if c.calls else {}).get("language"),
       json.load(open(os.path.join(_DATA, "voice.json"))).get("language")),
      ("en-AU", "en-AU"))
c = rig(settings={"engine": "tts.piper", "voice": "alan"})
out = srv._assist_speak({"area_id": "bedroom"}, "hello")
check("a voice the engine does not offer is no choice — the call carries no voice and no language",
      (out.get("sent"), "options" in (c.calls[0][3] if c.calls else {}), "language" in (c.calls[0][3] if c.calls else {})),
      (True, False, False))
c = rig(settings={"engine": "tts.gone", "voice": "william", "language": "en-AU"})
out = srv._assist_speak({"area_id": "bedroom"}, "hello")
# RE-PINNED (register 933): the fallback is now Piper, which speaks in the PRODUCT's own
# voice -- the point pinned is unchanged: the chosen voice ("william") never rides it.
check("a voice never rides a DIFFERENT engine's call",
      (out.get("sent"), ((c.calls[0][3] if c.calls else {}).get("options") or {}).get("voice") == "william"),
      (True, False))
# RE-PINNED (register 933): on Piper with no choice the product's own voice now rides
# (driven in the_local_voice_first_never_google_translate_bench.py); on an engine that is
# not the product's, nothing is invented -- the rule this check exists for.
c = rig(settings={"engine": "tts.cloud_say"})
srv._assist_speak({"area_id": "bedroom"}, "hello")
check("no choice on an engine that is not the product's: no voice option invented",
      "options" in (c.calls[0][3] if c.calls else {}), False)


def hit(method, path, user, body=b"{}"):
    h = object.__new__(srv.Handler)
    h.path = path
    h.headers = {"Content-Length": str(len(body))}
    h.rfile = io.BytesIO(body)
    resp = {}
    h._send = lambda code, obj=None, **k: resp.update(code=code, obj=obj)
    h._auth = lambda: True
    h._user = user
    (h.do_GET if method == "GET" else h.do_POST)()
    return resp


class FakeUsers:
    @staticmethod
    def is_tech(uid):
        return False


class FakeJournal:
    events = []

    @classmethod
    def emit(cls, room, etype, data=None):
        cls.events.append((room, etype, dict(data or {})))


# 7 · status reads the voices from the engine, language reported
rig(settings={"engine": "tts.piper", "voice": "william", "language": "en-AU"})
srv.users = FakeUsers()
srv._journal_mod = FakeJournal
r = hit("GET", "/voice/status", {"id": "i", "is_admin": True})
o = r.get("obj") or {}
check("GET /voice/status: engines, choice, voices and their language",
      (r.get("code"), o.get("engines"), o.get("engine"), o.get("voice"),
       [v.get("voice_id") for v in (o.get("voices") or [])],
       o.get("voices_language")),
      (200, ["tts.cloud_say", "tts.piper"], "tts.piper", "william",
       ["natasha", "william"], "en-AU"))

# 8-9 · the choice is the installer's
r = hit("POST", "/voice/default", None, b'{"engine":"tts.piper"}')
check("POST: anonymous refused", r.get("code"), 403)
FakeJournal.events.clear()
r = hit("POST", "/voice/default",
        {"id": "i", "name": "Installer", "is_admin": True},
        b'{"engine":"tts.piper","voice":"william"}')
saved = json.load(open(os.path.join(_DATA, "voice.json")))
check("POST: the installer sets it — persisted WITH THE VOICE'S LANGUAGE, journaled, attributed",
      (r.get("code"), saved,
       FakeJournal.events),
      (200, {"engine": "tts.piper", "voice": "william", "language": "en-AU"},
       [("site", "voice_default",
         {"engine": "tts.piper", "voice": "william", "language": "en-AU", "by": "Installer"})]))
r = hit("POST", "/voice/default",
        {"id": "i", "is_admin": True}, b'{"engine":"tts.piper","voice":"alan"}')
check("POST: a voice the engine doesn't offer → 400, said",
      (r.get("code"), "voice" in str((r.get("obj") or {}).get("error"))),
      (400, True))
r = hit("POST", "/voice/default",
        {"id": "i", "is_admin": True}, b'{"engine":"tts.cloud_say"}')
saved = json.load(open(os.path.join(_DATA, "voice.json")))
check("POST: changing the engine drops the old voice's language (a language belongs to an engine's voice)",
      (r.get("code"), "language" in saved), (200, False))
r = hit("POST", "/voice/default",
        {"id": "i", "is_admin": True}, b'{"engine":"tts.nope"}')
check("POST: an engine the box doesn't have → 400, said",
      (r.get("code"), "engine" in str((r.get("obj") or {}).get("error"))),
      (400, True))

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
