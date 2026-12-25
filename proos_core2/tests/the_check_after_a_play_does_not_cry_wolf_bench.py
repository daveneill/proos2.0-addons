"""THE CHECK AFTER A PLAY DOES NOT CRY WOLF — register 1538.  DRIVEN: the real voicecheck.check_play, the speaker stood in.
Run: python3 tests/the_check_after_a_play_does_not_cry_wolf_bench.py

READ ON DAVE'S BOX, 28 Nov 2026:
 · Core's log 14:58: "Play more like this" while Fleetwood Mac Radio was already playing → the same Radio taken again →
   "music: NOT confirmed: the Office kept playing Dreams - 2004 Remaster instead of Fleetwood Mac Radio (10.1 s)". The same
   music started over is not "kept playing something else" — and that line goes to the dashboards as a correction.
 · The Office run 09:4x: "Play dinner party music" on Apple Music — the speaker read paused at 5 s and 10 s and PLAYING at 20 s.
   The check gives a speaker 10 s, so a slow service is called "didn't start" seconds before it starts.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_wolf_")
from proos import voicecheck as V  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Clock:
    def __init__(self):
        self.t = 0.0

    def now(self):
        return self.t

    def sleep(self, s):
        self.t += s


def run(states_at, before=None, kind="playlist", name="Fleetwood Mac Radio"):
    """states_at: [(from second, state dict)] — the speaker's reading from that second on."""
    ck = Clock()

    class C:
        def _req(self, m, p, b=None):
            cur = None
            for t, s in states_at:
                if ck.t >= t:
                    cur = s
            return cur
    return V.check_play(C(), "media_player.office", name, now=ck.now, sleep=ck.sleep, before=before, kind=kind)


def st(state, title="Dreams", cid="x:1", pos=None, upd=None):
    a = {"friendly_name": "Office", "media_title": title, "media_artist": "Fleetwood Mac", "media_content_id": cid}
    if pos is not None:
        a["media_position"] = pos
    if upd is not None:
        a["media_position_updated_at"] = upd
    return {"state": state, "attributes": a}


BEFORE = st("playing", pos=95, upd="2026-11-28T03:58:00+00:00")
ok, secs, words = run([(0, st("playing", pos=0, upd="2026-11-28T03:58:41+00:00"))], before=BEFORE)
check("1 · the same music taken again and started over (its own position says so): confirmed — not 'kept playing … instead of'",
      (ok, "kept playing" in words), (True, False))
ok, secs, words = run([(0, BEFORE)], before=BEFORE)
check("1 · the speaker truly untouched — same music, same position reading — is still NOT confirmed", (ok, "kept playing" in words), (False, True))
ok, secs, words = run([(0, st("playing", title="Other", cid="x:2"))], before=BEFORE)
check("1 · something new playing is confirmed, as before", ok, True)

ok, secs, words = run([(0, st("paused")), (17, st("playing", title="Easy Ambiance", cid="apple:1"))], before=st("paused"))
check("2 · a service that takes 17 s to start (Apple Music on his box: paused at 10 s, playing at 20 s) is CONFIRMED, not called 'didn't start'",
      (ok, secs >= 17), (True, True))
ok, secs, words = run([(0, st("paused"))], before=st("paused"))
check("2 · a speaker that never starts is still said — after the longer wait, and no longer than 25 s",
      (ok, "didn't start" in words, 20 <= secs <= 26), (False, True, True))
ok, secs, words = run([(0, st("paused")), (3, st("playing", title="Easy Ambiance", cid="apple:1"))], before=st("paused"))
check("2 · a speaker that starts in 3 s is confirmed in 3 s — nothing waits longer than it must", (ok, secs <= 4), (True, True))

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
