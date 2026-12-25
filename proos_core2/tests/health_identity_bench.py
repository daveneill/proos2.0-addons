"""
Health identity bench — run: python3 tests/health_identity_bench.py

RULE (Dave's 5 Aug ruling #2): identity and detection key off immutable ids
(area_id, device_id, unique_id), NEVER names. Names are display only — the
"not editable architecture" so a rename / installer edit / remove-and-re-add
never throws.

The old `duplicate_names` health check grouped a room's media players by
friendly_name and raised a warning on a collision. That was a name-keyed proxy
for the re-added-integration trap — but check #1 `committed_unavailable` already
catches that trap by the HONEST signal: the committed entity id going
unavailable (its cause text even names the "NEW entity id" scenario). So the
name check was retired (Stage 5): redundant, and it false-positived on two live
devices that legitimately share a name.

This bench pins that `check_room` no longer keys any detection on a name, and
that the id-based `committed_unavailable` mechanism remains.

PIN REWRITTEN 14 Aug 2026 (register 146), and stated rather than quietly
widened. The pin scoped its search "from `def _scan` to `def _ensure`" — an
assumption that nothing else ever lives between them. Register 146 added the
DISPLAY helpers (`_friendly`, `_name_list`) and `_witness_integrity` in that
gap, so the pin began reading a device's friendly name being used for WORDS on
a card and calling it an identity break. The doctrine has always been "names
are display only" — the rule is that names must never key DETECTION. So the
pin now scopes to `_scan` itself (to the next top-level def) and gains a check
that the new card's identity is keyed on constants, never on a name. The rule
is unchanged and now measured where it actually applies.
"""
import os
import re
import sys

HERE = os.path.dirname(__file__)
SRC = open(os.path.join(HERE, "..", "proos", "healthmon.py"),
           encoding="utf-8").read()


def _fn_body(name):
    """One top-level function, start to the next top-level def."""
    at = SRC.find("def %s(" % name)
    if at < 0:
        return ""
    nxt = SRC.find("\ndef ", at + 5)
    return SRC[at:nxt if nxt > 0 else len(SRC)]


# Scope to the health-scan function body (_scan holds checks #1..#5).
body = _fn_body("_scan")

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


check("_scan body isolated", len(body) > 0)

# identity is never a name: no friendly_name read, no name-keyed duplicate incident
check("_scan reads no friendly_name (names are display, not identity)",
      "friendly_name" not in body)
check("no name-keyed duplicate_names incident is emitted",
      '"kind": "duplicate_names"' not in body)

# the id-based mechanism that actually catches the re-add trap remains
check("committed_unavailable (immutable-id churn detector) still present",
      '"kind": "committed_unavailable"' in body)

# ── names may be SPOKEN, never keyed on (register 146) ─────────────────────
# The witness-integrity card names devices in its words — that is rule 13,
# "speak the home's words". What it must never do is decide anything by a
# name: its incident id keys on constants, and the classification it reports
# is made in netevidence from entity ids alone.
wit = _fn_body("_witness_integrity")
check("the witness card exists to be checked", len(wit) > 0)
check("…its incident id keys on constants, never on a device name",
      bool(re.search(r'_iid\("witness_broken", "site", "witness"\)', wit)))
check("…and it decides nothing by name: friendly names only reach the words",
      "friendly_name" not in wit)
check("the name helper is display-only — it reads the attribute and returns "
      "it, with no comparison",
      "==" not in _fn_body("_friendly"))

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
