"""C2 SLICE 2 — a music command has NO DOOR that reaches a camera's
speaker. Driven end to end, with the camera speaker planted everywhere it
could plausibly leak.
Run: python3 tests/camera_speaker_never_music_bench.py

23 Aug 2026, register 264 (Dave's ruled proposal, slice 2: "proof +
refusal wording that music acts can never land on a camera speaker").
The finding of the proof, stated plainly: THE DOOR DOES NOT EXIST. Every
music act is ROOM-scoped — none accepts an entity id — and every resolver
behind them draws from the COMMITTED record or the engine's own players:

  room_volume / room_media -> _room_vol_targets -> the verdict's
      audio_entity (decide_music: committed speakers only) or the
      record's committed volume endpoints. No committed endpoint -> a
      plain message and NOTHING fires — never "spray the area's players"
      (the old device_control default this replaced).
  music_play -> _room_ma_speaker -> music_assistant-platform players
      only; a unifiprotect camera speaker can never qualify. Its refusal
      already says the true thing — "no committed music speaker in that
      room" — and slice 1's served facts (media_in_no_room, kind
      "camera") are what let the model NAME the camera when explaining.

DRIVEN — the real functions, camera speaker present and even PLAYING:
 1. decide_music never elects the camera as the room's audio_entity,
    even while the camera speaker is the only thing making sound
 2. _room_vol_targets: no committed endpoint -> ([], None) even with the
    camera in the room; committed endpoints -> exactly those
 3. room_volume / room_media on such a room: the plain message, and NOT
    ONE service call leaves the building (the client counts)
 4. _room_ma_speaker: the camera speaker is the ONLY media_player in the
    room -> still None; music_play refuses with the committed-speaker
    message and fires nothing
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_cs_"))

from proos import assist, musicstat                              # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


CAM = "media_player.office_speaker"          # the G3 camera's own speaker

# ── 1 · the verdict never elects the camera ────────────────────────────────
REC = {"name": "Office", "area_id": "office", "kind": "music",
       "committed": True, "speakers": ["media_player.sonos"],
       "audio": ["media_player.sonos"]}
SNAP = {"media_player.sonos": {"state": "idle",
                               "attributes": {"friendly_name": "Office"}},
        CAM: {"state": "playing",
              "attributes": {"friendly_name": "Office Speaker",
                             "media_title": "Chime"}}}
out = musicstat.decide_music(dict(REC), dict(SNAP)) or {}
check("the camera speaker PLAYING in the room never becomes the room's "
      "audio_entity", out.get("audio_entity"), "media_player.sonos")
check("  ...and its chime is never read as the room's music",
      not out.get("music_on"))


# ── the runner, with the camera planted in the Office ──────────────────────
class Client:
    def __init__(self):
        self.calls = []

    def area_registry(self):
        return [{"area_id": "office", "name": "Office"}]

    def entity_registry(self):
        return [{"entity_id": CAM, "device_id": "dev_cam", "area_id": None,
                 "platform": "unifiprotect", "name": None,
                 "original_name": "Speaker",
                 "disabled_by": None, "hidden_by": None},
                {"entity_id": "camera.office_high", "device_id": "dev_cam",
                 "area_id": None, "platform": "unifiprotect", "name": None,
                 "original_name": "High", "disabled_by": None,
                 "hidden_by": None}]

    def device_registry(self):
        # The camera's device pointed AT the office — the strongest plant.
        return [{"id": "dev_cam", "area_id": "office", "name": "Office",
                 "name_by_user": None}]

    def snapshot(self, ids):
        return {e: {"state": "idle", "attributes": {}} for e in ids}

    def call_service(self, *a, **k):
        self.calls.append(a)

    def _req(self, *a, **k):
        self.calls.append(a)


class Project:
    def load(self):
        # A room with NO committed volume endpoints at all.
        return {"areas": {"office": {"area_id": "office", "name": "Office",
                                     "committed": True, "speakers": [],
                                     "audio": []}}}


def runner():
    r = object.__new__(assist.ToolRunner)
    r.client = Client()
    r.project = Project()
    r.user = {"id": "h"}
    r.ma = object()
    r.actions = []
    r.trace = []
    return r


# ── 2 · the volume resolver ────────────────────────────────────────────────
r = runner()
tgts, ctx = assist._room_vol_targets(r, "office")
check("no committed endpoint -> NO targets, even with the camera in the "
      "room", (tgts, ctx), ([], None))

# ── 3 · the acts: plain message, zero service calls ────────────────────────
r = runner()
out = r.t_room_volume({"area_id": "office", "action": "up"})
check("room_volume says there's no volume control here",
      "no volume control" in (out.get("message") or ""))
check("  ...and NOT ONE service call left the building",
      r.client.calls, [])
r = runner()
out = r.t_room_media({"area_id": "office", "action": "play"})
check("room_media says there's nothing playing to control",
      "nothing playing" in (out.get("message") or ""))
check("  ...and fired nothing", r.client.calls, [])

# ── 4 · the engine's resolver and music_play ───────────────────────────────
r = runner()
check("the camera speaker — the ONLY media_player in the room — is never "
      "the room's music speaker", r._room_ma_speaker("office"), None)
out = r.t_music_play({"area_id": "office", "media_uri": "x://song"})
check("music_play refuses with the committed-speaker truth",
      "no committed music speaker" in (out.get("error") or ""))
check("  ...and fired nothing", r.client.calls, [])

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
