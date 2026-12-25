"""A person turning their TV off is NOT a "drop" — only losing the link is.
Run: python3 tests/sessmon_link_drop_bench.py

STAGE 3 BUILD 2 (16 Aug 2026). Census finding X1, and the census's own
words: "a PERSON turning a device on and off three times in half an hour is
counted as three drops — a normally used TV on a busy evening earns a
warning incident claiming its integration link is unstable, plus an
unrequested integration reload." The DEAD set included `off` and `standby`
— deliberate human power states — so the counter could not tell a remote
control from a failure. The manufactured incident contradicted three
honest readings.

THE READING THAT REPLACES THE RULE: a drop is losing the REPORTING LINK —
a transition to `unavailable`/`unknown`/absent, states no human causes
with a remote. HA natively distinguishes becoming-unavailable from
user-off; now sessmon does too.

THE 2 AUG CASE THIS MODULE WAS BUILT FOR IS NOT ABANDONED — it is
reassigned to evidence: the Family Room Apple TV's phantom "off" (a
session loss disguised as a power-off) is the frozen-session check's
territory, where the network witness's TRAFFIC distinguishes a phantom off
(data still flowing) from a real one (silence). A phantom off with no
traffic is indistinguishable from a person pressing a button, and under
the product's law a claim that cannot be distinguished is not made. That
residual is recorded, not hidden.

RULES DRIVEN:
 1. alive -> unavailable/unknown = a drop (link loss still counts)
 2. alive -> off/standby = NOT a drop (a power button is not a failure)
 3. an evening of telly (3 user power-cycles in 30 min) never reads
    "unstable" — the census's exact scenario
 4. three real link losses in the window still do
 5. recovery transitions unchanged
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos.sessmon import observe, unstable                   # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


E = "media_player.tv"
T0 = 1_000_000.0

# 1 · link loss still counts
mem = {}
observe(mem, E, "on", T0)
check("alive -> unavailable IS a drop (link lost)",
      observe(mem, E, "unavailable", T0 + 10), "drop")
observe(mem, E, "on", T0 + 20)
check("alive -> unknown IS a drop",
      observe(mem, E, "unknown", T0 + 30), "drop")

# 2 · a power button is not a failure
mem = {}
observe(mem, E, "playing", T0)
check("playing -> off is NOT a drop — a person pressed a button",
      observe(mem, E, "off", T0 + 10), None)
observe(mem, E, "on", T0 + 20)
check("on -> standby is NOT a drop",
      observe(mem, E, "standby", T0 + 30), None)

# 3 · the census's exact scenario: an evening of telly
mem = {}
t = T0
for _ in range(3):                      # three deliberate power cycles
    observe(mem, E, "playing", t)
    observe(mem, E, "off", t + 60)
    t += 600
check("three USER power-cycles in 30 min never read 'unstable'",
      unstable(mem, E, t), False)

# 4 · three real link losses still do
mem = {}
t = T0
for _ in range(3):
    observe(mem, E, "playing", t)
    observe(mem, E, "unavailable", t + 60)
    t += 600
check("three real LINK losses in the window still read 'unstable'",
      unstable(mem, E, t), True)

# 5 · recovery unchanged
mem = {}
observe(mem, E, "unavailable", T0)
check("dead -> alive is a recovery, exactly as before",
      observe(mem, E, "playing", T0 + 10), "recover")

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
