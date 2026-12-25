"""SAY AT ONCE, VERIFY AFTER — register 856 (the Assist plan, build 4).
Run: python3 tests/voice_check_bench.py

DRIVEN: the real voicecheck with the platform's state stood in and the clock stood in (no waiting). The dashboards' toast on a
wrong reply, and the end-to-end time against 1 s, are read on Dave's box — a MANUAL GATE.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_vc_"))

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
        self.t = 1000.0

    def now(self):
        return self.t

    def sleep(self, s):
        self.t += s


class Client:
    """The device's own state, changing on a timetable: a list of (after seconds, state dict)."""
    def __init__(self, clock, timeline):
        self.c, self.tl, self.t0 = clock, timeline, clock.t

    def _req(self, m, path):
        el = self.c.t - self.t0
        cur = {}
        for at, st in self.tl:
            if el >= at:
                cur = st
        return cur


# RE-PINNED, register 871 — DAVE'S RULING 14 Oct 14:11: "Apple TV will never be correct with saying what's on … it just needs to
# confirm it's on then send the command. There is no need to confirm if a device is on an app if the command works."
# So an app's check is: the device is ON after the command was taken; what it says it shows is information, not the verdict.
ck = Clock()
tv = Client(ck, [(0, {"state": "on", "attributes": {"friendly_name": "Bedroom TV", "source": "HDMI 2"}})])
ok, secs, words = V.check_app(tv, "media_player.bedroom_tv", "Netflix", now=ck.now, sleep=ck.sleep)
check("1 · the device is on after the command: confirmed, what it shows carried as information", [ok, secs, words], [True, 0.0, "Bedroom TV is on, Netflix sent (it shows HDMI 2)"])
ck = Clock()
tv = Client(ck, [(0, {"state": "off", "attributes": {"friendly_name": "Bedroom TV"}}),
                 (3.0, {"state": "on", "attributes": {"friendly_name": "Bedroom TV", "source": "Netflix"}})])
ok, secs, words = V.check_app(tv, "media_player.bedroom_tv", "Netflix", now=ck.now, sleep=ck.sleep)
check("1 · a device that came on within the wait: confirmed, with the time it took", [ok, secs], [True, 3.0])
ck = Clock()
tv = Client(ck, [(0, {"state": "off", "attributes": {"friendly_name": "Bedroom TV"}})])
check("1 · a TV that stayed off says so", V.check_app(tv, "media_player.bedroom_tv", "Netflix", now=ck.now, sleep=ck.sleep)[2],
      "the Bedroom TV didn't come on for Netflix (it is off)")
ck = Clock()
atv = Client(ck, [(0, {"state": "playing", "attributes": {"friendly_name": "Apple TV", "app_name": "Disney+"}})])
check("1 · an Apple TV that is on: confirmed (its app_name is information only, 871)", V.check_app(atv, "media_player.atv", "Disney+", now=ck.now, sleep=ck.sleep)[0], True)
ck = Clock()
sp = Client(ck, [(0, {"state": "paused", "attributes": {"friendly_name": "Office"}}),
                 (2.5, {"state": "playing", "attributes": {"friendly_name": "Office", "media_title": "Flowers"}})])
ok, secs, words = V.check_play(sp, "media_player.office_office", "Bec's Top 100", now=ck.now, sleep=ck.sleep)
check("2 · a favourite confirmed when the speaker itself says playing", [ok, secs, words], [True, 2.5, "Office is playing Flowers"])
ck = Clock()
sp = Client(ck, [(0, {"state": "idle", "attributes": {"friendly_name": "Office"}})])
check("2 · a speaker that never played says so", V.check_play(sp, "media_player.office_office", "Bec's Top 100", now=ck.now, sleep=ck.sleep)[2],
      "the Office didn't start Bec's Top 100 (it is idle)")
# REGISTER 869 (seen on the box 14 Oct 13:43: a favourite "confirmed" in 0.0 s by the Adele track already playing): with what the
# speaker was playing BEFORE the command known, confirmed means playing something ELSE; the same track still going is not it.
BEFORE = {"state": "playing", "attributes": {"friendly_name": "Office", "media_title": "To Be Loved", "media_content_id": "x-sonos-spotify:1"}}
ck = Clock()
sp = Client(ck, [(0, dict(BEFORE)), (2.0, {"state": "playing", "attributes": {"friendly_name": "Office", "media_title": "Flowers", "media_content_id": "x-sonos-spotify:2"}})])
check("2 · 869: already playing Adele → confirmed only once the speaker plays something else (Flowers, 2 s)",
      V.check_play(sp, "media_player.office_office", "Bec's Top 100", now=ck.now, sleep=ck.sleep, before=BEFORE)[:2], (True, 2.0))
ck = Clock()
sp = Client(ck, [(0, dict(BEFORE))])
check("2 · 869: the same track kept playing → NOT confirmed, said as that",
      V.check_play(sp, "media_player.office_office", "Bec's Top 100", now=ck.now, sleep=ck.sleep, before=BEFORE)[2],
      "the Office kept playing To Be Loved instead of Bec's Top 100")
check("3 · the correction the dashboards show: the room first", V.correction("Bedroom", "the Bedroom TV didn't open Netflix (it shows HDMI 2)"),
      "Bedroom: the Bedroom TV didn't open Netflix (it shows HDMI 2).")
src = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
dash = open(os.path.join(ROOT, "apps", "dashboard.html"), encoding="utf-8").read()
check("4 · Core checks a PLAY after the reply (re-pinned 1084: an app is SENT unless the device shows it), tells the dashboards only when the reply proved wrong, journals the check; the dashboard shows it",
      ["_vck.check_play(_client" in src, '"sent — the device doesn\'t show which app is open"' in src, '_dash_ping("voice", _vck.correction(' in src,   # 873: an app that ran is done, no check
       '"confirmed": okc' in src, "_dashES.addEventListener('voice'" in dash, "proos/voicecheck.py" in open(os.path.join(ROOT, "zipfiles.txt")).read()],
      [True] * 6)
# ── REGISTER 881 (seen on the box 15 Oct 07:09: "play some adele" → "confirmed: Office is playing Sign of the Times" — Harry
# Styles): for an ARTIST or a TRACK, playing something new is not playing what was asked ──
HS = {"state": "playing", "attributes": {"friendly_name": "Office", "media_title": "Sign of the Times", "media_artist": "Harry Styles", "media_album_name": "Harry Styles"}}
AD = {"state": "playing", "attributes": {"friendly_name": "Office", "media_title": "Set Fire to the Rain", "media_artist": "Adele", "media_album_name": "21"}}
ck = Clock(); sp = Client(ck, [(0, {"state": "paused", "attributes": {"friendly_name": "Office"}}), (1.5, HS)])
check("4 · an ARTIST picked, the speaker playing someone else: NOT confirmed, said with who is actually playing",
      V.check_play(sp, "media_player.office_office", "Adele", now=ck.now, sleep=ck.sleep, kind="artist")[::2],
      (False, "the Office is playing Sign of the Times by Harry Styles — not Adele"))
ck = Clock(); sp = Client(ck, [(0, {"state": "paused", "attributes": {"friendly_name": "Office"}}), (1.5, AD)])
check("4 · the artist picked and the speaker names her: confirmed, with what is playing",
      V.check_play(sp, "media_player.office_office", "Adele", now=ck.now, sleep=ck.sleep, kind="artist")[::2], (True, "Office is playing Set Fire to the Rain by Adele"))
ck = Clock(); sp = Client(ck, [(0, {"state": "paused", "attributes": {"friendly_name": "Office"}}), (1.5, AD)])
check("4 · a TRACK picked: the title must be the one playing ('Hello' asked, 'Set Fire to the Rain' playing → not confirmed)",
      V.check_play(sp, "media_player.office_office", "Hello", now=ck.now, sleep=ck.sleep, kind="track")[0], False)
ck = Clock(); sp = Client(ck, [(0, {"state": "paused", "attributes": {"friendly_name": "Office"}}), (1.5, HS)])
check("4 · an ALBUM, PLAYLIST or STATION picked: the speaker reports the track inside it, so playing is the reading — said with what plays",
      [V.check_play(sp, "media_player.office_office", "Adele - Greatest Hits", now=ck.now, sleep=ck.sleep, kind=k)[0] for k in ("playlist", "album", "station", None)], [True] * 4)
check("4 · the name test reads every field the speaker reports, letters and digits alike",
      [V.names_it(a, n) for a, n in ((AD["attributes"], "adele"), (AD["attributes"], "21"), (HS["attributes"], "Adele"), ({"media_playlist": "Bec's Top 100"}, "bec’s top 100"), ({}, "x"))],
      [True, True, False, True, False])

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
