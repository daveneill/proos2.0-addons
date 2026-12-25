"""A camera's OWN speaker is served as the camera's — never left looking
like a music speaker.
Run: python3 tests/media_kind_bench.py

C2 SLICE 1 (23 Aug 2026, register 261; Dave's ruling and his go on the
written proposal). His box holds `media_player.office_speaker` ("Office
Speaker") — the Ubiquiti G3 Instant camera's own speaker, unifiprotect, in
NO room. It is a media_player like the Sonos, it is found by NAME, and
nothing in any served answer said what it was FOR — so "what speakers are
in the office" could list it as one. The wrong fix (rename) was refused by
Dave: "it should be able to TELL it's not a music speaker."

Two facts settle it and both already exist; this slice puts them in the
same answer. HA's device registry knows the speaker's DEVICE carries a
camera (physical read, MCP-first, nothing stored). The commission knows
the room's real music speakers (roles — the only thing commit keeps, B4).
rooms_overview now serves both: committed members may carry device_kind;
each room lists its OTHER media players (in the room by membership,
outside the committed roles); and the home-level media_in_no_room names
the players that sit in NO room at all — the Office Speaker's actual case.

Register 246's law, applied again: the reading is HANDED OVER, never
withheld — and never composed. No rename, no hiding, no doctrine words.

DRIVEN — the real t_rooms_overview with registries shaped like his box:
 1. the camera's own speaker, in NO room, is served home-level with
    kind "camera" and its device named
 2. a media player with no camera sibling gets NO kind — nothing invented
 3. the engine's twin players are not listed (the engine is a lane of a
    real speaker, not a device in the home)
 4. a media player in the ROOM but outside the committed roles is served
    on that room as other_media — with its kind when it has one
 5. committed members are untouched: no false kind on the Sonos
 6. registry unreadable -> no lists, no kinds, members unchanged (blind
    is not broken — not knowing is never invented)
 7. a disabled or hidden entity is not resurrected into the answer
"""
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import assist                                        # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


OFFICE = {"area_id": "office", "name": "Office", "kind": "music",
          "committed": True, "display": None, "sources": [], "tvaudio": None,
          "audio": ["media_player.office_office"],
          "speakers": ["media_player.office_office"], "meta": {}}
PROJECT = {"areas": {"office": OFFICE}}


class Project:
    def load(self):
        return PROJECT


# His box, in miniature: the committed Sonos in the Office; the G3 Instant
# camera whose device carries camera channels AND a speaker, in no room;
# a Shield duplicate in no room (no camera sibling); an engine twin; a
# disabled leftover; and an uncommitted HomePod area-assigned to the room.
ENTS = [
    {"entity_id": "media_player.office_office", "device_id": "dev_sonos",
     "area_id": "office", "platform": "sonos",
     "name": None, "original_name": "Office",
     "disabled_by": None, "hidden_by": None},
    {"entity_id": "media_player.office_pod", "device_id": "dev_pod",
     "area_id": "office", "platform": "apple_tv",
     "name": None, "original_name": "HomePod",
     "disabled_by": None, "hidden_by": None},
    {"entity_id": "media_player.office_speaker", "device_id": "dev_cam",
     "area_id": None, "platform": "unifiprotect",
     "name": None, "original_name": "Speaker",
     "disabled_by": None, "hidden_by": None},
    {"entity_id": "camera.office_high", "device_id": "dev_cam",
     "area_id": None, "platform": "unifiprotect",
     "name": None, "original_name": "High resolution channel",
     "disabled_by": None, "hidden_by": None},
    {"entity_id": "media_player.shield", "device_id": "dev_shield",
     "area_id": None, "platform": "androidtv",
     "name": "Family Room Shield", "original_name": None,
     "disabled_by": None, "hidden_by": None},
    {"entity_id": "media_player.office_office_2", "device_id": None,
     "area_id": None, "platform": "music_assistant",
     "name": None, "original_name": "Office",
     "disabled_by": None, "hidden_by": None},
    {"entity_id": "media_player.dead_one", "device_id": None,
     "area_id": None, "platform": "cast",
     "name": None, "original_name": "Dead",
     "disabled_by": "user", "hidden_by": None},
    # The name-trap pair: a camera-device speaker named NOTHING like one,
    # and a plain player named EXACTLY like one. The kind must come from
    # the device's own camera, never from the words (register 246's law).
    {"entity_id": "media_player.talkback", "device_id": "dev_cam2",
     "area_id": None, "platform": "unifiprotect",
     "name": None, "original_name": "Talkback",
     "disabled_by": None, "hidden_by": None},
    {"entity_id": "camera.gate", "device_id": "dev_cam2",
     "area_id": None, "platform": "unifiprotect",
     "name": None, "original_name": "Gate",
     "disabled_by": None, "hidden_by": None},
    {"entity_id": "media_player.fake", "device_id": "dev_plain",
     "area_id": None, "platform": "cast",
     "name": "Camera Speaker", "original_name": None,
     "disabled_by": None, "hidden_by": None},
    # HA's convention: an entity with no assignment of its own sits in
    # its DEVICE's room. This one is in the Office only through its
    # device — it must still land on the room.
    {"entity_id": "media_player.deck", "device_id": "dev_deck",
     "area_id": None, "platform": "cast",
     "name": None, "original_name": "Deck",
     "disabled_by": None, "hidden_by": None},
]
DEVS = [
    {"id": "dev_sonos", "area_id": "office", "name": "Office",
     "name_by_user": None},
    {"id": "dev_pod", "area_id": None, "name": "HomePod",
     "name_by_user": None},
    {"id": "dev_cam", "area_id": None, "name": "Office",
     "name_by_user": None},
    {"id": "dev_shield", "area_id": None, "name": "SHIELD",
     "name_by_user": None},
    {"id": "dev_cam2", "area_id": None, "name": "Gate",
     "name_by_user": None},
    {"id": "dev_plain", "area_id": None, "name": "Plain",
     "name_by_user": None},
    {"id": "dev_deck", "area_id": "office", "name": "Deck",
     "name_by_user": None},
]


class Client:
    def area_registry(self):
        return [{"area_id": "office", "name": "Office"}]

    def entity_registry(self):
        return list(ENTS)

    def device_registry(self):
        return list(DEVS)

    def snapshot(self, ids):
        return {e: {"attributes": {"friendly_name": "X"}} for e in ids}


class Blind(Client):
    def entity_registry(self):
        raise RuntimeError("registry down")


def runner(client):
    r = object.__new__(assist.ToolRunner)
    r.client = client
    r.project = Project()
    r.user = {"id": "h"}
    r.ma = None
    return r


out = runner(Client()).t_rooms_overview({})
office = next(r for r in out["rooms"] if r["area_id"] == "office")

# ── 1 · the camera's own speaker, in no room, served with its kind ─────────
nowhere = {m["entity_id"]: m for m in out.get("media_in_no_room") or []}
cam = nowhere.get("media_player.office_speaker") or {}
check("the camera's own speaker is served home-level, in NO room",
      "media_player.office_speaker" in nowhere)
check("  ...carrying kind 'camera' — read from its device's own camera, "
      "never from its name", cam.get("kind"), "camera")
check("  ...and naming the device it belongs to", cam.get("device"), "Office")

# ── 2 · no camera sibling -> no kind. Nothing is invented ──────────────────
shield = nowhere.get("media_player.shield") or {}
check("a no-room player with no camera sibling claims NO kind",
      "media_player.shield" in nowhere and "kind" not in shield)
# The name trap, both directions: the words never decide the kind.
check("a camera-device speaker named NOTHING like one is still the "
      "camera's", (nowhere.get("media_player.talkback") or {}).get("kind"),
      "camera")
check("a plain player NAMED 'Camera Speaker' claims nothing",
      "kind" not in (nowhere.get("media_player.fake") or {}))

# ── 3 · the engine's twin is not a device in the home ──────────────────────
check("the engine's twin player is not listed anywhere",
      "media_player.office_office_2" not in nowhere
      and all(m.get("entity_id") != "media_player.office_office_2"
              for m in office.get("other_media") or []))

# ── 4 · in the room by membership, outside the committed roles ─────────────
other = {m["entity_id"]: m for m in office.get("other_media") or []}
check("a room player OUTSIDE the committed roles is served as other_media",
      "media_player.office_pod" in other)
check("  ...and the committed member is NOT doubled into it",
      "media_player.office_office" not in other)
check("a player in the room only through its DEVICE still lands on the "
      "room", "media_player.deck" in other)

# ── 5 · committed members untouched ────────────────────────────────────────
member = {m["entity_id"]: m for m in office["members"]}
check("no false kind lands on the committed Sonos",
      "device_kind" not in member["media_player.office_office"])

# ── 6 · blind is not broken ────────────────────────────────────────────────
bout = runner(Blind()).t_rooms_overview({})
boffice = next(r for r in bout["rooms"] if r["area_id"] == "office")
check("registry unreadable -> no lists appear and nothing is claimed",
      "media_in_no_room" not in bout and "other_media" not in boffice)
check("  ...and the committed members still answer",
      [m["entity_id"] for m in boffice["members"]],
      ["media_player.office_office"])

# ── 7 · the disabled entity stays gone ──────────────────────────────────────
check("a disabled entity is not resurrected into the answer",
      "media_player.dead_one" not in nowhere)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
