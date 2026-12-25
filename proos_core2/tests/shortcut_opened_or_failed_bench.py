"""
A launch on a box that says what it opened is checked; one launch road for every tap.
run: python3 tests/shortcut_opened_or_failed_bench.py

REGISTER 918 (17 Oct 2026, seen on the box): Foxtel on the Bedroom Shield reported ok/taken while the Shield sat on
its home screen (app_id com.google.android.tvlauncher) — the token was the app's NAME, which an Android box cannot
open. And the app tile pinned to a room page ran its own launch (Watch activity, a fixed 1.8 s, then the app straight
from the dashboard), so a box still waking lost the command. This bench drives shortcuts.launch with a device that
answers, and reads the tile's source.
Fails on 1.0.962: launch() has no read-back (ok:True for the Shield on its home screen); _awTap sends play_media itself.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp()
from proos import shortcuts, readback                     # noqa: E402

shortcuts.time.sleep = lambda *_a, **_k: None
readback.time.sleep = lambda *_a, **_k: None
_t = [0.0]
readback.time.time = lambda: _t.__setitem__(0, _t[0] + 1.0) or _t[0]   # each read moves the clock 1 s

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


SHIELD = "media_player.bedroom_shield_2"
ATV = "media_player.bedroom_bedroom_apple_tv"


class Box:
    """A device already on; `opens` = what app_id it reports after the app command (None = reports nothing)."""
    def __init__(self, eid, before, opens, reports=True, name="Bedroom Shield"):
        self.eid, self.app, self.opens, self.reports, self.name = eid, before, opens, reports, name
        self.sent = []

    def _row(self):
        a = {"supported_features": 0xFFFFF, "friendly_name": self.name}
        if self.reports and self.app:
            a["app_id"] = self.app
            a["app_name"] = self.app
        return {"state": "on", "attributes": a}

    def _req(self, method, path, payload=None):
        if method == "GET":
            return self._row()
        self.sent.append((path, payload))
        if self.opens is not None:
            self.app = self.opens
        return {}

    def snapshot(self, eids):
        return {e: self._row() for e in eids}

    def call_service(self, *a):
        self.sent.append(a)
        return {}


class Proj:
    def load(self):
        return {"areas": {}}


# 1. The Shield stays on its home screen -> FAILED, said in words, not ok
sc = shortcuts.make_shortcut("Foxtel", SHIELD, "androidtv_remote")
# Re-pinned 17 Oct (918j): Foxtel's Android shortcut is now its own declared link, read back by its package — the
# box below still stays on its home screen, so the read-back must still fail it.
check("Foxtel on a Shield is its own link, checked by its package",
      sc["token"] == "https://open.foxtel.com.au" and sc.get("package") == "au.com.foxtel.atv")
box = Box(SHIELD, "com.google.android.tvlauncher", None)
r = shortcuts.launch(box, Proj(), "bedroom", sc, power=False)
check("the command was still sent", any("play_media" in str(p) for p, _ in box.sent))
check("a launch the Shield says didn't open is NOT ok", r.get("ok") is False and r.get("opened") is False)
check("the error names the device, the app and that it is on its home screen",
      "Bedroom Shield didn't open Foxtel" in (r.get("error") or "") and "home screen" in (r.get("error") or ""))
check("it says what the box is on, in plain words (918j: the 'no Android code' clause went with the cause)",
      (r.get("error") or "").endswith("it is still on its home screen."))

# 2. The Shield opens the app -> ok, opened
sc = shortcuts.make_shortcut("Netflix", SHIELD, "androidtv_remote")
box = Box(SHIELD, "com.google.android.tvlauncher", "com.netflix.ninja")
r = shortcuts.launch(box, Proj(), "bedroom", sc, power=False)
check("the Shield on Netflix's package -> ok and opened", r.get("ok") is True and r.get("opened") is True)

# 3. Already on the app -> ok at once
box = Box(SHIELD, "com.netflix.ninja", None)
r = shortcuts.launch(box, Proj(), "bedroom", sc, power=False)
check("already on the app -> ok", r.get("ok") is True and r.get("opened") is True)

# 4. A box that reports nothing stays on Dave's 871 ruling
box = Box(SHIELD, None, None, reports=False)
r = shortcuts.launch(box, Proj(), "bedroom", sc, power=False)
check("an Android box that says nothing -> ok (871), opened unknown", r.get("ok") is True and r.get("opened") is None)

# 5. Apple TV: never read for the verdict
sc = shortcuts.make_shortcut("Netflix", ATV, "apple_tv")
box = Box(ATV, "Channels", None, name="Bedroom Apple TV")
r = shortcuts.launch(box, Proj(), "bedroom", sc, power=False)
check("Apple TV still showing another app -> ok (871: on + taken = done)", r.get("ok") is True and r.get("opened") is None)
check("only Android TV paths are read back", shortcuts.OPENS_REPORTED == ("androidtv_remote", "androidtv"))

# 6. The pinned tile takes the one road
dash = open(os.path.join(HERE, "..", "apps", "dashboard.html"), encoding="utf-8").read()
i = dash.index("async function _awTap(el){")
seg = dash[i:dash.index("\n}\n", i)]
check("the pinned tile asks Core's launch route", "'/shortcuts/'+encodeURIComponent(area)+'/launch'" in seg)
check("it no longer sends the app itself", "svc('media_player'" not in seg and "proosFireActivity" not in seg)
check("no fixed wait", "1800" not in seg and "setTimeout(r" not in seg)
check("it says Core's answer", "d.error" in seg)
check("the old display-off helper went with it", "function _awDisplayOff(" not in dash)
srv = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
li = srv.index('parts[2] == "launch"')
check("the launch route finds the room's shortcut by the tile's name", "_shortcuts.find(area, app, target)" in srv[li:li + 2500])

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
