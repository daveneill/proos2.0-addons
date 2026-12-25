"""
Endpoint v2 — Stage V0 bench. Run: python3 tests/endpoint_v2_volume_bench.py

ProOS_Endpoint_Model_Spec_v2_2026-08-06 §3/§6: the room record gains
`video_volume[]` and `audio_volume[]` slots, derived BOTH directions, and it is
purely ADDITIVE — the legacy fields and the existing video/audio/video_audio
slots stay byte-identical (regression), while the two new lists appear so V1+
(Pro binding, Assist volume) can read one source of truth.

Decisions pinned 6 Aug (confirmed by Dave):
  * a speaker owns its own volume -> audio auto-binds into audio_volume;
  * the TV-sound owner (old `tvaudio`) owns the video volume -> video_volume;
  * a record written before the volume slots existed loads byte-identically
    (video_volume defaults to video_audio, audio_volume defaults to audio).
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import project                                        # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(f"{name}: wanted {want!r} got {got!r}")
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


TV = "media_player.living_room_tv"
SHIELD = "media_player.living_room_shield_2"
AVR = "media_player.marantz_sr5014"
SONOS = "media_player.family_room_family_room"
SPK2 = "media_player.office_speaker"


def write_project(areas):
    fd, path = tempfile.mkstemp(suffix=".json")
    with os.fdopen(fd, "w") as fh:
        json.dump({"version": 3, "areas": areas}, fh)
    return path


# ── 1. legacy room (TV + Sonos as tvaudio) gains the two volume slots ──────
legacy = {"name": "Living Room", "area_id": "living_room", "kind": "tv",
          "committed": True, "display": TV, "sources": [SHIELD, AVR],
          "speakers": [SONOS], "audio": [SONOS], "tvaudio": SONOS,
          "inputs": {}, "avswitch": {"entity": AVR}}
p = write_project({"living_room": legacy})
rec = project.load(p)["areas"]["living_room"]
s = rec["slots"]
check("audio_volume slot auto-binds the audio endpoint",
      [x["entity"] for x in s.get("audio_volume", [])], [SONOS])
check("video_volume slot carries the TV-sound owner (old tvaudio)",
      [x["entity"] for x in s.get("video_volume", [])], [SONOS])
check("record exposes video_volume list", rec.get("video_volume"), [SONOS])
check("record exposes audio_volume list", rec.get("audio_volume"), [SONOS])
# REGRESSION — nothing the old model produced may change
check("REGRESSION display unchanged", rec["display"], TV)
check("REGRESSION tvaudio unchanged", rec["tvaudio"], SONOS)
check("REGRESSION video slot unchanged",
      [x["entity"] for x in s.get("video", [])], [TV])
check("REGRESSION video_audio slot still present",
      [x["entity"] for x in s.get("video_audio", [])], [SONOS])

# ── 2. music room (two speakers) → both are audio_volume, no video_volume ──
music = {"name": "Office", "area_id": "office", "kind": "music",
         "committed": True, "display": None, "sources": [],
         "speakers": [SONOS, SPK2], "audio": [SONOS, SPK2], "tvaudio": None,
         "inputs": {}, "avswitch": None}
p = write_project({"office": music})
rec = project.load(p)["areas"]["office"]
check("music room: audio_volume mirrors both speakers",
      [x["entity"] for x in rec["slots"]["audio_volume"]], [SONOS, SPK2])
check("music room: no video_volume",
      [x["entity"] for x in rec["slots"].get("video_volume", [])], [])
check("music room: audio_volume list", rec["audio_volume"], [SONOS, SPK2])

# ── 3. slot-bearing record WITH explicit volume slots (future Pro) ──────────
# Here the AVR plays + owns the TV sound (video_volume), the Sonos owns music.
SLOTTED = {"name": "Theatre", "area_id": "theatre", "committed": True,
           "sources": [], "display": None, "speakers": [], "audio": [],
           "tvaudio": None, "inputs": {}, "avswitch": None,
           "slots": {"video": [{"entity": TV}],
                     "audio": [{"entity": SONOS}],
                     "video_audio": [{"entity": AVR}],
                     "video_volume": [{"entity": AVR}],
                     "audio_volume": [{"entity": SONOS}],
                     "switch": {"entity": AVR}}}
p = write_project({"theatre": SLOTTED})
rec = project.load(p)["areas"]["theatre"]
check("slot-bearing: tvaudio derives from video_volume primary",
      rec["tvaudio"], AVR)
check("slot-bearing: video_volume list", rec["video_volume"], [AVR])
check("slot-bearing: audio_volume list", rec["audio_volume"], [SONOS])

# ── 4. slot-bearing WITHOUT the new keys (a Stage-3 record) loads identical ─
OLD_SLOTS = {"name": "Old", "area_id": "old", "committed": True, "sources": [],
             "display": None, "speakers": [], "audio": [], "tvaudio": None,
             "inputs": {}, "avswitch": None,
             "slots": {"video": [{"entity": TV}],
                       "audio": [{"entity": SONOS}],
                       "video_audio": [{"entity": SONOS}], "switch": None}}
p = write_project({"old": OLD_SLOTS})
rec = project.load(p)["areas"]["old"]
check("back-compat: audio_volume defaults to audio when key absent",
      rec["audio_volume"], [SONOS])
check("back-compat: video_volume defaults to video_audio when key absent",
      rec["video_volume"], [SONOS])
check("back-compat: tvaudio still video_audio[0] (byte-identical to Stage 3)",
      rec["tvaudio"], SONOS)

# ── 5. renames propagate into the two new volume slots ─────────────────────
NEWSON = "media_player.family_room_family_room_9"
r = dict(legacy)
r["anchors"] = {SONOS: {"platform": "sonos", "unique_id": "uuid-son",
                        "device_id": "d"}}
r["slots"] = {"video": [{"entity": TV}], "audio": [{"entity": SONOS}],
              "video_audio": [{"entity": SONOS}],
              "video_volume": [{"entity": SONOS}],
              "audio_volume": [{"entity": SONOS}], "switch": None}
reg = [{"entity_id": NEWSON, "platform": "sonos", "unique_id": "uuid-son",
        "device_id": "d"}]
out, renames = project.reconcile_identities(r, reg)
check("rename rewrites the video_volume slot",
      [x["entity"] for x in out["slots"]["video_volume"]], [NEWSON])
check("rename rewrites the audio_volume slot",
      [x["entity"] for x in out["slots"]["audio_volume"]], [NEWSON])

# ── 6. uncommitted rooms are still untouched ───────────────────────────────
p = write_project({"u": dict(legacy, area_id="u", committed=False)})
rec = project.load(p)["areas"]["u"]
check("an uncommitted room gains no slots", "slots" in rec, False)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
for f in FAIL:
    print("  FAIL", f)
sys.exit(1 if FAIL else 0)
