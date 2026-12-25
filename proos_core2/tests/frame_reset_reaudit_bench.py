"""A reset is re-audited on the next sweep — not up to 30 minutes later.
Run: python3 tests/frame_reset_reaudit_bench.py

STAGE 5 BUILD 5 (16 Aug 2026). The Frame reset gap, measured to what was
actually left of it: the push machinery EXISTS (a failing prepare check
is an open warning card — prepare_posture_bench), but the audit rides a
30-minute cache (_PREP_TTL, the no-extra-traffic contract). A factory
reset that wipes the panel's prepared settings could therefore sit
INVISIBLE for up to 30 minutes — against Dave's ruling today: report
within minutes.

THE FIX IS A READING, not a timer: a display coming back from
unavailable is exactly what a reset/reboot looks like from the outside.
On that comeback — and only then — the room's prepare cache is dropped,
so the next sweep re-audits immediately and a wiped setting cards within
~one scan instead of half an hour. A display that never blinks keeps the
30-minute cache untouched (no extra HA traffic), and the outage itself
does not re-audit (an off panel reads unknowns — the COMEBACK is the
moment the truth is readable again).

DRIVEN — the real _prep_posture with a fake audit and the clock in hand:
 1. steady display: the audit runs once and the cache holds inside TTL
    (the no-extra-traffic contract, unchanged)
 2. the display drops to unavailable: NO re-audit mid-outage
 3. the display COMES BACK: the cache is dropped and the next sweep
    re-audits at once — a setting wiped by the reset cards immediately
 4. a comeback with settings intact simply refreshes to a clean answer
 5. first sight of a room never counts as a comeback
"""
import os
import sys
import tempfile

os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_fr_")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos import healthmon as hm                                # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class _T:
    now = 5_000_000.0

    @staticmethod
    def time():
        return _T.now


hm.time = _T
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_fr2_"), "st.json")

DISP = "media_player.bedroom_tv"
REC = {"committed": True, "name": "Bedroom", "area_id": "bedroom",
       "display": DISP, "meta": {DISP: {"integration": "samsungtv_smart"}}}

CALLS = {"n": 0}
FAILS = {"list": []}


class FakePrepare:
    @staticmethod
    def audit_room(rec, snap, entry):
        return {"checks": [{"id": f, "label": f, "ok": False, "fix": "fix it"}
                           for f in FAILS["list"]]}


hm._prepare = FakePrepare
hm.prepare_entry_fn = lambda disp: (CALLS.__setitem__("n", CALLS["n"] + 1)
                                    or {"data": {}, "options": {}})


def posture(state):
    snap = {DISP: {"state": state, "attributes": {}}}
    return hm._prep_posture("bedroom", REC, snap)


# 1 · steady display: one audit, then the cache holds
FAILS["list"] = []
posture("on")
check("first sight audits once", CALLS["n"], 1)
_T.now += 60
posture("on")
check("  …and the cache holds inside the TTL — no extra HA traffic",
      CALLS["n"], 1)

# 2 · the display drops: NO re-audit mid-outage
_T.now += 60
posture("unavailable")
check("mid-outage: no re-audit (an off panel reads unknowns)", CALLS["n"], 1)

# 3 · the COMEBACK re-audits at once, and a wiped setting cards immediately
FAILS["list"] = ["art_readback"]         # the reset wiped it
_T.now += 60
fails = posture("on")
check("the comeback re-audits IMMEDIATELY — cache dropped", CALLS["n"], 2)
check("  …and the wiped setting is reported on that very sweep",
      [f[0] for f in fails], ["art_readback"])

# 4 · a comeback with settings intact refreshes to a clean answer
FAILS["list"] = []
_T.now += 60
posture("unavailable")
_T.now += 60
fails = posture("on")
check("a clean comeback refreshes to a clean answer",
      (CALLS["n"], fails), (3, []))

# 5 · first sight never counts as a comeback
hm._prep_cache.clear()
hm._prep_avail.clear() if hasattr(hm, "_prep_avail") else None
CALLS["n"] = 0
posture("on")
_T.now += 60
posture("on")
check("first sight is one audit, not an audit plus a phantom comeback",
      CALLS["n"], 1)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
