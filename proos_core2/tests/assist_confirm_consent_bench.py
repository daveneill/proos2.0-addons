"""
Assist confirm-is-consent bench — run: python3 tests/assist_confirm_consent_bench.py

Pro-Assistant doctrine H1 (7 Aug, ProOS_Assist_Pro_Assistant_Design_2026-08-07):
when the machine evidence is genuinely ambiguous — the thing panels lie about —
Assist asks the PERSON one sharp question. Their answer is the witness the
integration couldn't give AND the consent to act: confirm and permission are one
exchange. Diagnose freely; change nothing until the yes. This pins that language
in the system doctrine so it can't quietly drift out.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import assist                                        # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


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


HOME = assist._system_prompt({"id": "h", "name": "Sam"}, "Test Home")       # homeowner
PRO = assist._system_prompt({"id": "p", "name": "Pat", "is_admin": True}, "Test Home")  # installer

for label, p in (("homeowner", HOME), ("installer", PRO)):
    low = p.lower()
    # the person is the witness of last resort
    check("%s: the person is the witness of last resort (store)" % label,
          "witness of last resort" in STORE)
    # ask ONE sharp question, don't interrogate / don't guess
    check("%s: ask ONE sharp question, don't interrogate (store)" % label,
          "one sharp question" in STORE and "interrogat" in STORE)
    check("%s: and the PROMPT still carries the law itself" % label,
          "one sharp question" in low)
    # the same answer is the consent — confirm and permission are one exchange
    check("%s: confirm and permission are one exchange (store)" % label,
          "one exchange" in STORE)
    check("%s: and the prompt says the confirm IS the consent" % label,
          "the confirm is the consent" in low)
    # diagnose free, act only on the yes
    check("%s: change nothing until the yes" % label,
          "until they say yes" in low or "until the yes" in low)
    # the division of labour: homeowner physical, installer/tech technical
    check("%s: homeowner confirms physical, installer technical (store)"
          % label, "physical" in STORE and "technical" in STORE)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
