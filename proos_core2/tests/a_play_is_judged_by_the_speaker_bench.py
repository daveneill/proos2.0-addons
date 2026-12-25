"""A PLAY IS JUDGED BY THE SPEAKER, NEVER BY WHETHER THE REQUEST CAME BACK IN TIME — register 738.
Run: python3 tests/a_play_is_judged_by_the_speaker_bench.py

Dave, 10 Oct 2026 5:50 am: "Said I couldn't do that — timed out — but started playing anyway ... I don't want
to go back to you writing rules for each scenario." Read on the box: Core's log "direct music_search_play failed:
timed out" after 18.4 s; ProOS Music's log: the service retried 05:48:05–05:48:20, "Fetching tracks to play for
playlist Spa" 05:48:13, the Office playing (Native) 05:48:24. The platform's play call does not return until the
engine has fetched the music; Core's request gave up at 10 s and the turn called that a failure.

ONE PRINCIPLE, NOT A SCENARIO: what is said comes from the platform's own refusal or the speaker's own state —
never from a request that has not answered yet. DRIVEN: the real tools, with the platform's play call held open
(as on the box) and released, timed out, or refused.
"""
import os
import sys
import tempfile
import threading
import time as _real_time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_judged_")

from proos import assist as A  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


A.ToolRunner.MUSIC_PROOF_S = 1.5
A.MUSIC_REFUSAL_WAIT_S = 0.3


class MA:
    def search(self, q, media_types=None, limit=8):
        return {"playlists": [{"uri": "apple_music://playlist/spa", "name": "Spa"}]}


class Box:
    """The platform: the play call is held open like the box's (it returns when the engine has fetched
    the music); `mode` decides how it ends. The speaker plays when `plays_at` is reached."""
    def __init__(self, mode, plays_after=None):
        self.mode, self.plays_after, self.sent_at = mode, plays_after, None
        self.release = threading.Event()

    def area_registry(self):
        return [{"area_id": "office", "name": "Office"}]

    def device_registry(self):
        return [{"id": "d", "area_id": "office"}]

    def entity_registry(self):
        return [{"entity_id": "media_player.office", "platform": "music_assistant", "device_id": "d"}]

    def snapshot(self, e):
        return {x: {"state": "idle"} for x in e}

    def _req(self, m, p, b=None):
        if m == "POST" and p.endswith("/music_assistant/play_media"):
            self.sent_at = _real_time.time()
            if self.mode == "refused":
                raise RuntimeError("POST /api/services/music_assistant/play_media -> HTTP 500: Media not found")
            if self.mode == "gives_up_first":
                _real_time.sleep(0.2)
                raise TimeoutError("timed out")       # Core's request gives up BEFORE the speaker plays
            self.release.wait(5)                       # held open, as on the box
            if self.mode == "times_out":
                raise TimeoutError("timed out")
            return []
        if m == "GET" and p.startswith("/api/states/"):
            if self.plays_after is not None and self.sent_at and _real_time.time() - self.sent_at >= self.plays_after:
                return {"state": "playing", "attributes": {"media_title": "Pisgah"}}
            return {"state": "idle", "attributes": {"media_title": "Beautiful Things"}}
        return {}


def run(box, tool="t_music_search_play", args=None):
    A.ToolRunner._music_inflight.clear()
    r = A.ToolRunner(box, None, None, {"id": "u", "is_owner": True}, ma=MA())
    t0 = _real_time.time()
    out = getattr(r, tool)(args or {"area_id": "office", "query": "something relaxing"})
    box.release.set()
    return out, _real_time.time() - t0, r


# 1 · the box's morning: the call is still open, the speaker starts playing — "playing", not "couldn't"
out, secs, _ = run(Box("times_out", plays_after=0.4))
check("1 · the request still open, the speaker plays: it says it is playing", out.get("say"), "Office, playing Spa.")
check("1 · …and no failure is claimed", out.get("error"), None)
out, secs, _ = run(Box("gives_up_first", plays_after=0.8))
check("1 · the box's exact morning: Core's request gave up first, THEN the speaker played — 'playing'",
      (out.get("say"), out.get("error")), ("Office, playing Spa.", None))
# 2 · still starting when the turn has to answer: said as it is, not as a failure
out, secs, r = run(Box("times_out", plays_after=None))
# RE-PINNED WITH CAUSE — Dave, 10 Oct: "saying still processing request this is not Josh.ai". The claim
# about the service ("slow right now") is gone (register 753); what is said is what the speaker shows.
check("2 · not playing yet, not refused: said as the speaker shows it, no claim about why, not 'couldn't'",
      (out.get("ok"), out.get("pending"), out.get("say"), out.get("error")),
      (True, True, "The Office hasn't started Spa yet.", None))
check("2 · …the room stays held, so a second ask is not stacked on it",
      "media_player.office" in A.ToolRunner._music_inflight)
check("2 · …and the turn answers within its watch, not after the request's own 10-second limit", secs < 4.0)
# 3 · the platform's own refusal is a refusal
out, secs, _ = run(Box("refused"))
check("3 · the platform refused (its HTTP error): that IS said as a refusal, with its words",
      ("refused" in (out.get("error") or ""), "Media not found" in (out.get("error") or "")), (True, True))
# 4 · the platform answered 'done' and the speaker still did not play: evidence of failure
b = Box("returns", plays_after=None)
b.release.set()
out, secs, _ = run(b)
check("4 · the platform answered 'done' and the speaker never played: that is evidence, so it is said",
      "didn't start playing Spa" in (out.get("error") or ""))
# 5 · the AI road's play is not reported as failed while the request is still open
out, secs, _ = run(Box("times_out"), "t_music_play", {"area_id": "office", "media_uri": "apple_music://playlist/spa"})
check("5 · music_play: a held-open request is not a failure", (out.get("ok"), out.get("error")), (True, None))
check("5 · …and the model is not kept waiting on it", secs < 2.0)
out, secs, _ = run(Box("refused"), "t_music_play", {"area_id": "office", "media_uri": "x"})
check("5 · music_play: a refusal is still a refusal", "refused" in (out.get("error") or ""))
# 6 · a scene's music, the same one mechanism
src = open(os.path.join(HERE, "..", "proos", "assist.py"), encoding="utf-8").read()
check("6 · every play in Assist goes through the one sender (no blocking play_media call left)",
      src.count('"/api/services/music_assistant/play_media"'), 1)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
