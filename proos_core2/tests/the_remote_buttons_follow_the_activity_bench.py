"""THE ProOS REMOTE: ONE BUTTON MAP, AND EVERY KEY DECIDED BY THE ROOM'S ACTIVITY (register 969j, 20 Oct 2026).

Dave, 15:05: the Astrion as "a room controller or multiple room controller … linking to our activities and devices";
18:04: "Love it can you build it all now". DRIVES proos/remotekeys.py (the one key map) and proos/remotes.py (pairing,
the button map per room, what each hard key means right now) against fake registries and a fake platform.
"""
import os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); CORE = os.path.dirname(HERE)
sys.path.insert(0, CORE)
TMP = tempfile.mkdtemp()
os.environ["PROOS_DATA_DIR"] = TMP
from proos import remotekeys as K
from proos import remotes as R

passed = 0; failed = []
def check(name, cond):
    global passed
    if cond: passed += 1; print("  ok    " + name)
    else: failed.append(name); print("  FAIL  " + name)

REG = [
    {"entity_id": "media_player.bedroom_apple_tv", "platform": "apple_tv", "device_id": "d1"},
    {"entity_id": "remote.bedroom_apple_tv", "platform": "apple_tv", "device_id": "d1"},
    {"entity_id": "media_player.bedroom_tv", "platform": "samsungtv_smart", "device_id": "d2"},
    {"entity_id": "remote.bedroom_tv", "platform": "samsungtv_smart", "device_id": "d2"},
    {"entity_id": "media_player.lounge_lg", "platform": "webostv", "device_id": "d3"},
    {"entity_id": "media_player.denon", "platform": "denonavr", "device_id": "d4"},
    {"entity_id": "media_player.shield", "platform": "androidtv_remote", "device_id": "d5"},
    {"entity_id": "remote.shield", "platform": "androidtv_remote", "device_id": "d5", "disabled_by": "user"},
]

# ── the one key map ──
p = K.plan("up", "media_player.bedroom_apple_tv", REG)
check("Apple TV Up goes through its own remote entity: remote.send_command 'up'",
      p == {"domain": "remote", "service": "send_command", "data": {"entity_id": "remote.bedroom_apple_tv", "command": "up"}})
check("…Apple's Back is its Menu button, the context menu is Top Menu",
      K.plan("back", "media_player.bedroom_apple_tv", REG)["data"]["command"] == "menu"
      and K.plan("menu", "media_player.bedroom_apple_tv", REG)["data"]["command"] == "top_menu")
check("Samsung's coloured keys are its own KEY_ codes (blue is KEY_CYAN)",
      K.plan("red", "media_player.bedroom_tv", REG)["data"]["command"] == "KEY_RED"
      and K.plan("blue", "media_player.bedroom_tv", REG)["data"]["command"] == "KEY_CYAN")
lg = K.plan("ok", "media_player.lounge_lg", REG)
check("LG goes through the integration's own button service on the player (no remote entity)",
      lg == {"domain": "webostv", "service": "button", "data": {"entity_id": "media_player.lounge_lg", "button": "ENTER"}})
check("A receiver can't do Up — nothing is guessed", K.plan("up", "media_player.denon", REG) is None)
check("…but Play/Pause falls back to the platform's media service when the player says it can",
      K.plan("play_pause", "media_player.denon", REG, features=1)["service"] == "media_play_pause"
      and K.plan("play_pause", "media_player.denon", REG, features=0) is None)
check("A disabled remote entity is not used (the Shield's keys grey out)", K.plan("up", "media_player.shield", REG) is None)
caps = K.capabilities("media_player.bedroom_apple_tv", REG)
check("Capabilities say which keys a device has (Apple TV: no red, has channel)", caps["red"] is False and caps["ch_up"] is True)

kp = lambda k, e: K.plan(k, e, REG)
# ── each key, by the room's activity ──
watching = {"area": "bedroom", "activity": {"key": "watch_apple_tv", "kind": "watch", "source_eid": "media_player.bedroom_apple_tv",
            "display": "media_player.bedroom_tv"}, "vol_eid": "media_player.soundbar", "music_eid": "media_player.sonos",
            "map": R.map_for({}, "bedroom"), "rooms_mode": "home"}
idle = dict(watching, activity=None)
a = R.resolve("up", False, watching, kp)
check("Watching Apple TV: the D-pad drives the Apple TV", a and a["call"]["data"]["entity_id"] == "remote.bedroom_apple_tv")
# RE-PINNED 21 Oct 2026 (969p), cause recorded: this check used to pin "Nothing on: the D-pad moves around the remote's
# own screen" ({"nav": "up"}). Dave ruled against that on 20 Oct 21:43 ("it's a touchscreen so direction buttons are
# for the control") and approved the touch-only screens on 21 Oct 07:47. The rule survives in its new form: the D-pad,
# OK, Back and Menu only ever control what's playing; with nothing on they do nothing.
check("Nothing on: the D-pad, OK, Back and Menu do nothing (the screen is touch; they never move a focus)",
      all(R.resolve(k, False, idle, kp) is None for k in ("up", "down", "left", "right", "ok", "back", "menu")))
music = dict(idle, music_state="playing")
check("Music playing, nothing watched: Left/Right skip tracks, OK plays/pauses — on the room's speaker",
      R.resolve("left", False, music, kp)["call"] == {"domain": "media_player", "service": "media_previous_track", "data": {"entity_id": "media_player.sonos"}}
      and R.resolve("right", False, music, kp)["call"]["service"] == "media_next_track"
      and R.resolve("ok", False, music, kp)["call"]["service"] == "media_play_pause")
check("…Up, Down, Back and Menu do nothing with music on",
      all(R.resolve(k, False, music, kp) is None for k in ("up", "down", "back", "menu")))
check("Music stopped: Left does nothing", R.resolve("left", False, dict(idle, music_state="idle"), kp) is None)
check("A music ACTIVITY counts as music on even before the speaker reports playing",
      R.resolve("right", False, dict(idle, activity={"key": "listen", "kind": "music", "source_eid": "media_player.sonos"}), kp)["call"]["service"] == "media_next_track")
check("Watching a source that can't do a key (a receiver's Up): nothing — never a screen move",
      R.resolve("up", False, dict(watching, activity=dict(watching["activity"], source_eid="media_player.denon")), kp) is None)
v = R.resolve("vol_up", False, watching, kp)
check("Watching: Volume moves the room's video volume device (the soundbar), with the volume pop-up",
      v["call"]["service"] == "volume_up" and v["call"]["data"]["entity_id"] == "media_player.soundbar" and v["hud"] == "volume")
check("Nothing on: Volume moves the music speaker", R.resolve("vol_down", False, idle, kp)["call"]["data"]["entity_id"] == "media_player.sonos")
check("Mute flips the device's own mute state", R.resolve("mute", False, dict(watching, vol_muted=True), kp)["call"]["data"]["is_volume_muted"] is False)
check("Power while watching = the room's off activity; held = All Off",
      R.resolve("power", False, watching, kp)["fire"] == "off" and R.resolve("power", True, watching, kp)["do"] == "room_all_off")
# RE-PINNED 21 Oct 2026 (969q), cause recorded: this check pinned "Power with nothing on opens the room's activities".
# Dave, 08:29: "Activities are supposed to be on the main page as one button presses like the Savant the power button is
# for the TV off thats it". The rule survives in its new form: Power is the room's TV Off, always, and never opens a list.
check("Power with nothing on is still TV Off — it never opens a list of activities",
      R.resolve("power", False, idle, kp)["fire"] == "off" and "open" not in R.resolve("power", False, idle, kp))
check("Channel while watching Apple TV = its channel up", R.resolve("ch_up", False, watching, kp)["call"]["data"]["command"] == "channel_up")
# 1959 re-pin (Dave 12 Dec 18:34 "Get rid of up down buttons changeing rooms"): channel never changes the room, on any remote.
check("Channel with nothing on does nothing — it never changes the room, even on an All Rooms remote",
      R.resolve("ch_down", False, dict(idle, rooms_mode="all"), kp) is None and R.resolve("ch_up", False, dict(idle, rooms_mode="all"), kp) is None
      and R.resolve("ch_down", False, idle, kp) is None)
check("Light opens this room's Lights; held toggles them",
      R.resolve("light", False, idle, kp) == {"open": "lights"} and R.resolve("light", True, idle, kp) == {"do": "lights_toggle"})
tvw = dict(watching, activity=dict(watching["activity"], source_eid=None, key="watch_tv"))
check("Red unassigned, watching the TV itself: the TV's own red key", R.resolve("red", False, tvw, kp)["call"]["data"]["command"] == "KEY_RED")
check("Red unassigned, watching Apple TV (no red): nothing", R.resolve("red", False, watching, kp) is None)

# ── pairing: hello, the code, accept, the sign-in collected once ──
h = R.hello("0127A260301T0326", "HA100", "n" * 24, "1.0")
check("A remote says hello and gets a four-digit code to show", h.get("accepted") is False and len(h.get("code", "")) == 4)
check("Saying hello again with the same secret keeps the same code", R.hello("0127A260301T0326", "HA100", "n" * 24)["code"] == h["code"])
check("A short secret is refused", "error" in R.hello("X1", "HA100", "short"))
check("Pro sees it waiting with its code", any(w["code"] == h["code"] for w in R.summary()["waiting"]))
calls = []
def ws(t, **f):
    calls.append((t, f))
    if t == "config/auth/list": return []
    if t == "config/auth/create": return {"user": {"id": "uid-remote"}}
    return {}
out = R.accept("0127A260301T0326", ws, lambda u, p, c: "LLT-" + u)
made = [c for c in calls if c[0] == "config/auth/create"]
check("Accept makes the remote its own platform login: non-administrator, local only",
      out.get("accepted") and made and made[0][1]["group_ids"] == ["system-users"] and made[0][1]["local_only"] is True)
check("…its password is kept only in Core's own store, readable by Core alone",
      oct(os.stat(os.path.join(TMP, "remote_logins.json")).st_mode & 0o777) == "0o600")
check("Someone else with a different secret cannot collect the sign-in",
      "token" not in R.hello("0127A260301T0326", "HA100", "x" * 24))
R._deliver["0127A260301T0326"] = (R._h("n" * 24), "LLT-proos-remote-0127a260301t0326", R.time.time() + 60)
got = R.hello("0127A260301T0326", "HA100", "n" * 24)
check("The remote holding its secret collects its sign-in — once", got.get("token", "").startswith("LLT-") and "token" not in R.hello("0127A260301T0326", "HA100", "n" * 24))
check("The token is never written to disk", "LLT-" not in open(os.path.join(TMP, "remotes.json")).read())
rem = R.by_user("uid-remote")
check("The accepted remote starts as Only This Room", rem and rem["rooms"] == "home")
R.set_settings("0127A260301T0326", {"home_room": "bedroom", "rooms": "all",
                                    "map": {"area": "bedroom", "key": "red", "which": "press",
                                            "action": {"scene": "scene.bedtime", "label": "Bedtime"}}})
rem = R.by_user("uid-remote")
check("Home room, All Rooms and a scene on Red are saved", rem["home_room"] == "bedroom" and rem["rooms"] == "all"
      and R.map_for(rem, "bedroom")["red"]["press"]["scene"] == "scene.bedtime")
R.set_settings("0127A260301T0326", {"map": {"area": "bedroom", "key": "light", "which": "press", "action": None}})
check("A key set to Nothing does nothing in that room", R.resolve("light", False, dict(idle, map=R.map_for(R.by_user("uid-remote"), "bedroom")), kp) is None)
R.set_settings("0127A260301T0326", {"map": {"area": "bedroom", "key": "light", "which": "press", "action": "default"}})
check("…and Default puts the approved default back (Lights page)", R.resolve("light", False, dict(idle, map=R.map_for(R.by_user("uid-remote"), "bedroom")), kp) == {"open": "lights"})
check("A raw service call can't be put on a key", R._clean_action({"domain": "lock", "service": "unlock"}) is None)
check("Only This Room allows the home room; All Rooms allows every room",
      R.allowed_rooms({"rooms": "home", "home_room": "bedroom"}, ["bedroom", "office"]) == ["bedroom"]
      and R.allowed_rooms(rem, ["bedroom", "office"]) == ["bedroom", "office"])
check("Red now runs Bedtime, even while watching", R.resolve("red", False, dict(watching, map=R.map_for(rem, "bedroom")), kp)["scene"] == "scene.bedtime")
R.forget("0127A260301T0326", ws)
check("Forget removes the remote and deletes its platform login", R.by_user("uid-remote") is None and calls[-1][0] == "config/auth/delete")

# ── the running activity, joined by identity (the rig showed the sensor and the stored script use different keys) ──
ACTS = [{"key": "watch_apple_tv", "label": "Watch Apple TV", "source_eid": "media_player.family_room_family_room_apple_tv"},
        {"key": "watch_shield", "label": "Watch Shield", "source_eid": "media_player.family_room_shield"},
        {"key": "tv_off", "label": "TV Off", "source_eid": None}]
check("The sensor's watch_<area>_<source> key finds the stored Watch Apple TV by the source's own id",
      R._match_activity(ACTS, "watch_family_room_family_room_apple_tv", None)["key"] == "watch_apple_tv")
check("…an exact key still wins, and a label is only the last resort",
      R._match_activity(ACTS, "watch_shield", "Watch Apple TV")["key"] == "watch_shield"
      and R._match_activity(ACTS, "something_else", "Watch Shield")["key"] == "watch_shield")
check("…an unknown state is no activity", R._match_activity(ACTS, "unknown", "Watch Shield") is None)
UR = R.useful_rooms(["family_room", "network", "office"],
                    [{"entity_id": "media_player.tv", "device_id": "a"}, {"entity_id": "switch.port_1", "device_id": "b"},
                     {"entity_id": "light.desk", "area_id": "office"}],
                    [{"id": "a", "area_id": "family_room"}, {"id": "b", "area_id": "network"}])
check("All Rooms offers only rooms with something to control (not the network cupboard)", UR == ["family_room", "office"])

print("\n%d passed, %d failed" % (passed, len(failed)))
sys.exit(1 if failed else 0)
