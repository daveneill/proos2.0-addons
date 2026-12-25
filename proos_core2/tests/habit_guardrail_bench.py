"""
Habit-layer guardrail bench — run: python3 tests/habit_guardrail_bench.py

Pro-Assistant doctrine, the hard line (ProOS_Assist_Pro_Assistant_Design_2026-08-07
§2/§6): learned data must NEVER touch the deterministic engine verdict, and the
habit layer must be read-only. This proves it STRUCTURALLY so it can't quietly
drift: no engine module may import the usage (habit) layer, and usage.py itself
may not call a service, publish a verdict, or write a journal event. If a future
change wires habits into the engine, this bench fails first.
"""
import glob
import os
import re
import sys

HERE = os.path.dirname(__file__)
PROOS = os.path.join(HERE, "..", "proos")

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


_IMPORT_USAGE = re.compile(
    r"(^|\n)\s*(import\s+usage|from\s+\.\s*import\s+usage|"
    r"from\s+proos\s+import\s+usage|from\s+\.usage\b|import\s+proos\.usage)")

# Only Assist may read the habit layer. Every other module — and ESPECIALLY the
# ones that compute or publish the room verdict — must not import it.
ALLOWED = {"usage.py", "assist.py"}
offenders = []
for path in sorted(glob.glob(os.path.join(PROOS, "*.py"))):
    name = os.path.basename(path)
    if name in ALLOWED:
        continue
    with open(path, encoding="utf-8") as fh:
        if _IMPORT_USAGE.search(fh.read()):
            offenders.append(name)

check("no engine/Core module imports the habit layer", offenders == [])
# name the verdict engine explicitly so the intent is unmistakable
for eng in ("ctlbridge.py", "cmdstate.py", "musicstat.py"):
    check("engine module %s does not import usage" % eng, eng not in offenders)

# usage.py is READ-ONLY: it may not act, publish, or write history
with open(os.path.join(PROOS, "usage.py"), encoding="utf-8") as fh:
    usrc = fh.read()
check("usage.py calls no service", "call_service" not in usrc)
check("usage.py publishes no verdict",
      "_publish" not in usrc and "proos_activity" not in usrc)
check("usage.py writes no journal event", ".emit(" not in usrc)
check("usage.py imports no engine (ctlbridge/cmdstate)",
      "ctlbridge" not in usrc and "cmdstate" not in usrc)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
