"""
Audio-or-video bench — run: python3 tests/tv_music_fallback_bench.py

MOTIVATING GAP (found in spec review, confirmed by Dave 1 Aug 2026)
-------------------------------------------------------------------
A tv-kind room is display-led: with the display OFF and a committed speaker
playing on its own (AirPlay straight to the room's Sonos), the room reported
Off while music was audibly playing. Dave: "yes it needs to be audio or video
maybe tied to TV input on audio unless there is a more reliable way."

THE MORE RELIABLE WAY, PINNED HERE
----------------------------------
The speaker's own `playing` state — direct, brand-agnostic, concrete-entity
evidence. NOT the TV/AVR input: input mapping is brand-shaped (AirPlay/HEOS
streams play regardless of the selected input on some brands), and brand
behaviour belongs in the integration alone (standing rule, 31 Jul).

RULES
-----
1. Ladder verdict OFF + committed speaker PLAYING -> the music status
   publishes instead (playing / listen / metadata / grouping).
2. The display owns the room whenever it is on: any active or held ladder
   verdict is NEVER overridden.
3. Idle or stopped speakers never resurrect an off room. A PAUSED speaker does (register 1018, Dave 26 Oct:
   "paused is not room off") and the room says "Paused"; the installer's auto-clear window still clears it,
   unchanged, inside the override.
4. decide() itself is untouched — this is dispatch. Fail-open: any error
   means the ladder's verdict stands exactly as before.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos.ctlbridge import ActivityPublisher                  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(f"{name}: wanted {want!r} got {got!r}")
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


class Dummy:                       # the bridge surface _music_override touches
    _INTENT_WINDOW_S = 180
    _OFF_WINDOW_S = 300            # "Off is off" — tv_off gets the wide window

    def __init__(self):
        self._last = {}            # last PUBLISHED verdict per sensor

    def _pause_cfg(self):
        return dict(PAUSE)

    # RE-PINNED 31 Oct 2026 (register 1110, Dave 09:37: the Office satellite's own speaker held the room Idle): the
    # bridge now also hands the music producer its voice-satellite speakers. None here — these rooms have none.
    def _voice_spk(self):
        return set()


PAUSE = {}
B = Dummy()
ov = ActivityPublisher._music_override

SONOS = "media_player.family_sonos"
TV_REC = {"name": "Family Room", "area_id": "family_room", "kind": "tv",
          "committed": True, "display": "media_player.family_tv",
          "sources": ["media_player.family_atv"], "speakers": [SONOS],
          "audio": []}
OFF = {"state": "off", "held_now": False}
NOW = __import__("time").time()


def sp(state, ago=5, **attrs):
    return {"state": state, "attributes": attrs, "last_changed": NOW - ago}


# ── 1. the gap itself: settled off + speaker playing -> music status ───────
md = ov(B, TV_REC, {SONOS: sp("playing", media_title="Blue in Green")}, {}, OFF)
check("off room with playing speaker is overridden", md is not None, True)
check("  state is playing", md and md["state"], "playing")
check("  activity_key listen", md and md["activity_key"], "listen")
check("  now-playing carried", md and md.get("media_title"), "Blue in Green")

# ── 2. the display owns the room whenever the ladder has anything ──────────
check("an active verdict is never overridden",
      ov(B, TV_REC, {SONOS: sp("playing")}, {},
         {"state": "watch_apple_tv", "held_now": False}), None)
check("a HELD off is never overridden (ladder still deciding)",
      ov(B, TV_REC, {SONOS: sp("playing")}, {},
         {"state": "off", "held_now": True}), None)

# ── 3. PLAYING and PAUSED hold the room; idle and stopped never do ──────────
check("idle speaker leaves the room off",
      ov(B, TV_REC, {SONOS: sp("idle")}, {}, OFF), None)
check("stopped speaker leaves the room off",
      ov(B, TV_REC, {SONOS: sp("stopped")}, {}, OFF), None)
# REGISTER 1018 — re-pinned to Dave's ruling ("paused is not room off"); this line used to pin the opposite
# ("paused speaker leaves the room off"), which is how the Bedroom read Off on Pro and Paused on the dashboard.
_pz = ov(B, TV_REC, {SONOS: sp("paused")}, {}, OFF)
check("paused speaker holds the room — paused is not off (1018)", (_pz or {}).get("state"), "idle")
check("  …and the room says Paused, the speaker's own word", (_pz or {}).get("label"), "Paused")
PAUSE[SONOS] = 30
check("  …but the installer's auto-clear still clears it on its clock (paused 60s, timer 30s)",
      ov(B, TV_REC, {SONOS: sp("paused", ago=60)}, {}, OFF), None)
check("  …and holds it inside the timer (paused 5s, timer 30s)",
      (ov(B, TV_REC, {SONOS: sp("paused", ago=5)}, {}, OFF) or {}).get("label"), "Paused")
PAUSE.clear()
check("a paused speaker relaying the TV input is still not the room",
      ov(B, TV_REC, {SONOS: sp("paused", source="TV")}, {}, OFF), None)
check("cleared speaker leaves the room off",
      ov(B, TV_REC, {SONOS: sp("off")}, {}, OFF), None)

# ── 4. fail-open on anything malformed ─────────────────────────────────────
check("no snapshot entry -> None (never invents)", ov(B, TV_REC, {}, {}, OFF), None)
check("no audio members -> None",
      ov(B, dict(TV_REC, speakers=[], audio=[]),
         {SONOS: sp("playing")}, {}, OFF), None)
check("no verdict dict -> None", ov(B, TV_REC, {SONOS: sp("playing")}, {}, None), None)

# ── 5. grouping still resolves inside the override ─────────────────────────
md = ov(B, TV_REC,
        {SONOS: sp("playing", group_members=["media_player.office_office",
                                             SONOS])},
        {"media_player.office_office": "Office"}, OFF)
check("cross-room group attributed to its origin",
      md and md.get("grouped_to"), "Office")
check("  label says so", md and md["label"], "Playing (grouped to Office)")

# ── 6. DAMPING (recorder 1 Aug 12:30-13:03): never flap out of a watch ─────
# The Frame's evidence wobbles a sweep mid-watch while the speaker carries TV
# audio; the undamped override flapped watch_apple_tv <-> playing, popping
# the music card in and out. Rule: override only from a SETTLED room.
SNAP_PLAY = {SONOS: sp("playing", media_title="x")}
B._last = {"sensor.proos_activity_family_room": "watch_apple_tv"}
check("display blip mid-watch does NOT flip to playing",
      ov(B, TV_REC, SNAP_PLAY, {}, OFF), None)
B._last = {"sensor.proos_activity_family_room": "off"}
check("settled off room still overrides", ov(B, TV_REC, SNAP_PLAY, {}, OFF) is not None, True)
B._last = {"sensor.proos_activity_family_room": "playing"}
check("already-playing room keeps overriding", ov(B, TV_REC, SNAP_PLAY, {}, OFF) is not None, True)
B._last = {}
check("never-published room may override", ov(B, TV_REC, SNAP_PLAY, {}, OFF) is not None, True)
B._last = {}

# ── 7. the user's OFF wins + phantom-proof evidence (Bedroom, 1 Aug 13:17:
# room off -> verdict off -> 'playing' 2s later; the Sonos Amp kept
# reporting the dead TV session as playing on its TV input) ─────────────────
import datetime as _dt2

def tvoff_script(ago):
    iso = _dt2.datetime.now(_dt2.timezone.utc) - _dt2.timedelta(seconds=ago)
    return {"state": "off", "attributes": {"last_triggered": iso.isoformat()}}

SCRIPT = "script.proos_family_room_tv_off"

# gate 1: intent window — tv_off fired 60s ago blocks the override
snap = {SONOS: sp("playing", media_title="x"), SCRIPT: tvoff_script(60)}
check("recent tv_off intent blocks the override (off stays off)",
      ov(B, TV_REC, snap, {}, OFF), None)
snap = {SONOS: sp("playing", media_title="x"), SCRIPT: tvoff_script(400)}
check("  expired intent window allows real music again",
      ov(B, TV_REC, snap, {}, OFF) is not None, True)
# 2 Aug 08:45: the Family Room panel resurrected itself 157s after tv_off
# (off-from-app quirk). "Off is off." The OFF intent window is 300s — wider
# than the watch window — so a 250s-old tv_off STILL blocks the override.
snap = {SONOS: sp("playing", media_title="x"), SCRIPT: tvoff_script(250)}
check("tv_off at 250s still blocks (OFF window is 300s, not 180s)",
      ov(B, TV_REC, snap, {}, OFF), None)

# gate 2: THE DUAL-ROLE ENDPOINT MUST SAY WHICH JOB IT IS DOING
# (19 Aug 2026, register 230). This gate used to exclude the room's
# TV-audio endpoint by ROLE — "it is the TV session, never standalone
# evidence" — and that rule beat a reading on Dave's own box: the Family
# Room Sonos IS the TV audio, and it sat there playing Triple M 80s
# (media_content_id x-sonosapi-hls:…, media_channel "Triple M 80s", no
# source) fourteen hours after the TV went off, while the room reported
# Off, stamped verified, and the house line said "All quiet".
#
# The role filter is replaced by the endpoint's OWN reading: it counts
# when it NAMES what it is playing. A relay of a dead TV session names
# nothing — that is what the 1 Aug Bedroom case actually looked like —
# so the protection stands without a rule about roles.
rec_tvaud = dict(TV_REC, tvaudio=SONOS)
check("tvaudio endpoint relaying — naming nothing — is not evidence",
      ov(B, rec_tvaud, {SONOS: sp("playing")}, {}, OFF), None)
check("tvaudio endpoint on its TV input is not evidence either",
      ov(B, rec_tvaud, {SONOS: sp("playing", source="TV")}, {}, OFF), None)
check("tvaudio endpoint NAMING its own music IS evidence",
      (ov(B, rec_tvaud,
          {SONOS: sp("playing", media_title="Blue in Green")}, {}, OFF)
       or {}).get("state"), "playing")
# The exact reading taken off Dave's box, 19 Aug 12:02.
FAMILY_ROOM_LIVE = sp("playing",
                      media_content_id="x-sonosapi-hls:scatriplem_svc_380s",
                      media_content_type="music",
                      media_channel="Triple M 80s",
                      volume_level=0.12)
check("HIS ROOM, HIS READING: the Family Room reads as music, not Off",
      (ov(B, rec_tvaud, {SONOS: FAMILY_ROOM_LIVE}, {}, OFF)
       or {}).get("state"), "playing")

# gate 3: phantom filter — playing on source 'TV' is a dead session relay
check("speaker playing on its TV input never resurrects the room",
      ov(B, TV_REC, {SONOS: sp("playing", source="TV")}, {}, OFF), None)
check("  the same speaker on real music still counts",
      ov(B, TV_REC, {SONOS: sp("playing", source="Spotify")}, {}, OFF)
      is not None, True)

# ── 8. the auto-clear timeout works in tv rooms too — for audio sessions ───
# (Dave, 1 Aug: "the clear timeout can still be used, it will just work for
# when the room is getting used playing audio.") Pause holds as Idle for the
# window, then falls to Off; resting speakers can never START an Idle.
PAUSE.clear(); PAUSE[SONOS] = 30

B._last = {"sensor.proos_activity_family_room": "playing"}
md = ov(B, TV_REC, {SONOS: sp("paused", ago=10, source="Spotify")}, {}, OFF)
check("paused music session holds as Idle inside the window",
      md and md["state"], "idle")
B._last = {"sensor.proos_activity_family_room": "idle"}
md = ov(B, TV_REC, {SONOS: sp("paused", ago=10, source="Spotify")}, {}, OFF)
check("  and keeps holding sweep after sweep", md and md["state"], "idle")
check("window expired -> falls to Off (override withdraws)",
      ov(B, TV_REC, {SONOS: sp("paused", ago=40, source="Spotify")}, {}, OFF),
      None)
B._last = {"sensor.proos_activity_family_room": "off"}
check("a resting speaker can never START an Idle on an off room",
      ov(B, TV_REC, {SONOS: sp("idle", ago=9999)}, {}, OFF), None)
PAUSE.clear()
B._last = {}

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
