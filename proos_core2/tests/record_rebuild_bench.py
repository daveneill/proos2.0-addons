"""Self-heal: rebuild a lost record from the HA labels. Run:
python3 tests/record_rebuild_bench.py

THE LABELS ARE THE COMMISSION (4 Aug 2026). mirror() writes the
installer's decisions onto the entities at commit; when the record is
lost or unreadable those facts are still on the box, so the room heals
itself instead of demanding a manual recommit that (as Family Room
proved) could not fix it anyway.

RULES PINNED
------------
* only proos_av members are read — an unlabelled device in the same HA
  area (the Google Cast twin of a Shield) is NEVER rebuilt into the room
* an input's EXACT spelling is recovered from the display's own
  source_list; the label is only a slug and select_source needs the
  display's wording
* no display in the labels -> None (nothing to build; never invent)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos.project import record_from_labels                 # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


TV = "media_player.family_room_tv"
ATV = "media_player.family_room_family_room_apple_tv"
SHD = "media_player.family_room_shield_2"
SONOS = "media_player.family_room_family_room"
CAST = "media_player.family_room_shield"          # the twin, no ProOS labels

# The live Family Room, exactly as read off the box on 4 Aug
ENTS = [
    {"entity_id": TV, "labels": ["proos_av", "proos_display", "proos_source",
                                 "proos_input_tv"]},
    {"entity_id": ATV, "labels": ["proos_av", "proos_source",
                                  "proos_input_hdmi_2"]},
    {"entity_id": SHD, "labels": ["proos_av", "proos_source",
                                  "proos_input_hdmi_4"]},
    {"entity_id": SONOS, "labels": ["proos_av", "proos_speaker",
                                    "proos_tvaudio"]},
    {"entity_id": CAST, "labels": []},
]
SRCLIST = {TV: ["TV", "HDMI 1", "HDMI 2", "HDMI 3", "HDMI 4"]}

rec = record_from_labels(ENTS, "family_room", "Family Room", SRCLIST)

check("the display is recovered", rec.get("display"), TV)
check("every labelled source is recovered",
      sorted(rec.get("sources") or []), sorted([TV, ATV, SHD]))
check("the TV-audio device is recovered", rec.get("tvaudio"), SONOS)
check("speakers are recovered", rec.get("speakers"), [SONOS])
check("audio mirrors speakers (legacy consumers)", rec.get("audio"), [SONOS])
check("the room is committed", rec.get("committed"), True)
check("kind is tv (it has a display)", rec.get("kind"), "tv")
check("the heal is declared, never silent", rec.get("healed"), True)
check("area_id and name are both carried",
      (rec.get("area_id"), rec.get("name")), ("family_room", "Family Room"))

# ── THE TWIN: this is the whole point ──────────────────────────────────────
check("the UNLABELLED twin is never rebuilt into the room",
      CAST in (rec.get("sources") or []), False)
check("…nor as a speaker", CAST in (rec.get("speakers") or []), False)

# ── inputs: exact spelling from the display's own source_list ──────────────
check("input slug resolves to the display's exact wording",
      (rec.get("inputs") or {}).get(ATV), "HDMI 2")
check("the display's own tuner input too",
      (rec.get("inputs") or {}).get(TV), "TV")
check("a source with no input label gets none",
      SONOS in (rec.get("inputs") or {}), False)

# no source_list (display offline at heal time) -> best-effort, still recorded
rec2 = record_from_labels(ENTS, "family_room", "Family Room", None)
check("no source_list -> the slug is de-slugified, never dropped",
      (rec2.get("inputs") or {}).get(ATV), "HDMI 2")

# a source_list that doesn't contain the input -> keep the slug's meaning
rec3 = record_from_labels(ENTS, "family_room", "Family Room",
                          {TV: ["TV", "HDMI 1"]})
check("input missing from source_list -> best effort, still recorded",
      (rec3.get("inputs") or {}).get(ATV), "HDMI 2")

# ── nothing to build ───────────────────────────────────────────────────────
check("no display in the labels -> None",
      record_from_labels([{"entity_id": SONOS,
                           "labels": ["proos_av", "proos_speaker"]}],
                         "study", "Study"), None)
check("no labelled members at all -> None",
      record_from_labels([{"entity_id": CAST, "labels": []}],
                         "study", "Study"), None)
check("empty input -> None", record_from_labels([], "study", "Study"), None)
check("junk input -> None, never raises",
      record_from_labels(None, "study", "Study"), None)
check("a member without proos_av is ignored even if role-labelled",
      record_from_labels([{"entity_id": TV, "labels": ["proos_display"]}],
                         "x", "X"), None)

# ── the REPAIR PATH must exist and be reachable (4 Aug) ────────────────────
# The incident told the installer "ProOS can rebuild the record from them"
# while the only thing that ran the heal was the legacy AV-Setup Re-scan.
# A promise with no button is a diagnosis withheld.
import os as _os                                              # noqa: E402
_SRV = open(_os.path.join(_os.path.dirname(__file__), "..", "server.py"),
            encoding="utf-8").read()
_HM = open(_os.path.join(_os.path.dirname(__file__), "..", "proos",
                         "healthmon.py"), encoding="utf-8").read()
from proos import project as _prj                             # noqa: E402
check("heal_records() is the one shared repair",
      hasattr(_prj, "heal_records"), True)
check("POST /project/heal exposes it",
      'parts == ["project", "heal"]' in _SRV, True)
check("…and it is gated as commissioning work",
      '"project/heal",' in _SRV, True)
check("the explicit scan still heals too",
      "project.heal_records(_client)" in _SRV, True)
check("the record_fault incident offers Rebuild record",
      '"kind": "heal_record"' in _HM and '"label": "Rebuild record"' in _HM,
      True)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
