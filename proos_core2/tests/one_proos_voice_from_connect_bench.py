"""ONE PROOS VOICE — RYAN, FROM PROOS CONNECT IN SYDNEY (register 969u, 21 Oct 2026).
Run: python3 tests/one_proos_voice_from_connect_bench.py

Dave, 21 Oct: "lock in one voice as our ProOS voice not jumping around" -- "No Nabu Casa". The G-Flip spoke
Piper's Northern English male; the voice he liked was Ryan (HA Cloud "RyanNeural||chat"), and the G-Flip has no
HA Cloud. Pro Connect stage 1: Ryan from Azure Australia East, through ProOS Connect, into the platform as a
speech engine through the platform's own Wyoming protocol.

DRIVEN -- the real proos.connectvoice over a real socket, the real converge with fakes for Connect and the
platform, and the real _tts_engine / _voice_choice / _assist_speak and panelsetup.ensure_pipeline.
"""
import json
import os
import socket
import stat
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
_DATA = tempfile.mkdtemp(prefix="proos_cv_")
os.environ["PROOS_DATA_DIR"] = _DATA

from proos import connectvoice as cv                                # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# ── 1 · the platform's Wyoming protocol, over a real socket ─────────────────────────────────────────────────
SPOKEN = []


def fake_speak(text):
    SPOKEN.append(text)
    if text == "refuse":
        raise ConnectionError("ProOS Connect refused the voice (403: pending)")
    yield 24000, b"\x01\x02" * 2400
    yield 24000, b"\x03\x04" * 100


cv._Handler.speak = staticmethod(fake_speak)
srv_sock = cv.serve(port=0, host="127.0.0.1")
port = srv_sock.server_address[1]


def talk(events):
    s = socket.create_connection(("127.0.0.1", port), timeout=5)
    rf, wf = s.makefile("rb"), s.makefile("wb")
    for etype, data in events:
        cv.write_event(wf, etype, data)
    got = []
    while True:
        ev = cv.read_event(rf)
        if ev is None:
            break
        got.append(ev)
        if ev[0] in ("info", "audio-stop", "error"):
            break
    s.close()
    return got


got = talk([("describe", None)])
info = got[0][1] if got else {}
tts = (info.get("tts") or [{}])[0]
check("describe -> the platform is told of one speech program, ProOS Voice, installed",
      (got[0][0] if got else None, tts.get("name"), tts.get("installed")), ("info", "ProOS Voice", True))
check("  ...with one voice, Ryan, in British English",
      [(v.get("name"), v.get("languages")) for v in tts.get("voices") or []], [("en_GB-ryan", ["en_GB"])])

got = talk([("synthesize", {"text": "The office lights are on.", "voice": {"name": "en_GB-ryan"}})])
# RE-PINNED, register 970d (Dave, 21 Oct 18:37: "a loud ticking sound over the top of the voice"): the audio played
# had a click every 0.1 s, at each 4800-byte chunk Core passed on, while Connect's own copy was clean. The sentence now
# goes to the platform as ONE chunk — the rule kept: every byte, in order, at Connect's rate.
check("synthesize -> audio-start, the whole sentence as ONE chunk (no seams to click), audio-stop",
      [g[0] for g in got], ["audio-start", "audio-chunk", "audio-stop"])
check("  ...16-bit mono at the rate Connect said", got[0][1], {"rate": 24000, "width": 2, "channels": 1})
check("  ...every byte arrives intact", b"".join(g[2] for g in got), b"\x01\x02" * 2400 + b"\x03\x04" * 100)
check("  ...and the words asked for are the words sent to Connect", SPOKEN[-1], "The office lights are on.")

got = talk([("synthesize", {"text": "refuse"})])
check("Connect refusing (box not approved) -> the platform gets an error with the reason, no audio",
      [(g[0], (g[1] or {}).get("code")) for g in got], [("error", "connect")])
check("  ...in plain words", "pending" in ((got[0][1] or {}).get("text") or ""))

# ── 2 · the box's Connect identity ──────────────────────────────────────────────────────────────────────────
a = cv.identity()
b = cv.identity()
check("the box's Connect id and secret are made once and kept", (a["box_id"], a["secret"]), (b["box_id"], b["secret"]))
check("  ...the store is readable by Core alone (mode 600)", stat.S_IMODE(os.stat(cv.STATE_PATH).st_mode), 0o600)
check("  ...and the reading /voice/status shows never carries the secret", a["secret"] not in json.dumps(cv.reading()))


# ── 3 · converge: nothing is written until Dave has approved the box and the voice is set up ────────────────
class Platform:
    def __init__(self):
        self.entries, self.flows, self.ents, self.updates = [], [], [], []
        self.pipes = [{"id": "p1", "name": "ProOS", "tts_engine": "tts.piper", "tts_language": "en_GB",
                       "tts_voice": "en_GB-northern_english_male-medium", "stt_engine": "stt.faster_whisper"}]

    def sup(self, method, path, payload=None, timeout=120):
        return {"hostname": "local-proos-core"} if path == "/addons/self/info" else {}

    def ws(self, t, **f):
        if t == "config_entries/get":
            return list(self.entries)
        if t == "config/entity_registry/list":
            return list(self.ents)
        if t == "assist_pipeline/pipeline/list":
            return {"pipelines": self.pipes, "preferred_pipeline": "p1"}
        if t == "assist_pipeline/pipeline/update":
            self.updates.append(f)
            self.pipes[0].update({k: v for k, v in f.items() if k != "pipeline_id"})
            return {}
        return {}

    def req(self, method, path, body=None):
        self.flows.append((path, body))
        if path == "/api/config/config_entries/flow":
            return {"type": "form", "flow_id": "f1"}
        if path == "/api/config/config_entries/flow/f1":
            self.entries.append({"entry_id": "e1", "title": "ProOS Voice", "domain": "wyoming"})
            self.ents.append({"entity_id": "tts.proos_voice", "config_entry_id": "e1", "platform": "wyoming"})
            return {"type": "create_entry", "result": {"entry_id": "e1", "title": "ProOS Voice"}}
        return {}


def run(stt):
    cv.enroll = lambda *a, **k: {"status": stt.get("status")}
    cv.status = lambda: dict(stt)
    return cv.converge(P.sup, P.ws, P.req, "home", "Office", "1.0.1049")


P = Platform()
run({"status": "pending", "voice_ready": True})
check("PENDING on Connect: the platform is not touched, there is no ProOS voice engine",
      (P.flows, P.updates, cv.engine()), ([], [], None))
run({"status": "approved", "voice_ready": False})
check("approved but no Azure key on Connect yet: still nothing written", (P.flows, cv.engine()), ([], None))
run({"status": "unreachable", "why": "timed out"})
check("Connect unreachable: nothing written, nothing claimed", (P.flows, cv.engine()), ([], None))

out = run({"status": "approved", "voice_ready": True})
check("approved and Ryan set up: the platform's own Wyoming flow adds the engine at Core's own address",
      P.flows[-1], ("/api/config/config_entries/flow/f1", {"host": "local-proos-core", "port": cv.PORT}))
check("  ...the engine is READ back from the platform's registry, not assumed", cv.engine(), "tts.proos_voice")
check("  ...and the ProOS pipeline speaks with Ryan",
      {k: P.pipes[0].get(k) for k in ("tts_engine", "tts_language", "tts_voice")},
      {"tts_engine": "tts.proos_voice", "tts_language": "en_GB", "tts_voice": "en_GB-ryan"})
n_flows, n_upd = len(P.flows), len(P.updates)
run({"status": "approved", "voice_ready": True})
check("a second pass on a right box writes nothing", (len(P.flows), len(P.updates)), (n_flows, n_upd))
run({"status": "revoked", "voice_ready": True})
check("Dave revokes the box on Connect: Ryan is no longer claimed as the voice", cv.engine(), None)
run({"status": "approved", "voice_ready": True})

# ── 4 · Core speaks with ONE voice ──────────────────────────────────────────────────────────────────────────
import server as srv                                                # noqa: E402


class FakeClient:
    def __init__(self, engines):
        self.engines, self.calls = engines, []

    def _req(self, method, path, payload=None):
        if path == "/api/states":
            return [{"entity_id": e} for e in self.engines]
        if path == "/api/config":
            return {"language": "en"}
        return {}

    def call_service(self, domain, service, entity_id, data=None):
        self.calls.append((entity_id, dict(data or {})))

    def area_registry(self):
        return [{"area_id": "office", "name": "Office"}]


class FakeProject:
    def load(self, *a, **k):
        return {"areas": {"office": {"committed": True, "area_id": "office", "name": "Office",
                                     "audio": ["media_player.office"]}}}


def rig(engines, settings=None):
    srv._client = FakeClient(engines)
    srv.project = FakeProject()
    srv._ws_call = lambda t, **f: {"voices": []}
    srv._tts_cache.update({"ts": 0.0, "engines": []})
    vp = os.path.join(_DATA, "voice.json")
    if os.path.exists(vp):
        os.remove(vp)
    if settings:
        with open(vp, "w", encoding="utf-8") as fh:
            json.dump(settings, fh)
    return srv._client


RYAN = ("tts.proos_voice", "en_GB-ryan", "en_GB")
rig(["tts.google_translate_en_com", "tts.piper", "tts.proos_voice"])
check("the G-Flip with Ryan in force: Ryan speaks, not Piper", srv._voice_choice(), RYAN)
rig(["tts.piper", "tts.proos_voice"], settings={"engine": "tts.piper", "voice": "en_GB-northern_english_male-medium",
                                                 "language": "en_GB"})
check("  ...even over an older saved choice of the local voice (one voice, never jumping)", srv._voice_choice(), RYAN)
c = rig(["tts.piper", "tts.proos_voice"])
out = srv._assist_speak({"area_id": "office"}, "The office lights are on.")
check("  ...and the room's speak call names Ryan with his language",
      (out.get("sent"), c.calls[0][0], c.calls[0][1].get("options"), c.calls[0][1].get("language")),
      (True, "tts.proos_voice", {"voice": "en_GB-ryan"}, "en_GB"))

# 969u addendum (the G-Flip, 21 Oct 11:54): approved, but Core's engine list was read before the platform added Ryan
c = rig(["tts.piper"])
srv._voice_choice()                                   # the list is read now, without Ryan, and kept for ten minutes
c.engines.append("tts.proos_voice")                   # the platform adds the engine a moment later
check("Ryan added to the platform after Core read its engine list: Ryan speaks at once, not ten minutes later",
      srv._voice_choice(), RYAN)

run({"status": "pending", "voice_ready": True})
rig(["tts.piper", "tts.proos_voice"])
check("before the box is approved, the local voice still speaks (setup period, unchanged)",
      srv._voice_choice(), ("tts.piper", "en_GB-northern_english_male-medium", "en_GB"))
run({"status": "approved", "voice_ready": True})

# ── 5 · the panel's own pass never puts the local voice back over Ryan ──────────────────────────────────────
from proos import panelsetup as ps                                  # noqa: E402

P2 = Platform()
ps.ensure_pipeline(P2.ws)
check("the wall panel's set-up pass keeps Ryan as the pipeline's voice",
      (P2.pipes[0]["tts_engine"], P2.pipes[0]["tts_voice"]), ("tts.proos_voice", "en_GB-ryan"))

srv_sock.shutdown()
print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
