"""THE LOCAL BRITISH VOICE FIRST, RYAN WHEN THE CLOUD IS THERE, GOOGLE TRANSLATE NEVER.
Run: python3 tests/the_local_voice_first_never_google_translate_bench.py

Register 933, 18 Oct 2026. Dave, 9 Oct (register 729, answer 5): "local British first, Ryan
fallback" -- the voice on the box first, Ryan through the cloud (ProOS Connect; Nabu Casa until
it is built). Only the Ryan half was ever built: Core named Home Assistant Cloud as the product's
voice and, on a box without it, took the FIRST engine it found. On the G-Flip (no cloud) that was
tts.google_translate_en_com -- read from its own /voice/status on 18 Oct:

    engines: [tts.google_translate_en_com, tts.piper]   engine: tts.google_translate_en_com
    product_voice_in_force: false   engine_default_speaking: true

Dave, 18 Oct, hearing it: "its not the voice I was using on the home unit". He chose the local
voice the same morning from three played through the Office speaker: "2" -- Piper's
en_GB-northern_english_male-medium. ("at a later stage we need to lock in our own voice that needs
to be the same across the system local or cloud" -- noted, not built.)

DRIVEN -- the real _tts_engine, _voice_choice, _assist_speak and the voice routes, with fakes.
"""
import io
import json
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
_DATA = tempfile.mkdtemp(prefix="proos_lvf_")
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


class FakeClient:
    def __init__(self, engines):
        self.engines = engines
        self.calls = []

    def _req(self, method, path, payload=None):
        if path == "/api/states":
            return [{"entity_id": e} for e in self.engines] + [{"entity_id": "light.x"}]
        if path == "/api/config":
            return {"language": "en"}
        return {}

    def call_service(self, domain, service, entity_id, data=None):
        self.calls.append((domain, service, entity_id, dict(data or {})))

    def area_registry(self):
        return [{"area_id": "office", "name": "Office"}]


PROJ = {"areas": {"office": {"committed": True, "area_id": "office", "name": "Office",
                             "audio": ["media_player.office_office"]}}}


class FakeProject:
    def load(self, *a, **k):
        return PROJ


def rig(engines, settings=None):
    srv._client = FakeClient(engines)
    srv.project = FakeProject()
    srv._ws_call = lambda t, **f: {"voices": []}
    srv._tts_cache.update({"ts": 0.0, "engine": None, "engines": []})
    vp = os.path.join(_DATA, "voice.json")
    if os.path.exists(vp):
        os.remove(vp)
    if settings is not None:
        with open(vp, "w", encoding="utf-8") as fh:
            json.dump(settings, fh)
    return srv._client


GT = "tts.google_translate_en_com"
LOCAL = ("tts.piper", "en_GB-northern_english_male-medium", "en_GB")
CLOUD = ("tts.home_assistant_cloud", "RyanNeural||chat", "en-GB")

# 1 · the G-Flip exactly as read on 18 Oct
c = rig([GT, "tts.piper"])
check("the G-Flip as read (Google Translate listed first, Piper second): Piper speaks",
      srv._tts_engine(), "tts.piper")
check("  ...in the voice Dave chose, WITH its language (register 345)", srv._voice_choice(), LOCAL)
out = srv._assist_speak({"area_id": "office"}, "The office lights are on.")
check("  ...and the room's speak call carries it",
      (out.get("sent"), c.calls[0][2] if c.calls else None,
       (c.calls[0][3] if c.calls else {}).get("options"), (c.calls[0][3] if c.calls else {}).get("language")),
      (True, "tts.piper", {"voice": LOCAL[1]}, LOCAL[2]))

# 2 · local first even where the cloud is there too
rig(["tts.home_assistant_cloud", "tts.piper", GT])
check("local first: with both Piper and the cloud on the box, Piper speaks", srv._voice_choice(), LOCAL)

# 3 · Ryan when the cloud is the only product engine (Dave's house box today)
rig([GT, "tts.home_assistant_cloud"])
check("no Piper, the cloud there: Ryan speaks (the house box today)", srv._voice_choice(), CLOUD)

# 4 · Google Translate never speaks
c = rig([GT])
check("a box with ONLY Google Translate has no voice — said, not spoken", srv._tts_engine(), None)
out = srv._assist_speak({"area_id": "office"}, "hello")
check("  ...the reply is not sent, and why is said", (out.get("sent"), out.get("why"), c.calls),
      (False, "no speech engine on the box", []))
rig([GT, "tts.piper"], settings={"engine": GT, "voice": None})
check("an old saved choice of Google Translate is not honoured", srv._tts_engine(), "tts.piper")

# 5 · an engine that is neither the product's nor Google Translate is still the last resort
rig([GT, "tts.elevenlabs"])
check("another engine (not ours, not Google Translate) is the stated last resort",
      (srv._tts_engine(), srv._voice_choice()), ("tts.elevenlabs", ("tts.elevenlabs", None, None)))

# 6 · the installer's own choice still wins (it is a reading of the box)
rig(["tts.piper", "tts.home_assistant_cloud"], settings={"engine": "tts.home_assistant_cloud"})
check("an installer's saved engine still wins — and speaks in the product's voice for that engine",
      srv._voice_choice(), CLOUD)


# 7 · the routes
def hit(method, path, body=b"{}"):
    h = object.__new__(srv.Handler)
    h.path = path
    h.headers = {"Content-Length": str(len(body))}
    h.rfile = io.BytesIO(body)
    resp = {}
    h._send = lambda code, obj=None, **k: resp.update(code=code, obj=obj)
    h._auth = lambda: True
    h._user = {"id": "i", "name": "Installer", "is_admin": True}
    (h.do_GET if method == "GET" else h.do_POST)()
    return resp


class FakeUsers:
    @staticmethod
    def is_tech(uid):
        return False


srv.users = FakeUsers()
srv._journal_mod = None
rig([GT, "tts.piper"])
o = hit("GET", "/voice/status").get("obj") or {}
check("/voice/status on the G-Flip: Piper, the product voice IN FORCE, no engine default speaking",
      (o.get("engine"), o.get("speaking_voice"), o.get("product_voice_in_force"), o.get("engine_default_speaking")),
      ("tts.piper", LOCAL[1], True, False))
check("  ...and it names both product voices and what never speaks",
      (o.get("product_voices"), o.get("never_speaks")),
      ([list(LOCAL), list(CLOUD)], ["tts.google_translate"]))
r = hit("POST", "/voice/default", json.dumps({"engine": GT}).encode())
check("POST /voice/default: choosing Google Translate is refused, said",
      (r.get("code"), "never" in str((r.get("obj") or {}).get("error"))), (400, True))

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
