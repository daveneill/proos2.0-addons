"""
The add list is the device's own synced app list; only what the device has can be added.
run: python3 tests/shortcut_device_apps_bench.py

REGISTER 918 (Dave, 17 Oct): "the add a shortcut list needs to be the apps that are synced to the device … Foxtel is an
app on a shield but is not on Apple TV but the way the list is done you can add a foxtel app to apple tv it just wont
do anything". And "having the devices sync their app lists again". Drives shortcuts.device_apps / offered with devices
that answer as the box's did (Living Room Apple TV: 41 names, no Foxtel; Shield: an entry of {package: name}); reads
the server's add/test, learn and artwork routes.
Fails on 1.0.962: device_apps/offered do not exist; the add list was catalogue() for every device.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp()
from proos import shortcuts, appctl                       # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


ATV_LIST = ["10", "7plus", "9Now", "ABC iview", "App Store", "BINGE", "Channels", "Disney+", "HBO Max", "Kayo",
            "Netflix", "Paramount+", "Spotify: Get music & podcasts", "Stan", "TV", "YouTube"]


class C:
    def __init__(self, rows):
        self.rows = rows

    def _req(self, m, path, payload=None):
        return self.rows.get(path.split("/api/states/", 1)[-1], {})


ATV = "media_player.living_room_living_room_apple_tv"
SH = "media_player.bedroom_shield_2"
TV = "media_player.bedroom_tv"
c = C({ATV: {"state": "off", "attributes": {"friendly_name": "Living Room Apple TV", "source_list": ATV_LIST}},
       SH: {"state": "on", "attributes": {"friendly_name": "Bedroom Shield"}},
       TV: {"state": "on", "attributes": {"friendly_name": "Bedroom TV",
                                          "source_list": ["HDMI 1", "HDMI 2", "Netflix", "Foxtel", "SomeNewApp"]}}})

# 1. Apple TV: its own list, its own words, no Foxtel
d = shortcuts.device_apps(c, ATV, platform="apple_tv")
names = [a["name"] for a in d["apps"]]
check("Apple TV offers its own published apps", "Netflix" in names and "Channels" in names and d["source"] == "published")
check("no Foxtel on an Apple TV that doesn't have it", not any(a["app"] == "foxtel" for a in d["apps"]))
check("an Apple TV's own TV app is offered (its list has no inputs to filter)", any(a["word"] == "TV" for a in d["apps"]))
nf = next(a for a in d["apps"] if a["app"] == "netflix")
check("an Apple TV's token is its own word, verbatim", nf["token"] == "Netflix")
sp = next((a for a in d["apps"] if a["word"].startswith("Spotify")), None)
check("an odd device name keeps its exact word as the token", sp and sp["token"] == "Spotify: Get music & podcasts")
e, why = shortcuts.offered(d, "foxtel")
check("adding Foxtel to that Apple TV is refused, in words", e is None and why == "Living Room Apple TV doesn't have Foxtel.")
e, why = shortcuts.offered(d, "netflix")
check("Netflix is offered with the device's own token", why is None and e["token"] == "Netflix")

# 2. Remembered: the list stops publishing, the device's last words stand
c.rows[ATV]["attributes"].pop("source_list")
d2 = shortcuts.device_apps(c, ATV, platform="apple_tv")
check("a device that stopped publishing replays its own last list", d2["source"] == "remembered" and len(d2["apps"]) == len(d["apps"]))
c2 = C({"media_player.new_atv": {"state": "off", "attributes": {"friendly_name": "Bedroom Apple TV"}}})
d3 = shortcuts.device_apps(c2, "media_player.new_atv", platform="apple_tv")
check("never heard from -> nothing invented, and it says to turn it on",
      d3["apps"] == [] and "Turn it on" in d3["note"] and d3["source"] == "none")
check("a never-published Apple TV still accepts an add by name (as before)", shortcuts.offered(d3, "netflix") == (None, None))

# 3. Shield: the platform entry's apps, the package is the token
held = {"com.netflix.ninja": "Netflix", "au.com.foxtel.play": "Foxtel"}
ds = shortcuts.device_apps(c, SH, platform="androidtv_remote", android_held=held)
fx = next((a for a in ds["apps"] if a["app"] == "foxtel"), None)
check("the Shield offers Foxtel once its entry holds it", fx is not None and ds["source"] == "learned")
# Re-pinned 17 Oct (918j): the token is Foxtel's own declared link (what a Shield opens); the package the box reported
# is kept beside it — the launch is read back against it.
check("the Shield's Foxtel token is Foxtel's own link, the box's package kept",
      fx and fx["token"] == "https://open.foxtel.com.au" and fx["package"] == "au.com.foxtel.play" and fx["opens"] is True)
e, why = shortcuts.offered(ds, "Foxtel")
check("offered() hands back the link", e and e["token"] == "https://open.foxtel.com.au")
ds0 = shortcuts.device_apps(c, SH, platform="androidtv_remote", android_held={})
check("a Shield with nothing learned says how to teach it", ds0["apps"] == [] and "Learn from Device" in ds0["note"])
e, why = shortcuts.offered(ds0, "foxtel")
check("Foxtel on an untaught Shield is refused with the way to fix it", e is None and "Learn from Device" in (why or ""))

# 4. Samsung: published apps that ProOS holds an id for; the rest named, not hidden
dt = shortcuts.device_apps(c, TV, platform="samsungtv_smart")
check("Samsung offers its published apps with their Tizen id",
      any(a["app"] == "netflix" and a["token"] == "3201907018807" for a in dt["apps"]))
check("an app with no Samsung id is named as unlaunchable, not offered", "SomeNewApp" in dt["unlaunchable"])
check("inputs never appear", not any(a["word"].startswith("HDMI") for a in dt["apps"]) and "HDMI 1" not in dt["unlaunchable"])
c.rows[TV]["attributes"].pop("source_list")
dt2 = shortcuts.device_apps(C({TV: {"state": "on", "attributes": {"friendly_name": "Frame"}}}), "media_player.frame", platform="samsungtv_smart")
check("a Samsung that publishes nothing gets ProOS's ids, and says so",
      dt2["source"] == "library" and dt2["apps"] and "doesn't publish" in dt2["note"])

# 5. The server: add/test refuse what the device doesn't have; learn; artwork at installer tier
srv = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
i = srv.index('parts[2] in ("add", "remove", "reorder", "test")')
seg = srv[i:i + 3500]
# Re-pinned 28 Oct (register 1045): the same rule now lives in ONE builder, _shortcut_from_device, which Pro's add/test
# AND the dashboard's press-and-hold both call — so the route must call it, and the builder must hold both halves.
bi = srv.index("def _shortcut_from_device(")
builder = srv[bi:srv.index("\ndef ", bi + 10)]
check("add/test ask the device first",
      "_shortcut_from_device(b)" in seg and "_shortcuts.offered(" in builder and "_shortcuts.device_apps(" in builder)
check("the device's token replaces the library's", 'sc["token"] = _ent["token"]' in builder)
check("a dashboard favourite is asked of the device the same way (register 1045)",
      srv.count("_shortcut_from_device(") >= 3)
check("the device-apps route exists", 'parts[2] == "apps"' in srv and "_shortcuts.device_apps(_client, tgt" in srv)
check("Learn from Device route reads the box and teaches its entry",
      'parts[2] == "learn"' in srv and "def _atv_learn_now(" in srv and "_atv_write_apps(entity_id, [{\"id\": pkg" in srv)
lj = srv.index("def _atv_learn_now(")
check("Learn refuses the home screen, in words", "is on its home screen" in srv[lj:lj + 2500])
for route in ('"source"]:', '"upload"]:'):
    k = srv.index('if parts == ["apps", "art", ' + route)
    check("artwork %s is installer tier (was tech only)" % route.split('"')[1], 'u.get("is_admin")' in srv[k:k + 700])
k = srv.index('if parts == ["apps", "art", "delete"]:')
check("deleting artwork stays tech/owner", 'u.get("is_admin")' not in srv[k:k + 500])

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
