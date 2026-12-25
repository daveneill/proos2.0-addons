"""
THE ROOM'S VOLUME ENDPOINTS ARE COMMITTED, NOT GUESSED.
Run: python3 tests/the_room_s_volume_is_committed_bench.py

Register 555, 20 Sep 2026. Stage 7 of the recovery plan.

MOTIVATING FAILURE (Dave, in his own words)
-------------------------------------------
    "the now playing cards are also all over the place and not like they were
     before as their were audio end points saved per room and that volume was
     defaulted to these now playing cards"

He is describing the v2 endpoint model, which has existed since 6 August:

    ProOS_Endpoint_Model_Spec_v2_2026-08-06.md, section 2
      video_volume[]   what plays the video's sound AND owns its volume
      audio_volume[]   what owns the music volume
      "It routes the volume service to the MATCHING volume endpoint list
       ... and to those entities only."

_normalise() has populated both keys for every committed room since that day.
NOTHING CARRIED THEM TO THE HOMEOWNER DASHBOARD. /project is installer-gated
and its own comment says the dashboard consumes membership through the mirrored
HA labels instead. Only `tvaudio` was ever mirrored -- and tvaudio is
video_volume[0], ONE entity out of two lists. So the dashboard re-derived the
room's volume from a brand ladder (Sonos, then HEOS, then HomePod, then
device_class) rather than reading what the installer committed.

THE RULES BEING PINNED
----------------------
1. Both lists are mirrored, and IN FULL -- v2 makes each a list on purpose
   ("TV sound to an AVR *and* a second-zone amp is allowed"), and mirroring
   only [0] is the exact mistake tvaudio already made.
2. They are managed labels: the mirror adds them on commit and removes them on
   de-commit, exactly like every other role label, and never touches a label it
   does not own (proos_pause_*, dashboard_*).
3. proos_tvaudio is UNCHANGED, so every existing reader keeps working.
4. An uncommitted room contributes nothing.
5. A room commissioned BEFORE the volume slots existed mirrors the same answer
   it has always behaved as -- video_volume falls back to the video-audio
   owner, audio_volume to the audio endpoints.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import project                                     # noqa: E402
from proos.project import (LABEL_AV, LABEL_TVAUDIO, LABEL_SPEAKER,      # noqa: E402
                           LABEL_VIDEO_VOLUME, LABEL_AUDIO_VOLUME,
                           _ROLE_LABELS, _is_managed, label_plan)

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(f"{name}: wanted {want!r} got {got!r}")
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


TV = "media_player.family_room_tv"
ATV = "media_player.family_room_apple_tv"
AVR = "media_player.family_room_marantz"
ZONE2 = "media_player.family_room_zone2"
SONOS = "media_player.family_room_sonos"
HOMEPOD = "media_player.family_room_homepod"


# ── 1 · A v2 RECORD MIRRORS BOTH LISTS, IN FULL ─────────────────────────────
# Written the way a commissioned room is stored: slots are the truth.
rec = {
    "committed": True,
    "slots": {
        "video": [{"entity": TV}],
        "audio": [{"entity": SONOS}, {"entity": HOMEPOD}],
        "video_audio": [{"entity": AVR}],
        "video_volume": [{"entity": AVR}, {"entity": ZONE2}],
        "audio_volume": [{"entity": SONOS}, {"entity": HOMEPOD}],
        "switch": None,
    },
    "sources": [ATV],
}
# The loader's OWN normaliser, called plainly. No hasattr guard: if it is ever
# renamed this bench must break loudly rather than quietly test nothing.
project._normalize_slots(rec)
plan = label_plan({"areas": {"family_room": rec}})

check("the AVR carries the video-volume label",
      LABEL_VIDEO_VOLUME in plan.get(AVR, set()), True)
check("  ...and so does the SECOND video-volume endpoint",
      LABEL_VIDEO_VOLUME in plan.get(ZONE2, set()), True)
check("the Sonos carries the audio-volume label",
      LABEL_AUDIO_VOLUME in plan.get(SONOS, set()), True)
check("  ...and so does the second audio endpoint",
      LABEL_AUDIO_VOLUME in plan.get(HOMEPOD, set()), True)
check("a video-volume endpoint is not also called a music-volume endpoint",
      LABEL_AUDIO_VOLUME in plan.get(AVR, set()), False)
check("  ...and the TV is neither",
      bool({LABEL_VIDEO_VOLUME, LABEL_AUDIO_VOLUME} & plan.get(TV, set())), False)

# ── 2 · proos_tvaudio IS UNCHANGED ──────────────────────────────────────────
# Every existing reader -- the dashboard's endpoint ladder, roomZoneVol, Pro --
# still finds exactly what it has always found. This build ADDS; it replaces
# nothing, because replacing it is a separate behaviour change.
check("proos_tvaudio still names the video-volume primary",
      LABEL_TVAUDIO in plan.get(AVR, set()), True)
check("  ...and is not spread across the rest of the list",
      LABEL_TVAUDIO in plan.get(ZONE2, set()), False)

# ── 3 · THEY ARE MANAGED LABELS ─────────────────────────────────────────────
# Managed means the mirror will ADD them on commit and REMOVE them when a room
# is de-committed. A label the mirror does not own is never removed, so an
# unmanaged volume label would stick to a device forever after re-commissioning.
check("the video-volume label is managed by the mirror", _is_managed(LABEL_VIDEO_VOLUME), True)
check("the music-volume label is managed by the mirror", _is_managed(LABEL_AUDIO_VOLUME), True)
check("  ...both are in the owned vocabulary",
      {LABEL_VIDEO_VOLUME, LABEL_AUDIO_VOLUME} <= _ROLE_LABELS, True)
# The labels this module must NEVER touch.
check("    ...and the installer's auto-clear label is still not ours",
      _is_managed("proos_pause_30s"), False)
check("    ...nor the dashboard's own",
      _is_managed("dashboard_irrigation"), False)

# ── 4 · AN UNCOMMITTED ROOM CONTRIBUTES NOTHING ─────────────────────────────
# A suggestion must never change HA until an installer commits it.
un = dict(rec)
un["committed"] = False
check("an uncommitted room mirrors no volume labels at all",
      label_plan({"areas": {"family_room": un}}), {})

# ── 5 · A PRE-v2 RECORD BEHAVES AS IT ALWAYS HAS ────────────────────────────
# A room commissioned before the volume slots existed carries tvaudio and a
# list of speakers and nothing else. _normalise() auto-binds: video_volume ->
# the TV-sound owner, audio_volume -> the audio endpoints. The mirror must
# therefore produce the answer that room has ALWAYS behaved as, not an empty
# one, or upgrading Core would silently take a working room's volume away.
# The `audio` key, not `speakers`: MEASURED, both shapes exist in the history
# and _normalize_slots reads both, but label_plan and _area_members read only
# `audio` -- so a record carrying ONLY `speakers` mirrors no membership at all.
# That is pre-existing, it is not this build's business, and it is recorded in
# the register as named-and-not-fixed rather than quietly repaired here.
legacy = {"committed": True, "display": TV, "sources": [ATV],
          "audio": [SONOS], "tvaudio": AVR}
project._normalize_slots(legacy)
lp = label_plan({"areas": {"family_room": legacy}})
check("a pre-v2 room's TV-sound owner becomes its video-volume endpoint",
      LABEL_VIDEO_VOLUME in lp.get(AVR, set()), True)
check("  ...and its speaker owns its own music volume",
      LABEL_AUDIO_VOLUME in lp.get(SONOS, set()), True)
check("    ...with proos_tvaudio exactly where it always was",
      LABEL_TVAUDIO in lp.get(AVR, set()), True)
check("      ...and membership untouched",
      LABEL_AV in lp.get(SONOS, set()) and LABEL_SPEAKER in lp.get(SONOS, set()), True)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
for f in FAIL:
    print("  FAIL", f)
sys.exit(1 if FAIL else 0)
