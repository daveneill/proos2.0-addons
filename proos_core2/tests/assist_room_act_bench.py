"""
Assist room act-tools bench — run: python3 tests/assist_room_act_bench.py

Assist Redesign A2 (6 Aug): the agent acts on a ROOM, and the endpoint model
resolves the target — room_volume / room_media drive the room's ACTIVE endpoint
(the speaker actually playing, or the TV-audio owner when watching). Mute is
DETERMINISTIC: it SETS the mute flag, it never reads a stale state and says
"already muted". Named a room with no volume endpoint -> it says so, never sprays.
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
_AREAS = [{"area_id": "office", "name": "Office"}]


class _Client:
    def __init__(self, states):
        self._states = states
        self.calls = []                       # every call_service, in order

    def snapshot(self, ids):
        return {i: self._states.get(i, {}) for i in ids}

    def area_registry(self):
        return _AREAS

    def call_service(self, domain, service, entity_id, data=None):
        self.calls.append((domain, service, entity_id, data or {}))
        return {"ok": True}


class _Proj:
    def __init__(self, areas):
        self._areas = areas

    def load(self):
        return {"areas": self._areas}


def _runner(states, areas=None):
    c = _Client(states)
    return assist.ToolRunner(c, None, _Proj(areas or {"office": ROOM}), {}), c


ROOM = {"video_volume": [AVR], "audio_volume": [SON]}


def _verdict(state, **att):
    return {"sensor.proos_activity_office": {"state": state, "attributes": att}}


# ── room_volume ─────────────────────────────────────────────────────────────
# 1. "turn it up" -> volume_up on the active (playing) endpoint
st = _verdict("idle", audio_entity=SON)
r, c = _runner(st)
out = r.t_room_volume({"area_id": "office", "action": "up"})
check("up -> volume_up on the playing Sonos",
      ("media_player", "volume_up", SON) in [(d, s, e) for d, s, e, _ in c.calls])

# 2. mute -> volume_mute is_volume_muted True on what's playing (the HomePod)
st = _verdict("idle", audio_entity=HP)
r, c = _runner(st)
out = r.t_room_volume({"area_id": "office", "action": "mute"})
muted = [(e, dta.get("is_volume_muted")) for d, s, e, dta in c.calls if s == "volume_mute"]
check("mute -> SETS mute True on the HomePod (deterministic)", (HP, True) in muted)

# 3. unmute -> SETS mute False (never 'already muted')
r, c = _runner(_verdict("idle", audio_entity=HP))
r.t_room_volume({"area_id": "office", "action": "unmute"})
check("unmute -> SETS mute False",
      (HP, False) in [(e, dta.get("is_volume_muted")) for d, s, e, dta in c.calls if s == "volume_mute"])

# 4. C1 (22 Aug 2026): level is a PERCENT, nothing else. "set it to 1" used
#    to be read as 1.0 on the machine's 0-1 scale — FULL VOLUME — because
#    anything <= 1 was treated as the raw scale. The judgement about what a
#    person MEANT belongs to the agent (Dave's ruling); the pipe carries one
#    unambiguous unit. 0.5 now means half a percent, and 1 means 1%.
r, c = _runner(_verdict("idle", audio_entity=SON))
r.t_room_volume({"area_id": "office", "action": "set", "level": 0.5})
check("set 0.5 -> HALF A PERCENT (0.005), not half volume",
      any(s == "volume_set" and dta.get("volume_level") == 0.005 for d, s, e, dta in c.calls))

c.calls.clear()
r.t_room_volume({"area_id": "office", "action": "set", "level": 1})
check("set 1 -> 1% (0.01), NEVER full volume — the trap is closed",
      any(s == "volume_set" and dta.get("volume_level") == 0.01 for d, s, e, dta in c.calls)
      and not any(s == "volume_set" and dta.get("volume_level") == 1.0 for d, s, e, dta in c.calls))

# 5. set 50 (0-100 form) -> converted to 0.5
r, c = _runner(_verdict("idle", audio_entity=SON))
r.t_room_volume({"area_id": "office", "action": "set", "level": 50})
check("set 50 -> converted to volume_level 0.5",
      any(s == "volume_set" and dta.get("volume_level") == 0.5 for d, s, e, dta in c.calls))

# 6. watching -> volume acts on the TV-audio owner (AVR), context video
r, c = _runner(_verdict("watch_apple_tv", audio_entity=AVR))
r.t_room_volume({"area_id": "office", "action": "down"})
check("watching -> volume_down on the AVR",
      ("media_player", "volume_down", AVR) in [(d, s, e) for d, s, e, _ in c.calls])

# 7. no volume endpoint -> says so, fires NOTHING
r, c = _runner(_verdict("off"), areas={"office": {}})
out = r.t_room_volume({"area_id": "office", "action": "up"})
check("no endpoint -> no service calls", c.calls == [])
check("no endpoint -> a spoken 'nothing to control' message",
      isinstance(out, dict) and (out.get("message") or out.get("error")))

# 8. bad action -> error, no calls
r, c = _runner(_verdict("idle", audio_entity=SON))
out = r.t_room_volume({"area_id": "office", "action": "explode"})
check("unknown action -> error, no calls", out.get("error") and c.calls == [])

# ── room_media ──────────────────────────────────────────────────────────────
# 9. pause -> media_pause on the active player
r, c = _runner(_verdict("idle", audio_entity=SON))
r.t_room_media({"area_id": "office", "action": "pause"})
check("pause -> media_pause on the Sonos",
      ("media_player", "media_pause", SON) in [(d, s, e) for d, s, e, _ in c.calls])

# 10. next -> media_next_track
r, c = _runner(_verdict("idle", audio_entity=SON))
r.t_room_media({"area_id": "office", "action": "next"})
check("next -> media_next_track",
      any(s == "media_next_track" for d, s, e, dta in c.calls))

# 11. play -> media_play
r, c = _runner(_verdict("idle", audio_entity=SON))
r.t_room_media({"area_id": "office", "action": "play"})
check("play -> media_play", any(s == "media_play" for d, s, e, dta in c.calls))

# ── registration ────────────────────────────────────────────────────────────
names = [t["name"] for t in assist.TOOLS]
check("room_volume registered", "room_volume" in names)
check("room_media registered", "room_media" in names)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
