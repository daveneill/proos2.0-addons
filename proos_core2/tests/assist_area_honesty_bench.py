"""The register-105 fix has no back door — unknown is SAID, never skipped.
Run: python3 tests/assist_area_honesty_bench.py

STAGE 6 BUILD 4 (16 Aug 2026). Register 105 (12 Aug): HA answers 200 for
a service call matching ZERO entities, so Assist told Dave "the lights in
the office are now turned off" in a room with no lights. The fix counted
the room's devices before claiming success. THE AUDIT'S HOLE: when that
COUNT itself fails — the registry read errors, or answers None — the code
fell through to the old path and returned a plain {"ok": true}: the exact
lie the fix was built to stop, running again whenever the evidence was
missing. Silence in the reader became success in the answer.

THE RULE: the ACTION stays fail-open (a broken registry read must never
block control — the command still fires), but the ANSWER carries the
unknowing: when ProOS could not read what is in the room, the result
says UNVERIFIED and tells the model to report the command as SENT, never
as done.

DRIVEN — the real t_area_control:
 1. a proven-empty room still refuses with the true words, and the
    service never fires (register 105, regression guard)
 2. a room with devices: ok + affected count + names (unchanged)
 3. the registry read RAISES: the command still fires, and the answer
    declares unverified — sent, not done
 4. the registry answers None (unknown): same declaration
 5. a verified answer never carries the unverified mark
"""
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import assist, roomdevices                            # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Client:
    def __init__(self):
        self.fired = []

    def area_registry(self):
        return [{"area_id": "office", "name": "Office"}]

    def _req(self, method, path, data=None):
        self.fired.append(path)
        return {}


def run(avail):
    c = Client()
    r = object.__new__(assist.ToolRunner)
    r.client = c
    r.actions = []
    roomdevices.available = avail
    out = r.t_area_control({"area_id": "office", "domain": "light",
                            "action": "turn_off"})
    return out, c


# 1 · proven empty: refused, and the service never fires
out, c = run(lambda client, aid: [])
check("a proven-empty room refuses with the true words",
      out.get("ok") is False and "no light" in str(out.get("error", "")))
check("  …and the service never fires", c.fired, [])

# 2 · a room with lights: ok + count + names
out, c = run(lambda client, aid: [
    {"domain": "light", "entity_id": "light.desk", "name": "Desk"}])
check("a room with lights: ok with the count",
      out.get("ok") is True and out.get("affected") == 1)
check("  …and the names ride along", out.get("targets"), ["Desk"])
check("  …and the service fired once", len(c.fired), 1)

# 3 · the registry read RAISES: fire, but say UNVERIFIED
def _boom(client, aid):
    raise RuntimeError("registry unreadable")


out, c = run(_boom)
check("a failed read still fires the command (fail-open on ACTION)",
      len(c.fired), 1)
check("  …but the answer declares itself UNVERIFIED",
      out.get("unverified"), True)
note = str(out.get("note", "")).lower()
check("  …and tells the model: SENT, not done",
      "sent" in note and ("not" in note and "done" in note))
check("  …never a bare ok with no marker",
      out.get("ok") is True and "affected" not in out)

# 4 · the registry answers None: same declaration
out, c = run(lambda client, aid: None)
check("an unknown room list (None) is declared unverified too",
      out.get("unverified"), True)

# 5 · a verified answer never carries the mark
out, c = run(lambda client, aid: [
    {"domain": "light", "entity_id": "light.desk", "name": "Desk"}])
check("a verified answer carries no unverified mark",
      "unverified" in out, False)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
