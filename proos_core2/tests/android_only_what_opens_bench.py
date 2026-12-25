"""
An Android TV box offers only the apps ProOS has SEEN open on it — run: python3 tests/android_only_what_opens_bench.py

Register 1061 (Dave 29 Oct 08:06: "we need the app shortcuts to work if they can't be learned and work then they should
not show as I don't want open with remote"; 08:07: "even if we have to run a full test and have a list of supported apps
on android but only want what works").

DRIVEN: shortcuts.device_apps / offered / add / room_offered against a Shield whose platform entry holds what the Family
Room Shield's did (Disney+ learned, no proven link) and the Bedroom's (Netflix, proven netflix://). An app with no proven
link is never a tile anywhere, is refused on add with the reason, and a room tile saved before 1061 is kept in the store
but not shown. The proven list (ANDROID_LINKS) is the only way an Android app becomes a tile.
Fails on 1.0.1185: Disney+ was offered as method "manual" (a tile that only powers the room).
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp()
from proos import shortcuts                                # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


class C:
    def __init__(self, rows):
        self.rows = rows

    def _req(self, m, path, payload=None):
        return self.rows.get(path.split("/api/states/", 1)[-1], {})


FR, BR = "media_player.family_room_shield_2", "media_player.bedroom_shield_2"
c = C({FR: {"state": "on", "attributes": {"friendly_name": "Family Room Shield"}},
       BR: {"state": "on", "attributes": {"friendly_name": "Bedroom Shield"}}})

# 1. the add list / Apps tab: only what opens
d = shortcuts.device_apps(c, FR, platform="androidtv_remote", android_held={"com.google.android.youtube.tv": "YouTube"})
check("an app learned with no proven link is NOT offered", d["apps"] == [])
check("…it is named as one ProOS can't open, so the installer is told why", d["unlaunchable"] == ["YouTube"])
check("…and the note says so in words", "has learned YouTube, but ProOS has no proven way to open it on Android TV yet, so it isn't offered." in d["note"])
check("no row anywhere is 'manual' (a tile that only powers the room)", all(a.get("method") != "manual" for a in d["apps"]))
d2 = shortcuts.device_apps(c, BR, platform="androidtv_remote", android_held={"com.netflix.ninja": "Netflix", "com.google.android.youtube.tv": "YouTube"})
check("a proven app is offered with its own link, read back by its package",
      [(a["name"], a["token"], a["package"], a["opens"]) for a in d2["apps"]] == [("Netflix", "netflix://", "com.netflix.ninja", True)])
check("…beside an unproven one, which is not", d2["unlaunchable"] == ["YouTube"] and d2["note"] == "")

# 2. adding: refused with the reason, both through offered() and add()
e, err = shortcuts.offered(d, shortcuts.canonical_slug("YouTube"))
check("offered() refuses it with the reason — not 'open it then Learn from Device' (it WAS learned)",
      e is None and "no proven way to open YouTube on Android TV" in (err or ""))
sc = shortcuts.make_shortcut("YouTube", FR, "androidtv_remote")
check("add() refuses an Android shortcut with no proven link", "no proven way to open" in (shortcuts.add("family_room", sc).get("error") or ""))
check("add() still takes a proven one", shortcuts.add("bedroom", shortcuts.make_shortcut("Netflix", BR, "androidtv_remote")).get("ok"))

# 3. a tile saved before 1061: kept in the store, never shown on a dashboard
shortcuts.set_room("family_room", [{"app": "youtube", "name": "YouTube", "target": FR, "platform": "androidtv_remote",
                                    "method": "manual", "token": "YouTube"},
                                   {"app": "netflix", "name": "Netflix", "target": FR, "platform": "androidtv_remote",
                                    "method": "play_media_url", "token": "netflix://"}])
check("an old 'manual' tile is not shown", [x["app"] for x in shortcuts.room_offered("family_room")] == ["netflix"])
check("…but is kept in the store (nothing deleted)", len(shortcuts.room("family_room")) == 2)
check("a tile on another kind of device is never hidden by this",
      shortcuts.set_room("lounge", [{"app": "stan", "name": "Stan", "target": "media_player.atv", "platform": "apple_tv", "method": "play_media_app", "token": "Stan"}])
      and len(shortcuts.room_offered("lounge")) == 1)

# 4. the proven list is the only road in — re-pinned 1062: Dave's full test added the twelve seen opening
check("the proven list holds only apps seen opening on a Shield (918g/918i + the 1062 test)",
      set(shortcuts.ANDROID_LINKS) == {"netflix", "foxtel", "prime_video", "disney", "plex", "10", "apple_tv", "hbo_max",
                                       "abc_iview", "twitch", "7plus", "spotify", "stan", "sbs_on_demand"})
check("1062: apps tried that did NOT open are not on it", not any(k in shortcuts.ANDROID_LINKS for k in ("youtube", "9now", "kayo", "binge", "paramount")))
d3 = shortcuts.device_apps(c, FR, platform="androidtv_remote", android_held={"com.disney.disneyplus": "Disney+", "com.google.android.youtube.tv": "YouTube"})
check("1062: Disney+ is now offered with its proven link; YouTube (didn't open) is not",
      ([(a["name"], a["token"]) for a in d3["apps"]], d3["unlaunchable"]) == ([("Disney+", "https://www.disneyplus.com")], ["YouTube"]))

# 4b. REGISTER 1063 — a proven app carries ProOS's own name, never one made from its package (29 Oct: "Swm", "Ondemand",
#     "Androidtv" on the Family Room Shield)
d4 = shortcuts.device_apps(c, FR, platform="androidtv_remote", android_held={
    "com.swm.live": "Swm", "com.sbs.ondemand.tv": "Ondemand", "com.apple.atve.androidtv.appletv": "Androidtv", "com.wbd.stream": "HBO Max"})
check("1063: 7plus, SBS On Demand and Apple TV are named properly; HBO Max keeps its learned name",
      sorted(a["name"] for a in d4["apps"]) == ["7plus", "Apple TV", "HBO Max", "SBS On Demand"])
srv = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("1063: the learner names the packages the Shield actually reported", all(x in srv for x in ('"com.swm.live": "7plus"', '"com.sbs.ondemand.tv": "SBS On Demand"', '"com.apple.atve.androidtv.appletv": "Apple TV"')))

# 5. WIRING (source check): the dashboard's room list is the offered one
src = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("wiring: GET /shortcuts/<room> serves room_offered", '"shortcuts": _shortcuts.room_offered(parts[1])})' in src)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
