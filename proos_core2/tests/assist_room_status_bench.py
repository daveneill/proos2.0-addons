"""
Assist room_status bench — run: python3 tests/assist_room_status_bench.py

Assist Redesign A1 (6 Aug): "confirm, don't assume" has to be a TOOL the agent
calls, not a slogan. room_status returns the room's live AV situation — the
ACTIVE volume endpoint (the speaker actually playing, or the TV-audio owner when
watching) and its REAL volume_level + muted flag — so the agent reads the truth
before it answers "is it muted?" or fires a volume command. This is the tool that
kills the "already muted" assumption (Dave, 6 Aug: the Office HomePod/Sonos bug).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import assist                                        # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


AVR = "media_player.marantz"
SON = "media_player.sonos"
HP = "media_player.office_homepod"

_AREAS = [{"area_id": "office", "name": "Office"},
          {"area_id": "bedroom", "name": "Bedroom"}]


class _Client:
    def __init__(self, states):
        self._states = states

    def snapshot(self, ids):
        return {i: self._states.get(i, {}) for i in ids}

    def area_registry(self):
        return _AREAS


class _Proj:
    def __init__(self, areas):
        self._areas = areas

    def load(self):
        return {"areas": self._areas}


def _runner(areas, states):
    return assist.ToolRunner(_Client(states), None, _Proj(areas), {})


ROOM = {"office": {"video_volume": [AVR], "audio_volume": [SON]}}


def _verdict(state, **att):
    return {"sensor.proos_activity_office": {"state": state, "attributes": att}}


# 1. Music on the Sonos: room_status names the Sonos as active and reads its REAL
#    volume + mute — the agent no longer guesses.
st = {SON: {"state": "playing",
            "attributes": {"friendly_name": "Office Sonos",
                           "volume_level": 0.4, "is_volume_muted": False,
                           "media_title": "So What"}}}
st.update(_verdict("idle", audio_entity=SON))
r = _runner(ROOM, st).t_room_status({"area_id": "office"})
check("active endpoint is the playing Sonos", r.get("active_endpoint") == SON)
check("context is audio (music)", r.get("context") == "audio")
# C1 (22 Aug 2026, Dave's go): ONE dialect for a volume everywhere Assist
# reads or speaks — percent. The raw 0-1 volume_level stops at this tool's
# door; the agent is handed "40%", so that is the number it says. One reply
# on Dave's screen gave "volume 0.1", "10%" and "volume 10" for the SAME
# number because we served it three dialects of one fact.
check("speaks the volume in PERCENT — '40%', never 0.4",
      (r.get("endpoints") or [{}])[0].get("volume") == "40%")
check("the raw 0-1 volume_level is NOT served",
      "volume_level" not in (r.get("endpoints") or [{}])[0])
check("reads the REAL mute state (not muted)",
      (r.get("endpoints") or [{}])[0].get("muted") is False)

# 2. THE OFFICE BUG: HomePod is the one playing and IS muted -> room_status says
#    muted True, so the agent can never claim "already muted" about the wrong one.
st = {HP: {"state": "playing",
           "attributes": {"friendly_name": "Office HomePod",
                          "volume_level": 0.2, "is_volume_muted": True}}}
st.update(_verdict("idle", audio_entity=HP))
r = _runner(ROOM, st).t_room_status({"area_id": "office"})
check("follows what's playing -> the HomePod", r.get("active_endpoint") == HP)
check("reports the HomePod is actually muted",
      (r.get("endpoints") or [{}])[0].get("muted") is True)

# 3. Watching -> context video, the active endpoint is the TV-audio owner (AVR).
st = {AVR: {"state": "on",
            "attributes": {"friendly_name": "Marantz", "volume_level": 0.55,
                           "is_volume_muted": False}}}
st.update(_verdict("watch_apple_tv", audio_entity=AVR))
r = _runner(ROOM, st).t_room_status({"area_id": "office"})
check("watching -> context video", r.get("context") == "video")
check("watching -> active endpoint is the AVR", r.get("active_endpoint") == AVR)

# 4. A room with NO volume endpoint -> empty, and a note that says so (Assist tells
#    the user plainly instead of pretending).
r = _runner({"office": {}}, _verdict("off")).t_room_status({"area_id": "office"})
check("no endpoint -> no active endpoint", r.get("active_endpoint") is None)
check("no endpoint -> empty endpoints list", r.get("endpoints") == [])

# 5. Accepts a room NAME, not just an area_id.
st = dict(st)
r = _runner(ROOM, st).t_room_status({"area_id": "Office"})
check("accepts a room name ('Office')", r.get("area_id") == "office")

# 6. Unknown room never crashes.
r = _runner(ROOM, {}).t_room_status({"area_id": "nope"})
check("unknown room -> no crash", isinstance(r, dict))

# 7. room_status is a UNIVERSAL tool (everyone can look).
names = [t["name"] for t in assist.TOOLS]
check("room_status is registered in TOOLS", "room_status" in names)
check("room_status has no gate (universal look tool)",
      "room_status" not in assist._TOOL_GATES)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
