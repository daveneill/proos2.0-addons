"""device_recover — the ONLY tool that power-cycles hardware — is benched.
Run: python3 tests/assist_device_recover_bench.py

STAGE 6 BUILD 5 (16 Aug 2026). The audit: "10 tools still have no bench —
including device_recover (the only one that power-cycles hardware)…
~10 of the 13 doctrine clauses ride on the prompt alone." A tool that
cuts power to real equipment on a homeowner's word must have its rails
in CODE, proven, not in a prompt someone can rephrase.

RAILS DRIVEN — the real t_device_recover:
 1. a HOMEOWNER without explicit consent is REFUSED — the tool orders the
    model to ask in plain words first; nothing fires, nothing is audited
 2. a homeowner's clear yes (confirmed=true) runs it — and the audit
    records the consent as user-confirmed
 3. a Pro tier acts on its own authority — audited as pro
 4. no recovery wired on this box -> the honest sentence, nothing invented
 5. a missing or malformed entity_id never reaches the hardware
 6. a recovery that did NOT bring the device back says so plainly and
    offers flag_for_pro — never silence, never invented success
 7. the recovery hook raising is an error string, never a crash
"""
import os
import sys
import tempfile

os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_dr_"))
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


CALLS = []
AUDITS = []


def runner(user, recover=None):
    r = object.__new__(assist.ToolRunner)
    r.user = user
    r.awareness = {"recover": recover} if recover else {}
    r.actions = []
    r._audit = lambda tool, **kw: AUDITS.append((tool, kw))
    return r


HOME = {"id": "u1", "name": "Homeowner", "role": "member"}
PRO = {"id": "t1", "name": "Tech", "is_admin": True, "tech": True}
ok_fn = lambda eid: (CALLS.append(eid) or {"ok": True, "did": "reload"})

# 1 · a homeowner without consent is refused; nothing fires
CALLS.clear(); AUDITS.clear()
out = runner(HOME, ok_fn).t_device_recover({"entity_id": "media_player.tv"})
check("a homeowner WITHOUT consent is refused",
      "needs the user's ok" in str(out.get("error", "")))
check("  …the refusal orders a plain-words ask and a clear yes",
      "plain" in str(out.get("error", "")) and "yes" in str(out.get("error", "")))
check("  …and the hardware was never touched", CALLS, [])
check("  …and nothing was audited (no action happened)", AUDITS, [])

# 2 · a clear yes runs it, audited as user-confirmed
_rr = runner(HOME, ok_fn)
_rr.consent_ok = True    # 5 Oct 2026: the yes is proven by Core, not only flagged
out = _rr.t_device_recover(
    {"entity_id": "media_player.tv", "confirmed": True})
check("a homeowner's clear yes runs the recovery",
      out.get("ok") is True and CALLS == ["media_player.tv"])
check("  …audited with consent recorded as user-confirmed",
      AUDITS and AUDITS[-1][1].get("consent") == "user-confirmed")

# 3 · a Pro tier acts on its own authority
CALLS.clear()
out = runner(PRO, ok_fn).t_device_recover({"entity_id": "media_player.tv"})
check("a Pro tier runs without in-chat consent",
      out.get("ok") is True and CALLS == ["media_player.tv"])
check("  …audited as pro", AUDITS[-1][1].get("consent"), "pro")

# 4 · no recovery wired: the honest sentence
out = runner(PRO).t_device_recover({"entity_id": "media_player.tv"})
check("no recovery wired: 'recovery isn't available on this system'",
      "isn't available" in str(out.get("error", "")))

# 5 · a missing or malformed entity_id never reaches the hardware
CALLS.clear()
for bad in ({}, {"entity_id": ""}, {"entity_id": "notanentity"}):
    runner(PRO, ok_fn).t_device_recover(bad)
check("missing/malformed entity_ids never reach the hardware", CALLS, [])

# 6 · a failed recovery says so and offers flag_for_pro
out = runner(PRO, lambda eid: {"ok": False}).t_device_recover(
    {"entity_id": "media_player.tv"})
check("a failed recovery is never dressed up as success",
      out.get("ok"), False)
check("  …and the next step says it plainly and offers flag_for_pro",
      "didn't come back" in str(out.get("next", ""))
      and "flag_for_pro" in str(out.get("next", "")))

# 7 · the hook raising is an error, never a crash
def _boom(eid):
    raise RuntimeError("plug unreachable")


out = runner(PRO, _boom).t_device_recover({"entity_id": "media_player.tv"})
check("the recovery hook raising returns an error string, never a crash",
      out.get("error"), "plug unreachable")

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
