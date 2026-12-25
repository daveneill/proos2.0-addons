"""
An Android TV box opens an app by the app's own declared link; the "Open with" box and a missing link are said.
run: python3 tests/android_opens_by_its_own_link_bench.py

REGISTER 918e–918j (17 Oct 2026, seen on Dave's Bedroom Shield): launch-by-package is refused by the box (the Play
Store change; "Received an error from the device … market://launch?id=…", connection drops). netflix:// opened Netflix;
Foxtel's manifest declares https://open.foxtel.com.au — the first send raised Android's "Open with" box (app_id
"android"), Dave chose Foxtel + Always, the second opened Foxtel (app_id au.com.foxtel.atv). Dave 09:44: "yes" to
building it. This bench drives shortcuts.launch with a box that answers the way that one did.
Fails on 1.0.963: no ANDROID_LINKS; Android shortcuts send play_media "app"; no chooser or manual words.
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
readback.time.time = lambda: _t.__setitem__(0, _t[0] + 1.0) or _t[0]

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


SH = "media_player.bedroom_shield_2"


class Shield:
    """links: what each sent link makes the box report (app_id). Anything else -> refused, stays put."""
    def __init__(self, links, on="com.google.android.tvlauncher"):
        self.links, self.app, self.sent = links, on, []

    def _row(self):
        return {"state": "on", "attributes": {"supported_features": 0xFFFFF, "friendly_name": "Bedroom Shield",
                                              "app_id": self.app, "app_name": self.app}}

    def _req(self, m, path, payload=None):
        if m == "GET":
            return self._row()
        self.sent.append(payload)
        if payload and payload.get("media_content_id") in self.links:
            self.app = self.links[payload["media_content_id"]]
        return {}

    def snapshot(self, eids):
        return {e: self._row() for e in eids}

    def call_service(self, *a):
        return {}


class P:
    def load(self):
        return {"areas": {}}


# 1. Foxtel opens by its own link, and is checked by its package
box = Shield({"https://open.foxtel.com.au": "au.com.foxtel.atv"})
r = shortcuts.launch(box, P(), "bedroom", shortcuts.make_shortcut("Foxtel", SH, "androidtv_remote"), power=False)
check("Foxtel is sent as its own link (play_media url)",
      box.sent and box.sent[-1].get("media_content_type") == "url" and box.sent[-1].get("media_content_id") == "https://open.foxtel.com.au")
check("…and the box on au.com.foxtel.atv makes it ok and opened", r.get("ok") is True and r.get("opened") is True)

# 2. Netflix by netflix://
box = Shield({"netflix://": "com.netflix.ninja"})
r = shortcuts.launch(box, P(), "bedroom", shortcuts.make_shortcut("Netflix", SH, "androidtv_remote"), power=False)
check("Netflix by netflix://, opened", box.sent[-1]["media_content_id"] == "netflix://" and r.get("opened") is True)

# 3. The "Open with" box is said, with what to do
box = Shield({"https://open.foxtel.com.au": "android"})
r = shortcuts.launch(box, P(), "bedroom", shortcuts.make_shortcut("Foxtel", SH, "androidtv_remote"), power=False)
check("the Open-with box is not ok, and is named as such", r.get("ok") is False and r.get("chooser") is True)
check("it says what to do on the TV",
      r.get("error") == "Bedroom Shield is asking which app opens Foxtel — choose Foxtel, then Always, and tap again.")

# 4. A shortcut saved before 918j (the Bedroom's: play_media_app, token "Foxtel") is healed at launch
old = {"app": "foxtel", "name": "Foxtel", "target": SH, "platform": "androidtv_remote",
       "method": "play_media_app", "token": "Foxtel"}
box = Shield({"https://open.foxtel.com.au": "au.com.foxtel.atv"})
r = shortcuts.launch(box, P(), "bedroom", old, power=False)
check("the Bedroom's old Foxtel shortcut opens Foxtel with no re-add", r.get("ok") is True
      and box.sent[-1]["media_content_id"] == "https://open.foxtel.com.au")
check("no market:// / package launch is ever sent to an Android box",
      not any((p or {}).get("media_content_type") == "app" for p in box.sent))

# 5. No proven link -> manual: nothing sent, said in words (re-pinned 1062: Stan now opens by its link, so the unproven
#    example is YouTube — tried in Dave's test and did not open)
box = Shield({})
sc = shortcuts.make_shortcut("YouTube", SH, "androidtv_remote")
r = shortcuts.launch(box, P(), "bedroom", sc, power=False)
check("an app with no proven link is 'manual'", sc["method"] == "manual")
check("…nothing is sent to the box", box.sent == [])
check("…and it says so, never ok", r.get("ok") is False and r.get("manual") is True
      and r.get("error") == "The TV is on the box — open YouTube with its remote. YouTube can't be opened directly on Android TV yet.")

# 6. The recipes are only what was seen
check("only apps seen opening on a Shield have recipes (918g/918i + Dave's 1062 test)", sorted(shortcuts.ANDROID_LINKS) == sorted(
    ["foxtel", "netflix", "prime_video", "disney", "plex", "10", "apple_tv", "hbo_max", "abc_iview", "twitch", "7plus", "spotify", "stan", "sbs_on_demand"]))
check("Apple TV untouched (by name)", shortcuts.make_shortcut("Foxtel", "media_player.atv", "apple_tv")["method"] == "select_source")
check("Samsung untouched (Tizen id)", shortcuts.make_shortcut("Foxtel", "media_player.tv", "samsungtv_smart")["token"] == "3201910019449")

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
