"""REGISTER 1987 (Dave 14 Dec 2026 13:04 "yes"): approve platform 2026.12.2 so Pro's Updates card offers it.
WHY: the KNX import rides on the platform's own entity and area suggestions (knx/get_entity_suggestions,
knx/get_suggested_areas), present from 2026.12.0 and absent from 2026.11.1, which the box runs (register 1986).
Dave's box is the staging box until beta (823). The OS stays approved at 18.3 (18.4 not asked for)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
A = json.load(open(os.path.join(HERE, "..", "proos", "approved_versions.json")))
fails = 0
def check(name, got, want):
    global fails
    ok = got == want
    if not ok: fails += 1
    print(("  ok    " if ok else "  FAIL  ") + name + ("" if ok else "  got %r want %r" % (got, want)))
check("platform 2026.12.2 is approved (KNX suggestions are in 2026.12.0+)", A.get("platform"), "2026.12.2")
check("the OS stays at 18.3", A.get("os"), "18.3")
check("the approval says when and why", [A.get("approved_on"), "1987" in str(A.get("why", ""))], ["2026-12-14", True])
print("\n%d failed" % fails)
sys.exit(1 if fails else 0)
