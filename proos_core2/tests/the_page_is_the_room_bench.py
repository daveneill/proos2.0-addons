"""THE PAGE IS THE ROOM, AND A SHORTCUT IS A SENTENCE AT ONCE — register 879 (14 Oct 2026).
Run: python3 tests/the_page_is_the_room_bench.py

Dave, 14 Oct: "on the bedroom page it must never ask which room"; 9 Oct: "everything commissioned in Pro is an instant
voice command, no AI". Staged on the rig the same evening (T10): "tv off" typed on the Bedroom page went to the AI
plan road (and to nothing at all in a home without an AI key); a shortcut added in Pro was not a sentence until the
next commit or boot; the platform's wildcard left "some adele" in the music slot; a speaker off the network answered
20 s late; and a room whose speaker didn't answer was handed back to the platform, which matched ProOS's own sentence
and asked "Which room?".

DRIVEN: assist.chat() with the platform's recogniser and agent stood in (the recogniser's real, slotless trigger
answer); voiceapps.rewrite_after_shortcuts with both writers stood in; voicemusic.strip_leftovers; speakermusic.connect
against a port nobody listens on. SOURCE (named as such): Pro's shortcuts routes call the one rewrite.
"""
import os
import socket
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_page_")

from proos import assist as A      # noqa: E402
from proos import direct as D      # noqa: E402
from proos import voiceapps as VA  # noqa: E402
from proos import voicemusic as VM # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


A.load_config = lambda: {"provider": "", "api_key": ""}            # no AI key: the page's room still works
A._room_contents = lambda *a, **k: None
A.time.sleep = lambda s: None
if hasattr(A, "set_prerender"):
    A.set_prerender(lambda t: None)
A._fire_prerender = lambda t: None
A._hist_append = lambda *a, **k: None
A._sess_save = lambda *a, **k: None


class Box:
    def __init__(self):
        self.calls = []

    def area_registry(self):
        return [{"area_id": "bedroom", "name": "Bedroom"}, {"area_id": "office", "name": "Office"}]

    def device_registry(self):
        return []

    def entity_registry(self):
        return []

    def snapshot(self, eids):
        return {e: {"state": "off"} for e in eids}

    def _req(self, method, path, payload=None):
        self.calls.append((method, path, payload))
        return {}


class P:
    def load(self):
        return {"areas": {"bedroom": {"area_id": "bedroom", "committed": True, "display": "media_player.bedroom_tv"},
                          "office": {"area_id": "office", "committed": True, "audio": ["media_player.office"]}}}


# the platform's recogniser, as read on the box (register 877): a trigger match carries the template and NO slots
SENTENCES = {"tv off in the bedroom": "tv off in [the] bedroom", "netflix in the bedroom": "netflix in [the] bedroom",
             "watch apple tv in the bedroom": "watch apple tv in [the] bedroom"}
ASKED, AGENT = [], []


def ws(t, **f):
    if t == "conversation/agent/homeassistant/debug":
        s = " ".join(str(f.get("sentences", [""])[0]).lower().split())
        ASKED.append(s)
        if s in SENTENCES:
            return {"results": [{"match": True, "source": "trigger", "sentence_template": SENTENCES[s]}]}
        if s.startswith("play "):
            return {"results": [{"match": True, "source": "trigger", "sentence_template": VM.VERBS + " {music}"}]}
        return {"results": [{"match": False}]}
    if t == "conversation/process":
        AGENT.append(f.get("text"))
        return {"response": {"response_type": "action_done", "speech": {"plain": {"speech": "Bedroom, TV Off."}},
                             "data": {"success": [], "failed": []}}}
    raise RuntimeError(t)


def turn(text, where):
    ASKED[:], AGENT[:] = [], []
    A._direct_cache["rooms"] = (0.0, None)
    D._LAST.update({"area": None, "ts": 0.0})
    return A.chat(Box(), ws, P(), {"id": "u", "is_owner": True}, text, where=where, session=text)


certain = {"area_id": "bedroom", "area_name": "Bedroom", "confidence": "certain"}
r = turn("tv off", certain)
check("1 · 'tv off' on the Bedroom page: the words completed with the page's room are put to the platform's recogniser",
      ASKED, ["tv off", "tv off in the bedroom"])
# re-pinned 1082b: the platform accepting the activity is not the devices confirming it — said as sent
check("1 · …a sentence-trigger match is the room's own activity: the platform's agent runs the COMPLETED sentence, said as sent",
      (AGENT, r.get("reply"), r.get("provider")), (["tv off in the Bedroom"], "Sent.", "direct"))
r = turn("netflix", certain)
check("1 · 'netflix' on the Bedroom page: the same road — the room's app sentence", (AGENT, r.get("provider")), (["netflix in the Bedroom"], "direct"))
r = turn("tv off", {"area_id": "bedroom", "area_name": "Bedroom", "confidence": "guessed"})
check("2 · a GUESSED room never completes the sentence (Dave's ruling, 5 Oct: certainty or nothing)", (ASKED, AGENT), (["tv off"], []))
r = turn("tv off", None)
check("2 · no room at all: nothing completed, nothing run by the agent", (ASKED, AGENT), (["tv off"], []))
r = turn("dim the lights", certain)
check("2 · words that are no sentence of the room's even with the room added: a silent miss, the turn goes on", (ASKED, AGENT), (["dim the lights", "dim the lights in the bedroom"], []))
r = turn("watch apple tv in the bedroom", {"area_id": "office", "area_name": "Office", "confidence": "certain"})
check("2 · a sentence that already names its room is never completed with the page's (the Office page, the Bedroom named)",
      (ASKED, AGENT), (["watch apple tv in the bedroom"], ["watch apple tv in the bedroom"]))
r = turn("play some adele", certain)
check("2 · ProOS's own music sentence (a wildcard) is never 'completed' — it is ProOS's road (876/877), with the page's room",
      ("in the bedroom" in " ".join(ASKED), AGENT, r.get("provider"), "which room" in str(r.get("reply")).lower()), (False, [], "direct", False))

# ── 3 · a shortcut changed → the apps sentences AND the music sentence's taken list, in one call ──
WROTE = []
VA.voice_apps = lambda client, proj: (WROTE.append("apps"), {"ok": True, "action": "written", "sentences": 4})[1]
VM.voice_music = lambda client: (WROTE.append("music"), {"ok": True, "action": "written"})[1]
out = VA.rewrite_after_shortcuts(None, P())
check("3 · one rewrite after a shortcut change: the apps sentences, then the music sentence (its taken list re-read)", (WROTE, out["apps"]["action"], out["music"]["action"]), (["apps", "music"], "written", "written"))
VA.voice_apps = lambda client, proj: (_ for _ in ()).throw(RuntimeError("platform down"))
out = VA.rewrite_after_shortcuts(None, P())
check("3 · a writer that fails is said, never hidden, and the other still runs", (out["apps"].get("error"), out["music"].get("action")), ("platform down", "written"))
srv = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
i = srv.index('parts[2] in ("add", "remove", "reorder", "test")')
block = srv[i:i + 2200]
check("3 · SOURCE: Pro's shortcut add and remove routes call the one rewrite (before: only the assistant's road did, apps only)",
      (block.count("_voice_after_shortcuts(res)"), "def _voice_after_shortcuts" in srv), (2, True))
asrc = open(os.path.join(HERE, "..", "proos", "assist.py"), encoding="utf-8").read()
check("3 · SOURCE: the assistant's shortcut build uses the same rewrite", "_va.rewrite_after_shortcuts(self.client, self.project)" in asrc)

# ── 4 · the music slot's verb leftovers; the speaker's door knocked once ──
check("4 · the platform fills the wildcard after the first verb that fits: 'some adele' → 'adele'; 'me some adele' → 'adele'; a title stays",
      [VM.strip_leftovers(w) for w in ("some adele", "me some adele", "bec's top 100", "some")], ["adele", "adele", "bec's top 100", "some"])
check("4 · the music sentence's verbs are longest first, so the slot is the music", VM.VERBS, "(play some|play me|listen to|put on|play)")
from proos import speakermusic as SM  # noqa: E402
s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()   # a port nobody listens on
SM.SPEAKER_PORT = port
t0 = time.time()
got = SM.knock("127.0.0.1")
took = time.time() - t0
check("4 · a speaker that isn't listening: the knock says so within one knock (≤ 3 s), never the library's 20 s",
      (got[0], bool(got[1]), took < 3.5), (False, True, True))
ls = socket.socket(); ls.bind(("127.0.0.1", 0)); ls.listen(1); SM.SPEAKER_PORT = ls.getsockname()[1]
check("4 · …and a speaker that is listening answers the knock", SM.knock("127.0.0.1"), (True, None))
ls.close()
csrc = open(os.path.join(HERE, "..", "proos", "speakermusic.py"), encoding="utf-8").read()
check("4 · SOURCE: connect() knocks before the library is asked anything, and the library's own request limit is set",
      ("answered, why = knock(ip)" in csrc, "soco_config.REQUEST_TIMEOUT = SPEAKER_REQUEST_TIMEOUT_S" in csrc), (True, True))

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
