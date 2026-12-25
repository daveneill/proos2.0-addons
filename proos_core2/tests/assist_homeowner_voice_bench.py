"""THE HOMEOWNER HEARS THE ANSWER, NOT THE REPORT — and the checking is
unchanged.
Run: python3 tests/assist_homeowner_voice_bench.py

15 Sep 2026, register 463. Dave, after a conversation on the dashboard: "I had
a conversation and it was giving far too much information — is there any
difference currently in relation to how assist answers a homeowner to an
installer?"

WHAT WAS THERE, read from the code before touching it: the doctrine is
identical for every tier except one closing paragraph a homeowner gets (plain
language, no commissioning, hand it to the installer), and the tool list — a
pro tool is never offered below its tier, so nobody meets a refusal. NOTHING
set the SHAPE of an answer by tier. Two universal rules push detail at
everyone: "answer anything, at natural length", and SILENCE MUST BE EARNED,
which tells Assist to state the coverage — how many devices were watched, how
many confirmed independently, how many are not answering. That paragraph was
written (9 Aug, register W4) for a professional asking after the health of a
house, and it was reaching a homeowner who asked if everything was OK.

THE RULING (Dave, 15 Sep): the checking does not change — Assist still reads
everything before it speaks and may still never claim what it did not read.
What changes is what is SAID ALOUD to a homeowner: the answer first, the
evidence on request.

RULES DRIVEN (the real prompt, both tiers built and compared):
 1. the homeowner paragraph now shapes the answer: lead with the answer in a
    sentence or two, the detail offered rather than recited
 2. the coverage arithmetic is named as the professional's report, not a
    homeowner's answer — and "if anything needs attention, say so plainly" is
    in the same breath, so brevity can never become hiding
 3. the installer/tech/owner prompt is UNCHANGED — no shortening reaches a
    professional
 4. the honesty rules are untouched for everyone: SILENCE MUST BE EARNED, say
    the coverage, no-fault-raised is not no-fault-existing, LOOK BEFORE YOU
    SPEAK
 5. the two tiers still differ only where they should: the homeowner block,
    and the tools each is offered
"""
from __future__ import annotations

import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_hv_"))

from proos import assist  # noqa: E402

PASS = 0
FAIL = []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s  wanted %r got %r" % (name, want, got))


HOME = assist._system_prompt({"id": "h", "name": "Sam"}, "Test Home")
INST = assist._system_prompt({"id": "i", "name": "Dave", "is_admin": True}, "Test Home")
hl, il = HOME.lower(), INST.lower()

# 1 · the homeowner's answer has a shape
check("the homeowner is told to lead with the answer, briefly",
      "lead with the answer" in hl and ("a sentence or two" in hl or "one or two sentences" in hl))
check("  …with the detail OFFERED, not recited",
      "offer the detail" in hl or "offer them the detail" in hl)

# 2 · the coverage arithmetic is the professional's report — and honesty holds
check("the counts are named as the professional's report, not a homeowner's answer",
      ("coverage" in hl and "report" in hl))
check("  …and anything needing attention is still said plainly",
      "needs attention" in hl or "needing attention" in hl)
check("  …with the installer still the way out when it is beyond a remote fix",
      "flag_for_pro" in hl)

# 3 · nothing shortens a professional
for phrase in ("lead with the answer", "offer the detail"):
    check("  …the professional prompt carries no homeowner shaping: %r" % phrase,
          phrase in il, False)

# 4 · the honesty rules are untouched, both tiers
for phrase in ("SILENCE MUST BE EARNED", "say the coverage",
               "no fault raised is not the same as no fault existing",
               "LOOK BEFORE YOU SPEAK"):
    check("both tiers keep: %s" % phrase[:34],
          (phrase.lower() in hl) and (phrase.lower() in il), True)

# 5 · the tiers differ where they should, and only there
check("the homeowner block is the difference between the two prompts",
      len(INST) < len(HOME) and INST in HOME or
      HOME.startswith(INST.split("You are speaking with")[0][:400]))
check("  …and the homeowner is still told they cannot commission",
      "cannot commission" in hl and "cannot commission" not in il)
check("  …the role line still names the tier",
      "role: homeowner" in hl and "role: installer" in il)

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
