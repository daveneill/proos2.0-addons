"""A health claim never outlives its evidence — the stale relay closes.
Run: python3 tests/prep_evidence_lifetime_bench.py

STAGE 6 BUILD 2 (16 Aug 2026). The audit: "Assist can relay a health
card up to 30 minutes stale (a fail-open cache) while its own doctrine
orders it to relay plainly instead of re-diagnosing." Assist relays the
Health set verbatim — which is correct — so the staleness had to die at
the SOURCE. Measured, the prepare cache made claims outlive their
evidence two ways:

 1. THE UNBOUNDED FAIL-OPEN: when the audit errored, the last-known
    fails were served — and RE-STAMPED as fresh (`ts: now`), so a
    permanently-broken audit asserted its last answer forever. A card
    Assist would relay as NOW could rest on evidence hours dead.
 2. THE BOUNCE-BACK: the one-tap "Apply recommended settings" cleared
    the card and fixed the box — but never invalidated the cache, so the
    next sweep could RE-RAISE the card from the stale audit for up to 30
    minutes. You fix it; ProOS re-accuses; Assist relays the accusation.

THE RULE: evidence has a lifetime. An audit that cannot run keeps its
OLD stamp and rides at most _PREP_STALE_MAX; past that the claim is
withdrawn (no reading, no claim — a stale assertion is not fail-open,
it is a guess). And a successful apply drops the room's cache, so the
next sweep re-reads the truth it just changed.

DRIVEN — the real _prep_posture and the real resolve_action:
 1. a healthy audit refreshes and serves normally (unchanged)
 2. the audit breaks: last-known serves inside the stale bound, with its
    ORIGINAL stamp — never re-stamped fresh
 3. past _PREP_STALE_MAX the claim is WITHDRAWN, and the cache dropped
 4. the audit recovering starts a fresh answer (unchanged)
 5. a successful one-tap apply INVALIDATES the room's prepare cache —
    the card cannot bounce back from evidence the tap just changed
"""
import os
import sys
import tempfile

os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_pe_")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos import healthmon as hm                                # noqa: E402
from proos import prepare as _prepmod                            # noqa: E402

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
    now = 7_000_000.0

    @staticmethod
    def time():
        return _T.now


hm.time = _T
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_pe2_"), "st.json")

DISP = "media_player.bedroom_tv"
REC = {"committed": True, "name": "Bedroom", "area_id": "bedroom",
       "display": DISP, "meta": {DISP: {"integration": "samsungtv_smart"}}}
SNAP = {DISP: {"state": "on", "attributes": {}}}

MODE = {"fails": ["art_readback"], "boom": False}


class FakePrepare:
    @staticmethod
    def audit_room(rec, snap, entry):
        if MODE["boom"]:
            raise RuntimeError("diagnostics unreadable")
        return {"checks": [{"id": f, "label": f, "ok": False, "fix": "fix"}
                           for f in MODE["fails"]]}


hm._prepare = FakePrepare
hm.prepare_entry_fn = lambda d: {"data": {"is_frame_tv": True}, "options": {}}
STALE_MAX = getattr(hm, "_PREP_STALE_MAX", 2 * hm._PREP_TTL)


def posture():
    return hm._prep_posture("bedroom", REC, SNAP)


# 1 · a healthy audit serves normally
check("a healthy audit serves its answer", [f[0] for f in posture()],
      ["art_readback"])

# 2 · the audit breaks: last-known inside the bound, ORIGINAL stamp kept
t0 = _T.now
MODE["boom"] = True
_T.now = t0 + hm._PREP_TTL + 60          # cache expired; refresh fails
check("audit broken: last-known still serves inside the stale bound",
      [f[0] for f in posture()], ["art_readback"])
check("  …with its ORIGINAL stamp — a failed refresh never re-stamps "
      "stale evidence as fresh",
      hm._prep_cache.get("bedroom", {}).get("ts"), t0)

# 3 · past the stale bound the claim is withdrawn
_T.now = t0 + STALE_MAX + 60
check("past the stale bound the claim is WITHDRAWN — a stale assertion "
      "is a guess, not fail-open", posture(), [])
check("  …and the dead evidence is dropped",
      "bedroom" in hm._prep_cache, False)

# 4 · the audit recovering starts a fresh answer
MODE["boom"] = False
MODE["fails"] = []
check("the audit recovering serves a fresh, clean answer", posture(), [])

# 5 · a successful apply invalidates the cache — no bounce-back
MODE["fails"] = ["art_readback"]
_T.now += 10
posture()                                # cache now holds the failing answer
iid = hm._iid("prepare", "bedroom", "art_readback")
hm._open[iid] = {"id": iid, "kind": "prepare", "room": "Bedroom",
                 "slug": "bedroom", "subject": DISP, "severity": "warning",
                 "title": "t", "cause": "c",
                 "actions": [{"kind": "apply_settings", "room": "bedroom",
                              "label": "Apply recommended settings"}]}


class FakeClient:
    def resolve_config_entry(self, eid):
        return "entry1"

    def _req(self, *a, **k):
        return {}


_prepmod.apply_recommended = lambda client, entry_id, want: dict(want)
MODE["fails"] = []                        # the tap really fixed the box
out = hm.resolve_action(FakeClient(), iid, "apply_settings")
check("the one-tap apply reports the fix", bool(out.get("ok")))
check("  …and INVALIDATES the room's prepare cache — the card cannot "
      "bounce back from evidence the tap just changed",
      "bedroom" in hm._prep_cache, False)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
