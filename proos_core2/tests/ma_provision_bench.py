"""
MA PROVISION/START bench — run: python3 tests/ma_provision_bench.py

Dave, 14 Aug 2026, after unlinking ProOS Music and trying to turn it back on:
"Stuck on this page trying to start — tried multiple times."

THE DEFECT (register 136). `_ma_provision()` ran ONE fixed sequence: register
the repo, reload the store, INSTALL, set boot, start. On a fresh box that is
right. On Dave's box the add-on was already installed and merely STOPPED — so
the install step failed (it is already installed), the fallback install failed
too, the exception escaped to the outer handler, and **the start call was
never reached**. Pro sat on "Starting…" forever, and no number of retries
could ever work, because every retry took the same doomed path.

Measured proof: the Supervisor started the very same add-on first time when
asked directly. The add-on was never the problem; the plan was.

THE RULE THIS BENCH HOLDS: the work is decided by what the box ALREADY HAS,
and STARTING is never a casualty of an earlier step. A pure planner decides
the steps, so it can be tested by calling it rather than by installing an
add-on.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import mastore                                       # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


# ── a fresh box: the full provision ────────────────────────────────────────
fresh = mastore.provision_steps(installed=False)
kinds = [s["step"] for s in fresh]
check("a NOT-INSTALLED box gets the full provision",
      kinds == ["repo", "reload", "install", "boot", "start"])

# ── Dave's box: installed, merely stopped ──────────────────────────────────
stopped = mastore.provision_steps(installed=True)
kinds2 = [s["step"] for s in stopped]
check("an ALREADY-INSTALLED box never tries to install again",
      "install" not in kinds2)
check("  …and it still STARTS — the defect that stranded Dave on 'Starting…'",
      "start" in kinds2)
check("  …skipping the store work it does not need",
      "repo" not in kinds2 and "reload" not in kinds2)
check("  …and it is exactly boot-then-start, in that order",
      kinds2 == ["boot", "start"])

# ── starting can never be a casualty of an earlier failure ─────────────────
check("every step says whether a failure may abort the run",
      all("required" in s for s in fresh))
check("  …only START is required; the rest are best-effort",
      [s["step"] for s in fresh if s["required"]] == ["start"]
      and [s["step"] for s in stopped if s["required"]] == ["start"])
check("  …and START is always the LAST step, so nothing can preempt it",
      fresh[-1]["step"] == "start" and stopped[-1]["step"] == "start")

# ── each step carries the call to make; the planner invents no paths ───────
by = {s["step"]: s for s in fresh}
check("the install step tries the store path first, with a fallback",
      by["install"]["paths"][0].startswith("/store/addons/")
      and by["install"]["paths"][1].startswith("/addons/"))
check("  …and start is a single, unambiguous call",
      len(by["start"]["paths"]) == 1
      and by["start"]["paths"][0].endswith("/start"))
# PIN CORRECTED before it first went green: it demanded {slug} in EVERY path,
# but /store/repositories and /store/reload are store-level endpoints that
# legitimately name no add-on. The rule meant is the one below — every ADD-ON
# call is slug-driven, so nothing is hardcoded to one product's name.
check("  …every add-on-specific path is slug-driven, never hardcoded",
      all("{slug}" in p for s in fresh for p in s["paths"]
          if "/addons/" in p))

# ── the wiring ─────────────────────────────────────────────────────────────
SRV = open(os.path.join(os.path.dirname(__file__), "..", "server.py"),
           encoding="utf-8").read()
_CODE = "\n".join(l for l in SRV.splitlines() if not l.lstrip().startswith("#"))
check("SOURCE PIN: the provisioner runs the PLAN, not a fixed sequence",
      "provision_steps(" in _CODE)
check("SOURCE PIN: it asks the box what it already has",
      "_addon_state(_MA_ADDON_SLUG)" in _CODE)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
print("""
MANUAL GATE — the sentence that started this:
  Stop ProOS Music, then press the start control in Pro. It must come up.
  Not 'Starting…' forever — running, first time.
""")
sys.exit(1 if FAIL else 0)
