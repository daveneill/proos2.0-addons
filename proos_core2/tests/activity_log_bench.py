"""The Master Log carries the house's own transitions — scoped, named, honest.
Run: python3 tests/activity_log_bench.py

STAGE 7 BUILD 2 (16 Aug 2026). Dave: "shouldn't the Master Log be the
same as native activity?" His ruling: tech and installer see the
transitions of everything ProOS is responsible for — the WATCHED devices
and the COMMITTED rooms' AV — and the platform is never named at those
tiers. The stream already hears every transition (Stage 1); the activity
recorder now writes the in-scope ones into the journal as `activity`
rows, which the Master Log and room pages already carry live over the
bus. (The Developer everything-view reads the platform's own logbook —
a separate build.)

DRIVEN — the real _activity_record with a fake stream and journal:
 1. a watched device's transition lands as ONE activity row — named with
    the committed name, in its room, from → to
 2. first sight seeds silently (a boot snapshot is not news)
 3. a repeat of the same state writes nothing
 4. an OUT-OF-SCOPE entity writes nothing — the tech/installer scope is
    enforced by construction
 5. a committed room's AV member is in scope too
 6. WHITE-LABEL PIN: no row ever says 'Home Assistant' or 'HA' — the
    platform is not referenced at tech/installer tier (Dave's ruling)
 7. no stream -> the recorder is silent (consciously uncovered: REST
    mode has no per-transition events)
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_al_"))

import server as srv                                             # noqa: E402
from proos import project as _project                            # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


EMITTED = []


class FakeJournal:
    @staticmethod
    def emit(room, etype, data=None):
        EMITTED.append({"room": room, "type": etype, "data": dict(data or {})})


class FakeStream:
    def __init__(self):
        self.states = {}

    def snapshot(self, eids):
        return {e: {"state": self.states.get(e)} for e in eids}


class FakeWatcher:
    watches = [{"entity": "media_player.bedroom_shield",
                "name": "Bedroom Shield", "area": "Bedroom",
                # RE-PINNED 13 Sep 2026 (register 440): a watch carries the
                # platform's area ID; the scope keys the row by it, never by
                # a slug of the name
                "area_id": "bedroom"}]


_real_load = _project.load
stream = FakeStream()
srv._journal_mod = FakeJournal
srv._ha_stream = stream
srv._watcher = FakeWatcher()
_project.load = lambda: {"areas": {"office": {
    "committed": True, "name": "Office", "area_id": "office",
    "display": "media_player.office_tv", "sources": [], "audio": [],
    "meta": {"media_player.office_tv": {"name": "Office TV"}}}}}


def reset():
    EMITTED.clear()
    srv._act_last.clear()
    srv._act_scope.update({"ts": 0.0, "map": {}})


# 1-3 · watched device: seed silent, transition rows, repeats silent
reset()
stream.states["media_player.bedroom_shield"] = "playing"
srv._activity_record("media_player.bedroom_shield")
check("first sight seeds silently — a boot snapshot is not news",
      EMITTED, [])
stream.states["media_player.bedroom_shield"] = "unavailable"
srv._activity_record("media_player.bedroom_shield")
check("a real transition lands as ONE activity row", len(EMITTED), 1)
row = EMITTED[0] if EMITTED else {}
check("  …named with the committed name, in its room, from → to",
      (row.get("room"), row.get("type"),
       (row.get("data") or {}).get("name"),
       (row.get("data") or {}).get("from"),
       (row.get("data") or {}).get("to")),
      ("bedroom", "activity", "Bedroom Shield", "playing", "unavailable"))
srv._activity_record("media_player.bedroom_shield")
check("a repeat of the same state writes nothing", len(EMITTED), 1)

# 4 · out of scope: nothing — the tier scope is enforced by construction
stream.states["sensor.random_temperature"] = "21.5"
srv._activity_record("sensor.random_temperature")
stream.states["sensor.random_temperature"] = "21.6"
srv._activity_record("sensor.random_temperature")
check("an out-of-scope entity writes nothing", len(EMITTED), 1)

# 5 · a committed room's AV member is in scope
stream.states["media_player.office_tv"] = "off"
srv._activity_record("media_player.office_tv")
stream.states["media_player.office_tv"] = "on"
srv._activity_record("media_player.office_tv")
check("a committed AV member is in scope, named from the record",
      len(EMITTED) == 2
      and (EMITTED[1]["data"].get("name"), EMITTED[1]["room"])
      == ("Office TV", "office"))

# 6 · white-label: the platform is never named in these rows
import json as _json                                             # noqa: E402
blob = _json.dumps(EMITTED)
check("WHITE-LABEL: no row says 'Home Assistant'",
      "Home Assistant" in blob, False)
check("  …nor bare 'HA'",
      any(t == "HA" for t in blob.replace('"', ' ').split()), False)

# 7 · no stream: silent
# MUTATION NOTE (16 Aug 2026): dropping the explicit `s is None` guard is an
# EQUIVALENT mutant — the snapshot call then raises and the except returns
# silently, so behaviour is identical. The guard is kept as the clearer
# spelling of "REST mode has no per-transition events", not as extra safety.
reset()
srv._ha_stream = None
srv._activity_record("media_player.bedroom_shield")
check("no stream: the recorder is silent (consciously uncovered)",
      EMITTED, [])
srv._ha_stream = stream
_project.load = _real_load

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
