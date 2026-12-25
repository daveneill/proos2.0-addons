"""WALL PANELS ARE SET IN PRO — register 964.
Run: python3 tests/wall_panels_are_set_in_pro_bench.py

Dave, 19 Oct 2026: wall panels are edited in Pro only (09:24), inside Dashboards (10:16), "allocated to room also that
may have a mic" (09:32). DRIVEN: the real proos.layouts (settings, forget, seen). READ (named so): the routes, the
panel's use of its settings, Pro's page. The mic's room is the platform's device area — door.py reads exactly that.
"""
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_wp_")
from proos import layouts as L                                     # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


L.register("wall", "box-kiosk", "Wall Panel", "kiosk")
r = L.set_settings("box-kiosk", {"home_room": "office", "mic": "assist_satellite.proos_panel_assist_satellite", "rooms": "home", "rest": 120})
check("a panel's home room, microphone, rooms and resting time are kept on the box and come back with its layout",
      r.get("settings") == {"home_room": "office", "mic": "assist_satellite.proos_panel_assist_satellite", "rooms": "home", "rest": 120})
r = L.set_settings("box-kiosk", {"rest": 7, "rooms": "kitchen", "mic": "light.lamp", "home_room": "../x"})
check("  …only real choices are kept: a resting time Pro does not offer, an unknown rooms mode, a non-microphone, a bad room id are refused (the old choices stay)",
      r.get("settings") == {"home_room": "office", "mic": "assist_satellite.proos_panel_assist_satellite", "rooms": "home", "rest": 120})
r = L.set_settings("box-kiosk", {"rest": None, "rooms": None})
check("  …a choice cleared goes back to the panel's own", r.get("settings") == {"home_room": "office", "mic": "assist_satellite.proos_panel_assist_satellite"})
L.set_settings("box-kiosk", {"rest": 0})
check("  …Never (0) is a choice, kept as 0, not as nothing", L.screen("box-kiosk")["settings"].get("rest") == 0)
L.register("wall", "box-kiosk", "Wall Panel", "kiosk")
check("a panel registering again keeps its settings and the name a person gave", L.screen("box-kiosk")["settings"].get("home_room") == "office")
check("an unknown screen's settings are refused", "error" in L.set_settings("nope", {"rest": 30}))

check("ONLINE IS READ: a screen never seen since Core started says so (None), not 'offline' or 'online'", L.summary()["screens"]["box-kiosk"]["seen_ago"] is None)
L.seen("box-kiosk")
check("  …a screen that just asked for its layout reads as seen 0 s ago", L.summary()["screens"]["box-kiosk"]["seen_ago"] == 0)
L.register("wall", "old-copy", "Wall Panel", "")
check("forgetting a panel drops its record (an old copy of the G-Flip)", L.forget("old-copy") == {"forgotten": True} and "old-copy" not in L.summary()["screens"])
check("  …forgetting one that is not there says so", L.forget("old-copy") == {"forgotten": False})

L.register("wall", "f5f880ce", "Wall Panel", "kiosk")       # an old copy made under a random id before 963a's fix
L.register("wall", "box-kiosk", "Wall Panel", "kiosk")
check("964b: once the box's kiosk registers as box-kiosk, an old copy no longer claims the box's screen as its picture (its record stays, to Forget)",
      L.screen("f5f880ce").get("shot") == "" and L.screen("box-kiosk").get("shot") == "kiosk" and "f5f880ce" in L.summary()["screens"])
SHOT = open(os.path.join(HERE, "..", "proos", "panelshot.py"), encoding="utf-8").read()
check("964b READ: one picture at a time — two asked together of the same kiosk lost one", "with _LOCK:" in SHOT)

SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
i = SRV.find('if isinstance(b.get("settings"), dict) or b.get("forget"):')
check("READ: a panel's settings and forgetting a panel are installer-only (Pro)", i > 0 and "is_admin" in SRV[i:i + 500] and "_layouts.set_settings(" in SRV[i:i + 900])
check("READ: a screen asking for its layout is marked seen", "_layouts.seen((_q.get(\"screen\") or [\"\"])[0])" in SRV)
DOOR = open(os.path.join(HERE, "..", "proos", "door.py"), encoding="utf-8").read()
check("READ: the platform's answer to 'which room is this mic in' is the satellite device's area (what Pro sets)", "dev.area_id" in DOOR and "self._room(user_input.device_id)" in DOOR)

DASH = open(os.path.join(HERE, "..", "apps", "dashboard.html"), encoding="utf-8").read()
check("READ: the box's own kiosk is always 'box-kiosk' (its browser keeps no storage across a restart)",
      "location.hostname==='127.0.0.1' ? 'box-kiosk' : proosDeviceId()" in DASH and "screen:_ppScreenId(), name:'Wall Panel'" in DASH
      and "/layouts?kind=wall&screen='+encodeURIComponent(_ppScreenId())" in DASH)
check("READ: the panel uses what Pro set — its resting time, its rooms, waking on its home room; its own Settings page says the installer set it",
      "if(typeof b.rest==='number') return b.rest;" in DASH and "function _ppShownRooms()" in DASH and "var rs=_ppShownRooms();" in DASH
      and "it wakes on its own room" in DASH and "Set by your installer" in DASH)
PRO = open(os.path.join(HERE, "..", "apps", "pro.html"), encoding="utf-8").read()
check("READ: Pro's Dashboards page lists the wall panels first, each with a NEW picture every time it opens",
      "id=\"wp-card\"" in PRO and "_wpCardRender(true);" in PRO and "/panels/shot?screen=" in PRO and "delete _wpShots[id]" in PRO)
check("READ: Pro's panel page: name, home room, microphone, rooms, resting screen, forget — and the mic's room set in the platform's device registry, then read back",
      all(x in PRO for x in ("_wpRename()", "_wpSetRoom(this.value)", "_wpSetMic(this.value)", "_wpSeg('rooms'", "_wpSeg('rest'", "_wpForget()",
                              "type:'config/device_registry/update', device_id:dev, area_id:area", "_wpMicRoomLine()")))
check("READ: the panel page is a page Pro can show", "'wallpanel'" in PRO and 'id="panel-wallpanel"' in PRO)

# re-pinned 966a: the device leads and the login follows ("iPad — Home") — read on the box, the household login is "Home"
check("966 READ: each app dashboard names itself from the device it is and the login it is signed in with (\"iPad — Home\"), not the home's name; the box's kiosk is 'box-kiosk', 'Wall Panel'",
      "if(location.hostname==='127.0.0.1') return 'box-kiosk';" in DASH and "return _dashDevice()+(n?' \\u2014 '+n:'');" in DASH
      and "if(/iPad/.test(ua)||(/Macintosh/.test(ua)&&touch)) return 'iPad';" in DASH and "window._dashRename()" in DASH)
check("966 READ: Pro lists the app dashboards without the wall panel, numbers two of the same name, and shows the panel's update state beside its picture",
      "allClients.filter(c=>c.device!=='box-kiosk')" in PRO and "c._label=n+(_seenNames[n]>1?" in PRO and "'wp-upd-box-kiosk'" in PRO)

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
