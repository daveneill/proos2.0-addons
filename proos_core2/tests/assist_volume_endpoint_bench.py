"""
Assist volume routing bench — run: python3 tests/assist_volume_endpoint_bench.py

Endpoint Model Spec v2 (6 Aug), V3: a voice volume command ("louder", "mute")
targets the room's VOLUME ENDPOINT for the current context, not every media
player in the area (the old device_control default, which moved the wrong
device). Watching -> video-volume endpoint; music playing -> audio-volume;
otherwise the room's committed audio-volume. No endpoint -> Assist says so.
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


class _Proj:
    def __init__(self, areas):
        self._areas = areas

    def load(self):
        return {"areas": self._areas}


class _Client:
    def __init__(self, states, areas=None):
        self._states = states
        self._areas = areas or []

    def snapshot(self, ids):
        return {i: self._states.get(i, {}) for i in ids}

    def area_registry(self):
        return self._areas


class _Runner:
    def __init__(self, areas, states):
        self.project = _Proj(areas)
        self.client = _Client(states)


ROOM = {"video_volume": [AVR], "audio_volume": [SON]}
HP = "media_player.office_homepod"


def _verdict(state, **att):
    return {"sensor.proos_activity_lr": {"state": state, "attributes": att}}


# 1. watching -> the verdict's audio_entity (the TV-audio / AVR), context video
r = _Runner({"lr": ROOM}, _verdict("watch_apple_tv", audio_entity=AVR))
t, ctx = assist._room_vol_targets(r, "lr")
check("watching -> verdict audio_entity, context video", t == [AVR] and ctx == "video")

# 2. music: the verdict already names the PLAYING speaker -> drive exactly that
r = _Runner({"lr": ROOM}, _verdict("idle", audio_entity=SON))
t, ctx = assist._room_vol_targets(r, "lr")
check("music -> the verdict's active audio device (Sonos)", t == [SON] and ctx == "audio")

# 3. THE OFFICE BUG: HomePod is the one playing -> verdict names it -> drive it,
#    not the Sonos. Then the Sonos becomes the one playing -> drive the Sonos.
r = _Runner({"lr": ROOM}, _verdict("idle", audio_entity=HP))
t, ctx = assist._room_vol_targets(r, "lr")
check("HomePod playing -> drive the HomePod (follows what's playing)", t == [HP] and ctx == "audio")

# 4. verdict names no audio device -> fall back to the committed audio-volume
r = _Runner({"lr": ROOM}, _verdict("off"))
t, ctx = assist._room_vol_targets(r, "lr")
check("no verdict audio -> fall back to committed audio-volume", t == [SON] and ctx == "audio")

# 5. no verdict audio, watching, video-only room -> video-volume endpoint
r = _Runner({"lr": {"video_volume": [AVR]}}, _verdict("watch_shield"))
t, ctx = assist._room_vol_targets(r, "lr")
check("watching, no verdict audio -> committed video-volume", t == [AVR] and ctx == "video")

# 6. no volume endpoint anywhere -> nothing (Assist says so, never sprays)
r = _Runner({"lr": {}}, _verdict("off"))
t, ctx = assist._room_vol_targets(r, "lr")
check("no volume endpoint -> ([], None)", t == [] and ctx is None)

# 7. an unknown room never crashes
t, ctx = assist._room_vol_targets(_Runner({}, {}), "nope")
check("unknown room -> ([], None), no crash", t == [] and ctx is None)

# ── _area_from_text: a NAMED room ("mute the office") resolves deterministically
# so it never goes to the model (which assumed "already muted"), Dave 6 Aug ──
class _RunnerA:
    def __init__(self, areas):
        self.client = _Client({}, areas)


_areas = [{"area_id": "office", "name": "Office"},
          {"area_id": "becs_office", "name": "Bec's Office"},
          {"area_id": "bedroom", "name": "Bedroom"}]
ra = _RunnerA(_areas)
check("'mute the office' -> the Office area",
      assist._area_from_text(ra, "mute the office") == ("office", "Office"))
check("longest name wins ('Bec's Office' over 'Office')",
      assist._area_from_text(ra, "unmute bec's office") == ("becs_office", "Bec's Office"))
check("'turn up the bedroom' -> the Bedroom",
      assist._area_from_text(ra, "turn up the bedroom") == ("bedroom", "Bedroom"))
check("no room named -> (None, None), keeps current-room scope",
      assist._area_from_text(ra, "mute") == (None, None))

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
