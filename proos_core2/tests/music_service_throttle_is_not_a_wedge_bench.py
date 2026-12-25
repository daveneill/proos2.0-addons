"""THE MUSIC SERVICE SLOWING THE ENGINE IS NOT A WEDGE — AND ONE PLAY AT A TIME — register 737.
Run: python3 tests/music_service_throttle_is_not_a_wedge_bench.py

Dave, 9 Oct 2026: "This needs to be sorted sick of it locking up" — then "Go". Read on his box (ProOS Music's
own log), twice that day: a play fetched a whole playlist from the music service, the service answered "Rate
Limiter", the engine retried with waits of 1, 2, 4, 8, 17, 35 s while holding the Office speaker; a second
play arrived on top; the engine's 30-second stuck-speaker guard fired; ProOS restarted the engine (and the
restart re-read the library from the service — more requests). The log lines below are VERBATIM from the box.

DRIVEN: healthmon.music_wedge_check on the box's log; ToolRunner.music_play / music_search_play twice in a row.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_throttle_"))

from proos import healthmon as hm  # noqa: E402
from proos import assist as A      # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


E = "\x1b[32m"
W = "\x1b[33m"
Z = "\x1b[0m"
BOX_2040 = "\n".join([
    E + "2026-10-09 20:39:12.208 INFO (MainThread) [music_assistant] Loaded music provider Apple Music" + Z,
    E + "2026-10-09 20:40:30.508 INFO (MainThread) [music_assistant.player_queues] Fetching tracks to play for playlist Pure Chill" + Z,
    E + "2026-10-09 20:40:46.877 INFO (MainThread) [music_assistant.apple_music] Attempt 3/8 failed: Apple Music Rate Limiter" + Z,
    E + "2026-10-09 20:40:59.990 INFO (MainThread) [music_assistant.apple_music] Attempt 5/8 failed: Apple Music Rate Limiter" + Z,
    E + "2026-10-09 20:41:17.639 INFO (MainThread) [music_assistant.apple_music] Attempt 6/8 failed: Apple Music Rate Limiter" + Z,
    E + "2026-10-09 20:41:17.639 INFO (MainThread) [music_assistant.apple_music] Retrying in 34.9 seconds..." + Z,
    W + "2026-10-09 20:41:30.252 WARNING (MainThread) [music_assistant.players] Timed out (30s) acquiring playback lock for player RINCON_38420B2724D401400 — previous holder appears stuck; proceeding without lock" + Z,
    E + "2026-10-09 20:41:30.254 INFO (MainThread) [music_assistant.player_queues] Fetching tracks to play for playlist Pure Chill" + Z,
])
# 9 Aug's true wedge: a stuck speaker with NO service retry before it
BOX_0809 = ("2026-08-09 17:35:35.226 WARNING (MainThread) [music_assistant.players] Timed out (30s) acquiring playback "
            "lock for player RINCON_38420B2724D401400 — previous holder appears stuck; proceeding without lock")
# a retry long before the lock warning is not its cause
OLD_RETRY = "\n".join([
    "2026-10-09 20:20:00.000 INFO (MainThread) [music_assistant.apple_music] Attempt 1/8 failed: Apple Music Rate Limiter",
    "2026-10-09 20:41:30.252 WARNING (MainThread) [music_assistant.players] Timed out (30s) acquiring playback lock for player X",
])


class _J:
    @staticmethod
    def emit(*a, **k):
        pass

    @staticmethod
    def broadcast(*a, **k):
        pass


class _Sess:
    @staticmethod
    def heal_due(*a):
        return True

    @staticmethod
    def observe(*a, **k):
        pass

    @staticmethod
    def unstable(*a, **k):
        return False


hm.journal = _J
hm._sessmon = _Sess
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_thr_"), "st.json")
hm.CLIENT = None
RESTARTS = []
hm.MUSIC_RESTART = lambda: RESTARTS.append(1) or True
hm.AUTO_HEAL = True


def kinds():
    return sorted(i["kind"] for i in hm.incidents() if i["kind"] in ("music_wedged", "music_service_slow"))


def reset():
    for i in list(hm.incidents()):
        try:
            hm._clear(i["id"])
        except Exception:  # noqa: BLE001
            pass
    hm._incidents.clear() if hasattr(hm, "_incidents") else None
    RESTARTS[:] = []


now = 5_000_000.0
reset()
hm.music_wedge_check(now, set(), _first_ts=now - 30, text=BOX_2040)
check("1 · the box's 20:40 evening: named as the SERVICE slowing music, not a wedge", kinds(), ["music_service_slow"])
check("1 · …and ProOS Music is NOT restarted (a restart only adds requests)", RESTARTS, [])
card = next(i for i in hm.incidents() if i["kind"] == "music_service_slow")
check("1 · the service is named from the engine's own words, for any service", card["title"], "Music Is Waiting on Apple Music")
check("1 · …says it starts or gives up on its own, and why a restart won't help",
      ("on its own" in card["cause"], "Restarting would only add more requests" in card["cause"]), (True, True))
check("1 · …with the service's own words, and no button that cannot help", ('"Apple Music Rate Limiter"' in card["cause"], card["actions"]), (True, []))
check("1 · …and no speaker id or log jargon on the card", any(j in card["cause"].lower() for j in ("rincon", "lock", "mutex")), False)
check("1 · the homeowner sees it (they are the one waiting)", card.get("audience"), hm.AUD_HOME)

reset()
hm.music_wedge_check(now, set(), _first_ts=now - 30, text=BOX_0809)
check("2 · a true wedge (no service retry before it) is still a wedge", kinds(), ["music_wedged"])
check("2 · …and is still restarted once, as approved in August", RESTARTS, [1])
w = next(i for i in hm.incidents() if i["kind"] == "music_wedged")
check("2 · the wedge card no longer guesses a cause it cannot see ('a track that failed mid-stream')",
      "failed mid-stream" in w["cause"], False)

reset()
hm.music_wedge_check(now, set(), _first_ts=now - 30, text=OLD_RETRY)
check("3 · a service retry 20 minutes before is not the cause: a wedge", kinds(), ["music_wedged"])
_TIDAL = ("2026-10-09 20:40:00.000 INFO [music_assistant] Loaded music provider Tidal\n"
          "2026-10-09 20:41:00.000 INFO [music_assistant.tidal] Attempt 2/8 failed: 429\n"
          + BOX_0809.replace("2026-08-09 17:35:35", "2026-10-09 20:41:30"))
check("3 · any service, named by the engine's OWN name for it (never made up from an id)",
      hm._throttle_cause(_TIDAL), ("Tidal", "429"))
check("3 · …and with no name the engine gave, it is 'the music service', not a guess",
      hm._throttle_cause(_TIDAL.split("\n", 1)[1]), ("the music service", "429"))

# ── one play at a time per speaker ──
A.time.sleep = lambda s: None
A.ToolRunner.MUSIC_PROOF_S = 1.0


import threading  # noqa: E402

# RE-PINNED WITH CAUSE, REGISTER 738: "the service is slow" is modelled as the box showed it — the
# platform's play call held OPEN while the engine waits on the service (it answered at 05:48:24 after
# being sent at 05:48:13). The old stand-in answered "done" at once while the speaker never played, which
# since 738 is EVIDENCE OF FAILURE and frees the speaker; the rule pinned here is unchanged: while a play is
# still starting, a second is not sent on top.
HOLD = threading.Event()


class Box:
    def __init__(self):
        self.posts, self.state = 0, {"state": "idle", "attributes": {}}

    def area_registry(self):
        return [{"area_id": "office", "name": "Office"}]

    def device_registry(self):
        return [{"id": "d", "area_id": "office"}]

    def entity_registry(self):
        return [{"entity_id": "media_player.office", "platform": "music_assistant", "device_id": "d"}]

    def snapshot(self, e):
        return {x: {"state": "idle"} for x in e}

    def _req(self, m, p, b=None):
        if m == "POST":
            self.posts += 1
            if (b or {}).get("enqueue") in ("replace", "play") and self.state.get("state") != "playing":
                HOLD.wait(3)                      # held open while the service is slow
        if m == "GET":
            return dict(self.state)
        return {}


class MA:
    def search(self, q, media_types=None, limit=8):
        return {"playlists": [{"uri": "pl:1", "name": "Spa"}]}


A.ToolRunner._music_inflight.clear()
box = Box()
r = A.ToolRunner(box, None, None, {"id": "u", "is_owner": True}, ma=MA())
first = r.t_music_search_play({"area_id": "office", "query": "something relaxing"})
second = r.t_music_search_play({"area_id": "office", "query": "something relaxing"})
check("4 · the service is slow (the speaker never reads playing): the first play is sent once", box.posts, 1)
check("4 · a second play for the same speaker is NOT sent on top — and it says why",
      ("still starting" in (second.get("error") or ""), "do not retry" in (second.get("note") or "")), (True, True))
third = r.t_music_play({"area_id": "office", "media_uri": "pl:2"})
check("4 · …on the other music road too", (box.posts, "still starting" in (third.get("error") or "")), (1, True))
box.state = {"state": "playing", "attributes": {"media_title": "Breathe"}}
r.t_music_play({"area_id": "office", "media_uri": "pl:2"})
check("4 · once the speaker reads playing, the next play goes straight through", box.posts, 2)
q = r.t_music_play({"area_id": "office", "media_uri": "x", "mode": "add"})
check("4 · adding to the queue is never held back", (box.posts, q.get("ok")), (3, True))
A.ToolRunner._music_inflight["media_player.office"] = A.time.time() - 500
box.state = {"state": "idle", "attributes": {}}
r.t_music_play({"area_id": "office", "media_uri": "pl:3"})
check("4 · a play older than the window no longer holds the speaker", box.posts, 4)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
