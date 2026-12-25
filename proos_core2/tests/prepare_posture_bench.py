"""
Preparation-posture bench — run: python3 tests/prepare_posture_bench.py

MOTIVATING FAILURE (Dave, 2 Aug 2026)
-------------------------------------
"Why was this not flagged as an issue in Pro?" — the Family Room Frame's
unpaired IP control sat visible in the Prepare TAB while the Health page said
"All Systems Normal · 0 open alarms". Pull, not push. Dave learned about it
from overnight misbehaviour instead of from Pro — the exact opposite of what
sells this product: Pro relays the issue to the installer; the installer
never hunts.

RULES PINNED
------------
1. A committed room whose display FAILS a prepare check has an OPEN WARNING
   incident, one per failing check, with the check's own fix text.
2. The audit is cached (30 min): the sweep never gains a per-pass HA call,
   and the cache keeps incidents alive between refreshes.
3. Clearing is honest: when the audit passes on refresh, the incident clears
   through the normal sweep-clear path.
4. Fail-open everywhere: no prepare module / no entry fetcher / audit error
   -> last known answer or nothing, never a fault, never a crash.
"""
import os
import sys
import tempfile

os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp()
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos import healthmon                                    # noqa: E402

healthmon.STATE_PATH = os.path.join(tempfile.mkdtemp(), "health_state.json")

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(f"{name}: wanted {want!r} got {got!r}")
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


DISP = "media_player.family_room_tv"
REC = {"name": "Family Room", "area_id": "family_room", "committed": True,
       "display": DISP, "sources": [], "audio": [], "speakers": [],
       "meta": {DISP: {"integration": "samsungtv_smart",
                       "tier": "certified"}}}
SNAP = {DISP: {"state": "on", "attributes": {"source_list": ["HDMI 1", "TV"]}}}

calls = {"n": 0}


def entry_unpaired(_eid):
    calls["n"] += 1
    # a Frame with NO ip_control token and art readback left at default
    return {"data": {"is_frame_tv": True}, "options": {}}


# ── 1. the Family Room scenario: unpaired IP control FAILS the posture ─────
healthmon.prepare_entry_fn = entry_unpaired
fails = healthmon._prep_posture("family_room", REC, SNAP)
check("unpaired Frame fails preparation", len(fails) > 0, True)
check("  ip_control is among the failures",
      any(f[0] == "ip_control" for f in fails), True)
check("  each failure carries its fix text",
      all(bool(f[2]) for f in fails), True)

# ── 2. cache: the sweep never gains a per-pass HA call ─────────────────────
n0 = calls["n"]
healthmon._prep_posture("family_room", REC, SNAP)
healthmon._prep_posture("family_room", REC, SNAP)
check("cached: no refetch inside the TTL", calls["n"], n0)

# ── 3. incidents open with the check's identity and warning severity ───────
seen = set()
for fid, flabel, ffix in fails:
    cid = healthmon._iid("prepare", "family_room", fid)
    seen.add(cid)
    healthmon._ensure(cid, {"kind": "prepare", "room": "Family Room",
                            "slug": "family_room", "severity": "warning",
                            "title": "Family Room — display not fully "
                                     "prepared: %s" % flabel,
                            "cause": ffix, "subject": DISP,
                            "actions": [{"kind": "room",
                                         "room": "family_room",
                                         "label": "Open Family Room"}]},
                      quiet=True)
inc = healthmon.incidents()
check("one open incident per failing check", len(inc), len(fails))
check("  severity is warning (room works; awareness is at risk)",
      all(i["severity"] == "warning" for i in inc), True)
check("  every card links straight to its room (no chat-only dead ends)",
      all(any(a.get("kind") == "room" for a in i.get("actions") or [])
          for i in inc), True)

# ── 3a2. content refresh: open cards track the shipping build ──────────────
_rid = list(seen)[0]
healthmon._ensure(_rid, {"kind": "prepare", "title": "NEW WORDING",
                         "cause": "new cause", "severity": "warning",
                         "room": "Family Room", "slug": "family_room",
                         "subject": DISP,
                         "actions": [{"kind": "room", "room": "family_room",
                                      "label": "Open Family Room"},
                                     {"kind": "apply_settings", "room": "family_room",
                                      "label": "Apply recommended settings"}]}, quiet=True)
_ri = healthmon.get(_rid)
check("open incidents refresh wording/actions from the current build",
      _ri["title"] == "NEW WORDING"
      and any(a["kind"] == "apply_settings" for a in _ri["actions"]), True)
check("  while keeping their original open time", "since" in _ri, True)

# ── 3b. dismiss = ACKNOWLEDGED ──────────────────────────────────────────────
# RE-PINNED 17 Oct 2026, REGISTER 926 item 5. Until 1.0.976 this pinned Dave's 2 Aug "manual clear": dismiss removed the
# card and the next scan re-opened it. Read on his box 17 Oct: it came back within 35 s, so to him Dismiss "does nothing".
# His ruling: "dismiss should mean acknowledged … if nothing changes" it stays quiet. The card now STAYS (nothing is
# hidden — it is still listed and counted), marked acknowledged; the still-failing condition keeps that mark.
_did = list(seen)[0]
got = healthmon.dismiss(_did)
check("dismiss acknowledges the incident — it stays listed, marked acknowledged", got is not None
      and [i for i in healthmon.incidents() if i["id"] == _did][0].get("acknowledged") is not None, True)
check("  unknown id is a clean no-op", healthmon.dismiss("ghost"), None)
# the condition persists -> the next scan's _ensure keeps the card, still acknowledged
healthmon._ensure(_did, dict(got, id=None), quiet=True)
check("  still-failing condition keeps the card, still acknowledged",
      [i.get("acknowledged") is not None for i in healthmon.incidents() if i["id"] == _did], [True])

# ── 4. honest clearing when the audit passes ───────────────────────────────
healthmon._sweep_clears(seen)                     # all still seen -> all stay
check("incidents survive while still failing", len(healthmon.incidents()),
      len(fails))
healthmon._sweep_clears(set())                    # audit passed -> none seen
check("incidents clear when the audit passes", healthmon.incidents(), [])

# ── 5. fail-open layers ────────────────────────────────────────────────────
healthmon._prep_cache.clear()
healthmon.prepare_entry_fn = None
fails_noentry = healthmon._prep_posture("family_room", REC, SNAP)
check("no entry fetcher: option checks are UNKNOWN, not failures",
      any(f[0] == "ip_control" for f in fails_noentry), False)

healthmon._prep_cache.clear()


def entry_boom(_eid):
    raise RuntimeError("diagnostics down")


healthmon.prepare_entry_fn = entry_boom
check("audit error: empty (or last known), never a crash",
      healthmon._prep_posture("family_room", REC, SNAP), [])

check("uncommitted room audits nothing",
      healthmon._prep_posture("x", dict(REC, committed=False), SNAP), [])

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
