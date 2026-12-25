"""Room to finish the job, and an honest stop when there isn't.
Run: python3 tests/assist_out_of_steps_bench.py

DAVE, 19 Aug 2026 — Stage 1. Measured against the job he watched a
Developer session do by hand with the platform's own tools:

    read the speaker · write the script · run it · READ THE DEVICES
    BACK · fix it · run it again · verify · attach it to the scene ·
    confirm

NINE steps, one room, everything going right. The limit was EIGHT.

And what it said when it ran out was "I hit my action limit for one
request." The audit called that a silent stop. Reading it, it was not
silent — it was worse: it SPOKE, and replaced whatever the model was
about to say, so a turn that had already changed things in the house
reported none of them. The person was left not knowing what had been
done to their home.

DRIVEN — the real functions:
 1. the limit is big enough for that job, with room for a second room
 2. the out-of-steps reply is built from the RUN RECORD: the acts that
    actually happened, named
 3. it says plainly that it did NOT finish, and never claims it worked
 4. a turn that changed nothing says so — silence about acts is not the
    same as no acts
 5. whatever the model had already said is carried, not thrown away
 6. ONE derivation: both providers speak through it, so they cannot
    drift apart
"""
import inspect
import os
import sys
import tempfile

os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_oos_")
HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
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


# 1 · enough room for the job that defined the number
check("the step limit fits the proven-script job (9) with room to spare",
      A._MAX_TOOL_ROUNDS >= 18, True)
check("  …and is not unbounded — a runaway turn still ends",
      A._MAX_TOOL_ROUNDS <= 40, True)


def runner(acts=(), reads=0):
    r = object.__new__(A.ToolRunner)
    r.actions = [{"tool": t} for t in acts]
    r.trace = ([{"kind": "read"}] * reads) + [{"kind": "act"} for _ in acts]
    return r


# 2-3 · the record, and the honesty
msg = A._ran_out(runner(("room_activity", "room_volume", "room_activity"), 5))
low = msg.lower()
check("it names how many actions actually happened", "3 action" in low)
check("  …and names them", "room_activity" in low and "room_volume" in low)
check("  …without repeating a tool it used twice",
      low.count("room_activity"), 1)
check("it says the reads happened too", "read 5 things" in low)
check("it says plainly that it did NOT finish",
      "ran out of steps" in low and "not completed it" in low)
check("it refuses to claim the job works",
      "not claiming it works" in low)
# The first spelling of this pin looked for "it works." and matched the
# message's OWN denial — "I am not claiming it works." A pin that fires
# on the very sentence it is protecting. It now looks for positive
# completion claims only.
check("  …and never announces completion",
      any(w in low for w in ("all done", "finished it", "that's sorted")),
      False)
check("it offers the way forward", "carry on" in low)

# 4 · a turn that changed nothing says so — that is a reading too
msg0 = A._ran_out(runner((), 4))
check("a turn that changed nothing SAYS nothing was changed",
      "nothing in the home was changed" in msg0.lower())
check("  …and still owns that it did not finish",
      "ran out of steps" in msg0.lower())

# 5 · the model's own partial words survive
msg2 = A._ran_out(runner(("room_volume",), 1),
                  "Volume moved to 15%, but it is still paused.")
check("what the model had already said is carried, not thrown away",
      "still paused" in msg2)

# 6 · ONE derivation — both providers end through the same function, so
# the two paths cannot drift into different stories
for fn in ("_chat_claude", "_chat_openai"):
    src = inspect.getsource(getattr(A, fn))
    check("%s ends through the one honest stop" % fn,
          "_ran_out(runner" in src)
    check("  …and %s no longer carries the old bare apology" % fn,
          "hit my action limit" in src, False)
    check("  …and %s still bounds the loop" % fn,
          "_MAX_TOOL_ROUNDS" in src)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
