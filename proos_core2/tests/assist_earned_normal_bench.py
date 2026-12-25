"""
Earned-normal bench (W4) — run: python3 tests/assist_earned_normal_bench.py

Dave, 9 Aug 2026: "Assist is supposed to have a complete toolbox of tools to
know everything about what is happening or has been happening but it was asked
and said everything was normal."

The audit's finding: Assist wasn't lying, it was lied to — every health tool it
owned consumed the watcher/monitor/incident layers, it had NO tool that read the
witnesses directly, and no way to distinguish 'no fault raised' from 'no fault
exists'. It ASSUMED silence was evidence. This pins the fix:

  1. RAW EVIDENCE EXISTS: a device_liveness tool exposing, per device, the
     integration state AND the witness answer AND the verdict.
  2. THE EVIDENCE IS ALWAYS THERE: the watcher keeps and reports the witness
     answer even when a device is healthy — not only during a fault.
  3. NORMAL IS EARNED: home_status carries witness_coverage (confirmed /
     not answering / no witness) with a ready-made honest statement.
  4. THE DOCTRINE SAYS SO: 'silence must be earned', 'never a bare all
     normal', and no-fault-raised != no-fault-exists are in the prompt.
"""
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
A = open(os.path.join(HERE, "..", "proos", "assist.py"), encoding="utf-8").read()
W = open(os.path.join(HERE, "..", "proos", "watcher.py"), encoding="utf-8").read()

PASS, FAIL = 0, []
# ── RE-ANCHORED BY THE CUT (19 Aug 2026, register 227) ──────────────────
# The doctrine was 3,216 words. Everything in it that is TOPIC-specific —
# true only when the subject arises — moved to the knowledge store
# (register 226), where it is READ when it is relevant instead of
# recited before every question. The rulings below did not change and
# were not dropped: the pin follows the content to where it now lives.
# If a later build deletes one from the store, these fail.
def _store_text():
    from proos import knowledge as _k
    return " ".join(" ".join(d["body"].lower().split()) for d in _k.shipped())


STORE = _store_text()



def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


# ── 1 · the raw-evidence tool ───────────────────────────────────────────────
check("device_liveness tool schema exists", '"name": "device_liveness"' in A)
check("  its description demands evidence before an all-clear",
      "EARNED" in A.split('"name": "device_liveness"')[1][:900])
check("t_device_liveness is implemented", "def t_device_liveness(self" in A)
check("  it reads the watcher report (raw layer, not a summary)",
      'self.awareness.get("watchers")' in
      A.split("def t_device_liveness")[1][:800])
check("  it distinguishes present / gone / none-bound / unknown",
      all(x in A.split("def t_device_liveness")[1][:1600]
          for x in ('"present"', '"gone"', '"none-bound"', '"unknown"')))
check("  and states the off+gone meaning (dead, not switched off)",
      "stays on the network" in A.split("def t_device_liveness")[1][:2400])   # register 450: rows grew a port reading

# ── 2 · the evidence is always there (not only during faults) ──────────────
check("watcher KEEPS the witness answer when healthy",
      "rt.reachable = live_reachable" in W)
check("  and the report exposes it unconditionally",
      '"reachable": rt.reachable,' in W and
      '"reachable": rt.reachable if is_fault else None' not in W)

# ── 3 · home_status: normal is earned ───────────────────────────────────────
hs = A.split("def t_home_status")[1][:2600]
check("home_status computes witness_coverage", '"witness_coverage"' in hs)
for k in ('"confirmed_on_network"', '"not_answering"', '"no_witness_bound"'):
    check(f"  coverage carries {k}", k in hs)
check("  with a ready-made honest statement",
      '"statement"' in hs and "independently confirmed" in hs)

# ── 4 · the doctrine ────────────────────────────────────────────────────────
check("doctrine: SILENCE MUST BE EARNED block present",
      "SILENCE MUST BE EARNED" in A)
check("  the prompt says say the COVERAGE, not a bare claim",
      "say the coverage" in A.lower())
check("  no fault raised is NOT no fault existing",
      "no fault raised is not the same as no fault existing" in A.lower())
# The two wordings below moved to the knowledge store with the cut
# (register 227): a bare "all normal" and device_liveness both belong to
# the AWARENESS document, read when a general claim is being made.
check("  never a bare 'all normal' (store)", "bare 'all normal'" in STORE)
check("  device_liveness answers the power-state question (store)",
      "device_liveness" in STORE)

# ── 5 · offered to everyone (a homeowner may ask 'is everything ok') ────────
check("device_liveness is NOT tier-gated in the caps map",
      '"device_liveness":' not in A.split("def _active_tools")[0]
      .split("automation_delete")[1][:600])

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
