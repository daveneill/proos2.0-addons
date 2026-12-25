"""Every room name Core SERVES is the home's live name — the record's
stored copy is only the fallback when the registry cannot be read.
Run: python3 tests/room_name_live_bench.py

STAGE 2a of "commit keeps only what HA can't know" (23 Aug 2026, register
256; Dave's go on the sliced proposal). The record carries a copy of each
room's name, and served words read the copy — so renaming a room in HA
left ProOS speaking the old name until someone re-committed. Assist's own
room resolver already reads the live registry; this finishes the job for
the rest of Core's served words. Dave's acceptance: rename a room in HA
and every ProOS surface says the new name within a sweep, no re-commit.

DRIVEN — the real functions, with a stale stored name and a fresh live one:
 1. musicstat.decide_music serves the LIVE room name (area_names passed)
 2. ...and still serves the stored name when the registry is unreadable
    (blind is not broken — not knowing is never invented)
 3. roomart.pictures_needed matches the curated picture on the LIVE name —
    a room renamed Office -> Bedroom gets a bedroom, not a desk
 4. netevidence's committed-sources rows carry the LIVE room name
 5. healthmon's drift card speaks the LIVE name (driven in
    membership_drift_bench case 4e, alongside its siblings)
SOURCE PINS (live-first expressions in CODE, comments stripped):
 6. assist rooms_overview: live name first
 7. ctlbridge: the verdict engine's area index and publish loop read a
    live name map fetched from the client each pass
 8. server.py tts speak: the room named in the reply is live-first
"""
import os
import re
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_rn_"))

from proos import musicstat, roomart, netevidence                # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# ── 1-2 · musicstat serves the live name ────────────────────────────────────
SPK = "media_player.spk"
REC = {"name": "Old Name", "area_id": "room_x", "kind": "music",
       "committed": True, "speakers": [SPK], "audio": [SPK]}
SNAP = {SPK: {"state": "playing",
              "attributes": {"friendly_name": "Speaker",
                             "media_title": "Song"}}}
out = musicstat.decide_music(dict(REC), dict(SNAP),
                             area_names={"room_x": "New Name"})
check("decide_music speaks the LIVE room name",
      (out or {}).get("area"), "New Name")
out = musicstat.decide_music(dict(REC), dict(SNAP))
check("registry unreadable -> the stored name still speaks (blind is "
      "not broken)", (out or {}).get("area"), "Old Name")

# ── 3 · pictures match the LIVE name ────────────────────────────────────────
AREAS = [{"area_id": "room_x", "name": "Bedroom", "picture": None}]
PROJ = {"areas": {"room_x": {"committed": True, "name": "Office",
                             "area_id": "room_x"}}}
need = roomart.pictures_needed(AREAS, PROJ)
check("a room renamed in HA gets the LIVE kind's picture at commit",
      need.get("room_x"), roomart.photo_for("Bedroom"))
check("  ...which differs from the stored name's kind (the test can fail)",
      roomart.photo_for("Bedroom") != roomart.photo_for("Office"))

# ── 4 · witness rows carry the LIVE name ────────────────────────────────────
class _Proj:
    @staticmethod
    def load():
        return {"areas": {"room_x": {"committed": True, "name": "Old Name",
                                     "area_id": "room_x",
                                     "sources": ["media_player.atv"]}}}


rows = netevidence._committed_sources(_Proj, area_names={"room_x": "New Name"})
check("witness coverage rows carry the LIVE room name",
      rows, [{"area": "New Name", "entity": "media_player.atv"}])
rows = netevidence._committed_sources(_Proj)
check("  ...and the stored name when no live reading is in hand",
      rows, [{"area": "Old Name", "entity": "media_player.atv"}])

# ── 5b · THE FROZEN ROOM (Dave's rename test, 23 Aug — it FAILED on his
# glass and this is the repair). A deferred room never republishes — "the
# room's status freezes at whatever it last said" — and its NAME froze
# with it: Health read "Bedroom" while the home said "Bedroom 1". The
# name is DISPLAY, not a verdict: the sweep now refreshes the display
# attributes of any published room sensor whose name no longer matches
# the home — state and every other attribute VERBATIM, deferred rooms
# included, and an empty name map refreshes nothing.
from proos import ctlbridge as _cb

class _Cap:
    def __init__(self):
        self.calls = []

    def _publish(self, eid, state, attrs):
        self.calls.append((eid, state, attrs))


SNAP_FROZEN = {"sensor.proos_activity_bedroom": {
    "state": "off",
    "attributes": {"friendly_name": "ProOS Activity — Bedroom",
                   "area": "Bedroom", "label": "Off", "verified": True}},
    "sensor.proos_activity_study": {
        "state": "off", "attributes": {"area": "Study"}},
    "light.other": {"state": "on", "attributes": {}}}

cap = _Cap()
_cb.ActivityPublisher._refresh_display_names(
    cap, SNAP_FROZEN, {"bedroom": "Bedroom 1", "study": "Study"})
check("a frozen room's sensor is republished with the LIVE name",
      [(e, st, a.get("area"), a.get("friendly_name")) for e, st, a in cap.calls],
      [("sensor.proos_activity_bedroom", "off", "Bedroom 1",
        "ProOS Activity — Bedroom 1")])
check("  ...state and the other attributes ride VERBATIM",
      cap.calls and cap.calls[0][2].get("label") == "Off"
      and cap.calls[0][2].get("verified") is True)

cap = _Cap()
_cb.ActivityPublisher._refresh_display_names(cap, SNAP_FROZEN, {})
check("an empty name map refreshes nothing (blind is not broken)",
      cap.calls, [])

cap = _Cap()
_cb.ActivityPublisher._refresh_display_names(
    cap, {"sensor.proos_activity_ghost": {"state": "off",
                                          "attributes": {"area": "Old"}}},
    {"bedroom": "Bedroom 1"})
check("a sensor for a room the home no longer has is left alone (the "
      "ghost sweep's case, not a rename)", cap.calls, [])

# ── 6-8 · source pins, comments stripped ────────────────────────────────────
def code(path):
    src = open(os.path.join(HERE, "..", path), encoding="utf-8").read()
    return re.sub(r"^\s*#.*$", "", src, flags=re.M)


a = code("proos/assist.py")
check("assist rooms_overview: LIVE name first, stored second",
      '"name": areas.get(aid) or rec.get("name") or key' in a)
c = code("proos/ctlbridge.py")
check("ctlbridge publish loop reads a live name map each pass",
      "_anames" in c and "self.client.area_registry()" in c
      and re.search(r"_anames\.get\([^)]*\)\s*or\s*rec\.get\(\"name\"\)", c)
      is not None)
check("ctlbridge area index is live-first too",
      re.search(r"\(area_names or \{\}\)\.get\(.{0,80}?or\s*"
                r"r\.get\(\"name\"\)", c, re.S) is not None)
check("Pro's Health rows label from the LIVE area list first (declared "
      "SOURCE PIN on deploy/pro.html)",
      "_lan[aid]||a.area||aid" in open(
          os.path.join(HERE, "..", "..", "deploy", "pro.html"),
          encoding="utf-8").read())
s = code("server.py")
check("tts speak names the room live-first",
      re.search(r"_an\.get\(aid\)\s*or\s*rec\.get\(\"name\"\)\s*or\s*aid", s)
      is not None)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
