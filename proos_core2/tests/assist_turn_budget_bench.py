"""A TURN HAS AN OUTER WALL, AND THE INTERFACE STOPS APOLOGISING.
Run: python3 tests/assist_turn_budget_bench.py

Register 491, 17 Sep 2026. Stage 6 of the plan of 17 Sep.

TWENTY-FOUR ROUNDS AT UP TO SEVENTY-FIVE SECONDS EACH is a theoretical half
hour, and nothing stood between a turn and that. This is the outer wall: past
the budget no NEW round is started, and the turn says where it got to using the
same honest run-record report the round limit already used -- what it changed,
what it read, where it had got to, and that it is not claiming to have finished.

THE NUMBER MATTERS, AND REGISTER 466 IS WHY. A real nine-step room job was being
killed by a NINETY-SECOND client timeout, and Dave was told "it may still have
completed" about work that had in fact finished. A budget tight enough to cut
that job would repeat that mistake from the other side. Three minutes is twice
it: it never touches a legitimate job, it only stops a runaway.

AND IT NEVER ABORTS WORK IN FLIGHT. The check sits BETWEEN rounds. A round that
has started runs to its end, because a tool acting on a house is not something
to hang up on -- which is register 466's ruling, and this build keeps it.

THE INTERFACE STOPS APOLOGISING. The dashboard's "Thinking..." line changed at
8, 18 and 35 seconds. Those stages were written when a turn took that long --
the product apologising for itself, in its own interface. Stages 1 to 5 removed
the reasons, so they are 20, 45 and 90 now. A turn that reaches them really is
slow, and saying so is honest rather than built-in.

PINNED:
 1. there is a budget, and it is generous enough not to cut register 466's job
 2. it is checked BETWEEN rounds, never inside one
 3. a turn that passes it stops and SAYS SO, from the run record
 4. and it says the time is why, not the steps
 5. what it actually did is still reported -- this is not a bare apology
 6. a turn inside the budget is untouched
 7. the interface's stages are re-timed, and the first word is still immediate
"""
import os
import sys
import tempfile
import time

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_budget_")

from proos import assist as A                                    # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


check("a turn has an outer wall", hasattr(A, "_TURN_BUDGET"))
BUDGET = getattr(A, "_TURN_BUDGET", 0)

# ── 1 · THE NUMBER ──────────────────────────────────────────────────────────
check("it is generous enough not to cut register 466's nine-step room job",
      BUDGET >= 150)
check("  …and it really is a wall, not the half hour that was there before",
      0 < BUDGET <= 600)

# ── 2 · IT IS CHECKED BETWEEN ROUNDS, NEVER INSIDE ONE ──────────────────────
import inspect                                                   # noqa: E402
SRC = inspect.getsource(A)
BODY = SRC[SRC.index("def _chat_claude("):SRC.index("_OPENAI_RESPONSES")]
check("the budget is checked in the loop", "_TURN_BUDGET" in BODY)
gi = BODY.find("if time.time() - _t_turn > _TURN_BUDGET:")
ri = BODY.find("_run_calls(runner, calls)")
check("  …AFTER the round's tools have run, not before or during", gi > ri > 0)
check("  …and it stops by returning, not by abandoning anything",
      'return _ran_out(runner, _partial, why="time")' in BODY)

# ── 3 · WHAT IT SAYS ────────────────────────────────────────────────────────
class _R:
    def __init__(self, acts=(), reads=0):
        self.actions = [{"tool": a} for a in acts]
        self.trace = ([{"tool": a, "kind": "act"} for a in acts]
                      + [{"tool": "home_status", "kind": "read"}] * reads)


def _ranout(why):
    """The OLD file's _ran_out takes no reason. A bench that CRASHES against
    the previous build proves nothing -- it has to fail, check by check."""
    try:
        return A._ran_out(_R(acts=("room_off",), reads=3),
                          "I had turned the Kitchen off", why)
    except TypeError:
        return A._ran_out(_R(acts=("room_off",), reads=3),
                          "I had turned the Kitchen off")


out_time = _ranout("time")
out_steps = _ranout("steps")
check("a turn stopped by the CLOCK says the time is why",
      "longer than I should be" in out_time)
check("  …and does not blame the steps", "ran out of steps" in out_time, False)
check("a turn stopped by the STEPS still says that", "ran out of steps" in out_steps)
check("  …and the two are not the same sentence", out_time == out_steps, False)

# NOT A BARE APOLOGY. Whatever stopped it, it reports what it actually did --
# which is the whole of register 228's lesson and is not weakened here.
for label, said in (("time", out_time), ("steps", out_steps)):
    check("stopped by %s: it still says what it CHANGED" % label,
          "What I actually changed" in said)
    check("  …and what it read", "I read 3 things" in said)
    check("  …and where it had got to", "I had turned the Kitchen off" in said)
    check("  …and that it is not claiming to have finished",
          "not claiming it works" in said)
    check("  …and how to carry on", "carry on" in said)

try:
    nothing = A._ran_out(_R(), "", "time")
except TypeError:
    nothing = A._ran_out(_R(), "")
check("a turn that changed nothing says so plainly",
      "Nothing in the home was changed." in nothing)

# ── 4 · A TURN INSIDE THE BUDGET IS UNTOUCHED ───────────────────────────────
A.load_config = lambda: {"provider": "claude", "api_key": "k", "model": "m"}


class _P:
    def load(self):
        return {"areas": {"kitchen": {"d": 1}}}


class _C:
    def area_registry(self):
        return [{"area_id": "kitchen", "name": "Kitchen"}]

    def entity_registry(self):
        return []

    def device_registry(self):
        return []

    def snapshot(self, x):
        return {}

    def _req(self, *a, **k):
        return []


A._room_contents = lambda *a, **k: None
if hasattr(A, "set_prerender"):
    A.set_prerender(None)


def _quick(u, b, h, on_text=None):
    return {"content": [{"type": "text", "text": "All done."}],
            "stop_reason": "end_turn", "usage": {}}


if hasattr(A, "_http_stream_claude"):
    A._http_stream_claude = _quick
A._http_json = _quick
r = A.chat(_C(), None, _P(), {"id": "u"}, "what is on", where=None)
check("a turn well inside the budget answers normally", r.get("reply"), "All done.")
check("  …and says nothing about running out", "longer than I should" in str(r), False)

# ── 5 · THE INTERFACE STOPS APOLOGISING ─────────────────────────────────────
DASH = open(os.path.join(HERE, "..", "apps", "dashboard.html"), encoding="latin1").read()
CODE = "\n".join(l for l in DASH.split("\n") if not l.lstrip().startswith("//"))
check("the stages are re-timed", "if(_sec===20)" in CODE and "else if(_sec===45)" in CODE
      and "else if(_sec===90)" in CODE)
check("  …and the old ones, written when a turn took that long, are gone",
      "_sec===8)" in CODE or "_sec===18)" in CODE or "_sec===35)" in CODE, False)
check("the first word is still immediate, before any stage",
      "b.textContent=_stages[0];" in CODE)
check("  …and a REAL step still beats a written-in-advance stage",
      "if(thinking._live) return;" in CODE)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
