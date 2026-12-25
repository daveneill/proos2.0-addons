"""
Shortcut model bench — run: python3 tests/shortcut_model_bench.py

Stage 1 of the widget model (design 5 Aug 2026). Pins the pure shortcut model and
the per-room store: no HA calls, no device exposure, deletes nothing. Proves the
canonical icon is uniform across platforms, the launch method + default token are
chosen per platform, validation is honest, and the store adds/replaces/removes/
reorders without duplicating.
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp()      # store writes to temp
from proos import shortcuts                             # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


SAMS = "media_player.family_room_tv"          # samsungtv_smart
SHIELD = "media_player.family_room_shield"    # androidtv_remote
ATV = "media_player.bedroom_bedroom_apple_tv"  # apple_tv

# 1. method is chosen by platform; unknown falls back to launch-by-name
check("samsung launches by app id", shortcuts.method_for("samsungtv_smart") == "play_media_app")
check("android launches by app id", shortcuts.method_for("androidtv_remote") == "play_media_app")
check("apple tv launches by name", shortcuts.method_for("apple_tv") == "select_source")
check("unknown platform falls back to name", shortcuts.method_for("lg_webos") == "select_source")
# stage 1 of the planned build (register 889): the platform's documented launch for LG webOS and Roku — by name; Cast NOT assumed
check("LG webOS launches by name (its apps are in source_list)", shortcuts.method_for("webostv") == "select_source")
check("Roku launches by name (its source_list IS its apps)", shortcuts.method_for("roku") == "select_source")
check("Google Cast is not given a launch method until one is read on a device", "cast" not in shortcuts._PLATFORM_METHOD)

# 2. default token is the right column per platform; apple tv uses the name
check("netflix on samsung -> Tizen id",
      shortcuts.default_token("Netflix", "samsungtv_smart") == "3201907018807")
check("netflix on android -> package id",
      shortcuts.default_token("Netflix", "androidtv_remote") == "com.netflix.ninja")
check("netflix on apple tv -> the app name",
      shortcuts.default_token("Netflix", "apple_tv") == "Netflix")

# 3. THE non-negotiable: one canonical icon whatever the device calls the app
sam = shortcuts.make_shortcut("Netflix", SAMS, "samsungtv_smart")
shd = shortcuts.make_shortcut("Netflix", SHIELD, "androidtv_remote")
atv = shortcuts.make_shortcut("Netflix", ATV, "apple_tv")
check("same icon on every device (uniform face)",
      sam["icon"] == shd["icon"] == atv["icon"] == "/apps/art/tile/netflix.png")
check("a device's own naming folds to the canonical slug",
      shortcuts.canonical_slug("Spotify - Music and Podcasts") == "spotify")
check("that variant still gets the spotify icon",
      shortcuts.make_shortcut("Spotify - Music and Podcasts", SHIELD,
                              "androidtv_remote")["icon"] == "/apps/art/tile/spotify.png")

# 4. make_shortcut fills method + token per platform, and honours an override
check("samsung shortcut carries the play_media app id",
      sam["method"] == "play_media_app" and sam["token"] == "3201907018807")
check("apple tv shortcut launches by name",
      atv["method"] == "select_source" and atv["token"] == "Netflix")
ov = shortcuts.make_shortcut("Netflix", ATV, "apple_tv",
                             token="https://www.netflix.com/title/80234304",
                             method="play_media_url")
check("an installer override (deep link) is kept verbatim",
      ov["method"] == "play_media_url" and ov["token"].startswith("https://"))

# 5. validation is honest
check("a good shortcut validates", shortcuts.validate(sam)[0] is True)
check("a missing token is rejected",
      shortcuts.validate(dict(sam, token=""))[0] is False)
check("a bad method is rejected",
      shortcuts.validate(dict(sam, method="teleport"))[0] is False)
check("a non-media_player target is rejected",
      shortcuts.validate(dict(sam, target="light.lamp"))[0] is False)

# 6. the per-room store: add / replace / remove / reorder / persist
AREA = "family_room"
shortcuts.set_room(AREA, [])
shortcuts.add(AREA, sam)
shortcuts.add(AREA, shortcuts.make_shortcut("Disney+", SAMS, "samsungtv_smart"))
check("two shortcuts stored", len(shortcuts.room(AREA)) == 2)
# adding the SAME app+target again replaces, never duplicates
shortcuts.add(AREA, shortcuts.make_shortcut("Netflix", SAMS, "samsungtv_smart",
                                            token="9999"))
r = shortcuts.room(AREA)
check("same app+target replaces, no duplicate", len(r) == 2)
check("  and the replacement's token won",
      any(x["app"] == "netflix" and x["token"] == "9999" for x in r))
# but the SAME app on a DIFFERENT device is a distinct shortcut
shortcuts.add(AREA, shortcuts.make_shortcut("Netflix", SHIELD, "androidtv_remote"))
check("same app on another device is its own shortcut", len(shortcuts.room(AREA)) == 3)
# reorder by app slug
shortcuts.reorder(AREA, ["disney", "netflix"])
check("reorder puts disney first", shortcuts.room(AREA)[0]["app"] == "disney")
# remove one app+target pair
shortcuts.remove(AREA, "netflix", SHIELD)
check("remove drops just that app+target",
      len(shortcuts.room(AREA)) == 2
      and not any(x["app"] == "netflix" and x["target"] == SHIELD
                  for x in shortcuts.room(AREA)))
# persistence: a fresh read from disk sees the same room
check("survives a reload from disk", len(shortcuts.room(AREA)) == 2)

# 7. catalogue is a usable pick-list
cat = shortcuts.catalogue()
net = next((c for c in cat if c["slug"] == "netflix"), None)
check("catalogue lists netflix with its platforms + icon",
      bool(net) and "samsung" in net["platforms"] and "android" in net["platforms"]
      and net["icon"] == "/apps/art/tile/netflix.png")


# 8. setup helpers: platform is resolved from the registry, never trusted
class FakeReg:
    def __init__(self, reg):
        self._reg = reg

    def entity_registry(self):
        return self._reg


cl = FakeReg([{"entity_id": SAMS, "platform": "samsungtv_smart"},
              {"entity_id": ATV, "platform": "apple_tv"}])
check("platform_of reads the registry", shortcuts.platform_of(cl, SAMS) == "samsungtv_smart")
check("platform_of on an unknown entity is blank", shortcuts.platform_of(cl, "media_player.x") == "")

sc, err = shortcuts.from_request(cl, {"app": "Netflix", "target": SAMS})
check("from_request resolves platform + builds a samsung shortcut",
      err is None and sc["method"] == "play_media_app" and sc["token"] == "3201907018807"
      and sc["icon"] == "/apps/art/tile/netflix.png")
sc2, err2 = shortcuts.from_request(cl, {"app": "Netflix", "target": ATV})
check("from_request on an apple tv target launches by name",
      err2 is None and sc2["method"] == "select_source" and sc2["token"] == "Netflix")
_, e_app = shortcuts.from_request(cl, {"target": SAMS})
check("from_request needs an app", bool(e_app))
_, e_tgt = shortcuts.from_request(cl, {"app": "Netflix", "target": "light.lamp"})
check("from_request needs a media_player target", bool(e_tgt))
scov, _ = shortcuts.from_request(cl, {"app": "Netflix", "target": ATV,
                                      "token": "https://www.netflix.com/x",
                                      "method": "play_media_url"})
check("from_request keeps an installer override", scov["method"] == "play_media_url")

# 9. support matrix: honest per-brand capability, gaps stated
sm = shortcuts.support_matrix()
brands = {p["platform"]: p for p in sm["platforms"]}
check("samsung is proven", brands["samsungtv_smart"]["status"] == "proven")
check("apple tv is marked limited (not hidden)", brands["apple_tv"]["status"] == "limited")
check("lg is pending hardware, listed honestly", brands["lg_webos"]["status"] == "pending")
check("proven brands sort before pending",
      [p["status"] for p in sm["platforms"]].index("proven")
      < [p["status"] for p in sm["platforms"]].index("pending"))
check("the matrix carries the app catalogue too",
      any(a["slug"] == "netflix" for a in sm["apps"]))

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
