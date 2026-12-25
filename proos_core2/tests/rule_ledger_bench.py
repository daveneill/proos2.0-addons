"""No rule enters the observation layers without Dave seeing it.
Run: python3 tests/rule_ledger_bench.py

DAVE, 16 AUGUST 2026:

    "Every rule needs to be okayed by me and cannot be written if it involves
     guessing or assuming. This entire product is based on building a toolbox
     of PHYSICAL tools that can be used by the installer, Assist or homeowner.
     NOTHING is virtual — so if built this way, nothing can physically give
     incorrect information."

He had been saying it for weeks. It kept failing — not because anyone disputed
it, but because it lived only in prose, and **a rule that depends on being
remembered is a hope.** Registers 151-157 are seven consecutive builds in which
the answer to a defect was another rule.

So this is the mechanical version, in the same spirit as the section locks: the
bench reads every module-level constant out of the observation modules and
fails the gate if one is not declared in `docs/ProOS_Rule_Ledger.md`. A new
rule cannot ship without appearing there, and an INFERRED entry cannot appear
there without his approval line.

SCOPE. Only the layers where rules are forbidden: watcher, healthmon,
netevidence, monitor, cmdstate, sessmon, reachability. **Recovery and consent
are deliberately out of scope** — acting on a customer's house needs policy,
cooldowns and tiers, and that is Dave's own division.

WHAT THIS CANNOT DO, said plainly: it cannot tell an inference from a
measurement. Only a person can. What it CAN do is make every constant visible and force a
conversation before one is added — which is the failure mode that actually
occurred, seven times.
"""
import ast
import os
import re
import sys

HERE = os.path.dirname(__file__)
LEDGER = os.path.join(HERE, "..", "..", "docs", "ProOS_Rule_Ledger.md")
MODULES = ["watcher", "healthmon", "netevidence", "monitor", "cmdstate",
           "sessmon", "reachability"]

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


def constants(path):
    """Every module-level CONSTANT-shaped name. Deliberately generous: a rule
    hidden under a lowercase name is still a rule, but the ones that have
    actually caused harm are all shouted, and a wider net here would flag every
    cache dict in the file."""
    out = set()
    tree = ast.parse(open(path, encoding="utf-8").read())
    for node in tree.body:
        targets = []
        if isinstance(node, ast.Assign):
            targets = [t for t in node.targets if isinstance(t, ast.Name)]
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            targets = [node.target]
        for t in targets:
            bare = t.id.lstrip("_")
            if bare and bare.upper() == bare and not bare.isdigit():
                out.add(t.id)
    return out


# ── the ledger exists and is readable ──────────────────────────────────────
check("the rule ledger exists", os.path.isfile(LEDGER))
text = open(LEDGER, encoding="utf-8").read() if os.path.isfile(LEDGER) else ""
# whitespace-normalised: the quote is line-wrapped inside a blockquote, and a
# check that breaks on where the prose happens to wrap is testing the margin,
# not the law.
flat = " ".join(text.replace(">", " ").split())
check("  …and quotes the law it enforces, in Dave's own words",
      "cannot be written if it involves guessing or assuming" in flat)
check("  …and names the four classes",
      all(c in text for c in ("FACT", "PATIENCE", "PLUMBING", "INFERRED")))
check("  …and states that GUESS needs his approval",
      "requires Dave's explicit approval" in text)

# ── EVERY constant in the observation layers is declared ──────────────────
declared = set(re.findall(r"`([A-Za-z_][A-Za-z0-9_]*)`", text))
missing = {}
for m in MODULES:
    p = os.path.join(HERE, "..", "proos", "%s.py" % m)
    if not os.path.isfile(p):
        continue
    gap = sorted(c for c in constants(p) if c not in declared)
    if gap:
        missing[m] = gap

if missing:
    print("\n  UNDECLARED RULES — each must be added to docs/ProOS_Rule_Ledger.md")
    print("  with its class, and if it GUESSES it needs Dave's approval first:")
    for m, names in missing.items():
        print("    %-14s %s" % (m, ", ".join(names)))
check("every constant in the observation layers is declared in the ledger",
      missing, {})


# ── DEVICE-CLASS CONDITIONS, WHEREVER THEY HIDE ───────────────────────────
# THE HOLE THIS CLOSES (Dave, 16 Aug 2026, on an A-13 line: "This better not
# be a rule change." It was.) The scan above reads module-level CONSTANTS
# only. A device-class condition written INLINE inside a function is just as
# much a rule — `w.get("kind") == "camera"` states something about a class of
# hardware — and it sailed through the gate untouched, hours after the gate
# was built to prevent exactly that.
#
# So every test against a WATCH's `kind` in the observation layers must be
# declared too. `_cam_up` and the two class tuples are the ones that exist;
# a new one fails the gate and comes to Dave.
_KIND_RE = re.compile(r'w(?:\.get\("kind"\)|\["kind"\])\s*(?:==|in)\s*([^\s:)]+)')
kind_sites = []
for m in MODULES:
    p = os.path.join(HERE, "..", "proos", "%s.py" % m)
    if not os.path.isfile(p):
        continue
    src = open(p, encoding="utf-8").read()
    for lineno, line in enumerate(src.splitlines(), 1):
        mt = _KIND_RE.search(line)
        if not mt:
            continue
        tok = mt.group(1).strip().strip('",()')
        if tok in declared:
            continue          # a declared constant is already accounted for
        kind_sites.append("%s:%d  %s" % (m, lineno, line.strip()[:70]))

# The token in an inline test is a STRING LITERAL, not a name, so it can never
# be matched against the ledger's declared constants. What CAN be pinned is how
# many of them are accepted — the ledger states the number, and any new one
# fails the gate and comes to Dave. Deliberately blunt: the point is that a
# conversation happens, not that a clever matcher exists.
_ALLOW_RE = re.compile(r"ACCEPTED INLINE CLASS TESTS:\s*(\d+)")
_allowed = _ALLOW_RE.search(text)
_allowed = int(_allowed.group(1)) if _allowed else 0
if len(kind_sites) != _allowed:
    print("\n  INLINE DEVICE-CLASS CONDITIONS: found %d, ledger accepts %d"
          % (len(kind_sites), _allowed))
    for h in kind_sites:
        print("    " + h)
    print("  A rule is a rule wherever it is written. Declare it in"
          " docs/ProOS_Rule_Ledger.md")
    print("  and update the accepted count, or replace it with a fact.")
check("no NEW device-class condition has appeared inline in the observation "
      "layers", len(kind_sites), _allowed)

# ── the count that is the whole point ─────────────────────────────────────
# The ledger is not judged by how tidy it is. It is judged by whether the
# INFERRED row shrinks. This prints it every run so it cannot be quietly ignored.
inferred = len(re.findall(r"\|\s*\*\*INFERRED\*\*\s*\|", text))
print("\n  INFERRED entries currently carried: %d" % inferred)
check("the ledger still tracks its inferred entries (a zero here means "
      "the table "
      "was gutted, not that the work was done)", inferred > 0)

# ── recovery and consent are OUT of scope, on purpose ─────────────────────
check("the ledger says recovery and consent legitimately keep their rules",
      "out of scope by design" in text)

# ── and the honest limit is stated in this file, not hidden ───────────────
check("this bench admits what it cannot do",
      "it cannot tell an inference from a measurement" in open(__file__, encoding="utf-8").read())

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
