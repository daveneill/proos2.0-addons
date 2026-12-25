"""A voice satellite's own speaker never holds a room on — run: python3 tests/a_voice_speaker_never_holds_a_room_bench.py

Register 1110. Dave, 31 Oct 09:37: "office is idle and media card showing but in the Office sonos its set to
autoclear in 30 secs ?" Read on his box: sensor.proos_activity_office idle since 07:13Z, members the Office Sonos
(paused, proos_pause_30s) AND media_player.satellite1_cfeacc_sat1_media_player (idle, no pause label). A voice
satellite's speaker rests at idle for ever between answers, so the room could never fall to Off.

DRIVEN: musicstat.decide_music with the Office's own two speakers. A wiring block pins that ctlbridge feeds the
voice set from the registry and the dashboard never holds a resting satellite speaker's card (source checks, named
as such). Fails on 1.0.1234: the room reads Idle.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import musicstat as M          # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s\n        wanted %r\n        got    %r" % (name, want, got))


NOW = 1_800_000_000.0
SON, SAT = "media_player.office_office", "media_player.satellite1_cfeacc_sat1_media_player"
REC = {"committed": True, "kind": "music", "area_id": "office", "name": "Office", "speakers": [SON, SAT]}
P30 = {SON: 30}
VOICE = {SAT}


def snap(son, son_age, sat="idle", title="Easy On Me"):
    return {SON: {"state": son, "last_changed": NOW - son_age, "attributes": {"media_title": title}},
            SAT: {"state": sat, "last_changed": NOW - 99999, "attributes": {}}}


# 1. the case on his box: Sonos paused past 30 s, satellite resting
d = M.decide_music(REC, snap("paused", 9000), None, P30, NOW, voice=VOICE)
check("Sonos past its 30 s clear + resting satellite -> the Office is Off", (d or {}).get("state"), "off")
check("  ...and says plain Off", (d or {}).get("label"), "Off")
d0 = M.decide_music(REC, snap("paused", 9000), None, P30, NOW)
check("without knowing the satellite it stayed Idle (the defect, kept as the control)", (d0 or {}).get("state"), "idle")

# 2. inside the clear window the room is still Paused
d = M.decide_music(REC, snap("paused", 10), None, P30, NOW, voice=VOICE)
check("Sonos paused 10 s -> the Office is still Paused", ((d or {}).get("state"), (d or {}).get("label")), ("idle", "Paused"))
check("  ...and the Sonos, not the satellite, is the room's speaker", (d or {}).get("source"), SON)

# 3. playing still counts, from either speaker
d = M.decide_music(REC, snap("playing", 5), None, P30, NOW, voice=VOICE)
check("Sonos playing -> Playing", (d or {}).get("state"), "playing")
d = M.decide_music(REC, snap("off", 9000, sat="playing"), None, P30, NOW, voice=VOICE)
check("the satellite PLAYING still counts (it can play music)", (d or {}).get("state"), "playing")

# 4. a resting satellite is never called "auto-cleared"
d = M.decide_music(REC, snap("off", 9000), None, P30, NOW, voice=VOICE)
check("Sonos off + resting satellite -> Off, not marked auto-cleared", ((d or {}).get("state"), (d or {}).get("auto_cleared")), ("off", None))

# 5. a room whose only speaker is a satellite reads Off at rest
d = M.decide_music(dict(REC, speakers=[SAT]), snap("off", 0), None, P30, NOW, voice=VOICE)
check("satellite-only room at rest -> Off", (d or {}).get("state"), "off")

# 6. wiring (source checks)
CB = open(os.path.join(HERE, "..", "proos", "ctlbridge.py"), encoding="utf-8").read()
check("WIRING: both music calls pass the voice set", CB.count("voice=self._voice_spk()"), 2)
check("WIRING: the voice set is media_players sharing a device with an assist_satellite",
      bool(re.search(r'startswith\("assist_satellite\."\)', CB)) and "def _voice_spk(self)" in CB, True)
DASH = open(os.path.join(HERE, "..", "..", "deploy", "dashboard.html"), encoding="utf-8").read()
check("WIRING: the dashboard never holds a resting satellite speaker's card",
      "return isAudioPlayer(e)&&!_isVoiceSatSpeaker(e)&&_pauseHeld(e);" in DASH
      and "k.indexOf('assist_satellite.')===0" in DASH, True)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
