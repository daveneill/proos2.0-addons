"""A TURN IS A JOB — it outlives the browser, it is watched, and there is one.
Run: python3 tests/assist_job_one_turn_bench.py

15 Sep 2026, register 466. Dave, watching Assist build a nightly 6pm schedule
for the Family Room Apple TV, got three replies in a row: "Timed out — complex
requests can take a while and may still have completed."

TWO CLOCKS THAT WERE NEVER SET TO EACH OTHER. The glass gave a turn NINETY
SECONDS and aborted. Core is built for up to 24 rounds with the model, each
with its own 75-second allowance, plus the time the real devices take in
between — and that turn was turning the Family Room on, waiting for the TV to
confirm power, reading the Apple TV's app list, writing the schedule and
putting the room back off. Register 228 raised the round limit to 24 on
purpose, after measuring that one real room is about nine steps. Nobody moved
the ninety seconds with it.

"MAY STILL HAVE COMPLETED" WAS NOT A HEDGE. An abort stops the browser
listening; Core never hears it. The add-on log has that turn finishing — the
app launch and the automation write both landed. So each "keep going" started
a FRESH turn beside one still working, and the box ended the evening with TWO
6pm automations (automation.family_room_channels_at_6pm and …_2) from a job
Dave had been told had failed. And the last reply — "nothing's running from my
side" — was honest and wrong in effect: a turn was not a thing Assist could
look at, so it could not see its own work in flight.

DAVE'S RULING (15 Sep): a turn must not be a request that can be hung up on.

DRIVEN (the real module; the work faked so the clock is ours):
 1. a turn is started and answered at once — the caller does not wait for it
 2. ONE turn per person per session: asking again while one runs JOINS it
 3. it can be watched — the live steps are the runner's own trace, growing
 4. it finishes: the whole result is there to collect afterwards
 5. a turn that falls over says so in plain words, and stays readable
 6. it is somebody's: a job id is not an identity
 7. there is no cancel and no writer — Core cannot un-turn-on a television
 8. the route is a GET with the same door, and has no POST twin
"""
from __future__ import annotations

import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from proos import assistjobs  # noqa: E402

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


def waitfor(fn, secs=5.0):
    end = time.time() + secs
    while time.time() < end:
        if fn():
            return True
        time.sleep(0.02)
    return False


class FakeRunner:
    """Exactly the shape the job registry reads off the real ToolRunner: a
    `trace` list that is appended to as each tool is called."""
    def __init__(self):
        self.trace = []


# ── 1 · started, not waited on ──────────────────────────────────────────────
GATE = {"go": False}
RUNNER = FakeRunner()


def slow_work(hand):
    hand(RUNNER)                       # the turn hands over its runner at once
    RUNNER.trace.append({"tool": "rooms_overview", "kind": "read"})
    while not GATE["go"]:
        time.sleep(0.01)
    RUNNER.trace.append({"tool": "area_control", "kind": "act", "target": "family_room"})
    return {"reply": "Done — 6pm it is.", "trace": list(RUNNER.trace), "provider": "claude"}


t0 = time.time()
job = assistjobs.start("dave", "pro-1", "schedule channels at 6pm", slow_work)
check("starting a turn answers immediately", (time.time() - t0) < 1.0)
check("  …with its id and that it is running",
      (bool(job.get("job")), job.get("state")), (True, "running"))
check("  …and it is not a join — this one is new", job.get("joined"), False)

# ── 2 · ONE turn per person per session ─────────────────────────────────────
check("the first step is visible while the turn is still working",
      waitfor(lambda: len(assistjobs.view(job["job"])["steps"]) == 1))
again = assistjobs.start("dave", "pro-1", "keep going", slow_work)
check("asking again while it runs JOINS the turn already going",
      (again.get("job"), again.get("joined")), (job["job"], True))
check("  …so no second turn was started", again.get("state"), "running")
other = assistjobs.start("dave", "pro-2", "different screen", lambda hand: {"reply": "ok"})
check("  …but a different session is its own turn", other["job"] != job["job"])
someone = assistjobs.start("home", "gw-9", "is everything ok?", lambda hand: {"reply": "yes"})
check("  …and so is a different person's", someone["job"] != job["job"])

# ── 3 · it can be watched, live ─────────────────────────────────────────────
GATE["go"] = True
check("the turn finishes on its own",
      waitfor(lambda: assistjobs.view(job["job"])["state"] == "done"))
v = assistjobs.view(job["job"])
check("  …the steps that were watched are the steps it reports",
      [s["tool"] for s in v["steps"]], ["rooms_overview", "area_control"])
check("  …and how long it took is stated", v["elapsed"] >= 0)

# ── 4 · the whole result is there to collect ────────────────────────────────
check("the finished turn carries its whole result",
      (v["result"]["reply"], v["result"]["provider"]), ("Done — 6pm it is.", "claude"))
check("  …and the session's latest turn finds it again",
      assistjobs.latest("dave", "pro-1")["job"], job["job"])
check("  …nothing is running for that session any more",
      assistjobs.running_for("dave", "pro-1"), None)
fresh = assistjobs.start("dave", "pro-1", "now the bedroom", lambda hand: {"reply": "ok"})
check("  …so the next question is a NEW turn, not a join",
      (fresh["job"] != job["job"], fresh.get("joined")), (True, False))

# ── 5 · a turn that falls over ──────────────────────────────────────────────
def broken(hand):
    raise RuntimeError("the provider hung up at round 11")


bad = assistjobs.start("dave", "pro-err", "break", broken)
check("a turn that falls over reaches a state, not a hang",
      waitfor(lambda: assistjobs.view(bad["job"])["state"] == "error"))
bv = assistjobs.view(bad["job"])
check("  …and says so in plain words", bool(bv.get("error")))
check("  …never handing the person the raw failure",
      "RuntimeError" in str(bv.get("error")) or "round 11" in str(bv.get("error")), False)
check("  …and it is still readable afterwards, not swept away",
      assistjobs.latest("dave", "pro-err")["state"], "error")

# ── 6 · a job id is not an identity ─────────────────────────────────────────
check("somebody else cannot watch your turn",
      assistjobs.view(job["job"], user_id="home"), None)
check("  …and you can", assistjobs.view(job["job"], user_id="dave")["job"], job["job"])
check("  …an unknown id is nothing, not somebody else's turn",
      assistjobs.view("0000000000000000", user_id="dave"), None)

# ── 7 · a reading, not a door to change anything ────────────────────────────
for gone in ("cancel", "stop", "abort", "delete", "kill"):
    check("  the module has no %s" % gone, hasattr(assistjobs, gone), False)
SRC = open(os.path.join(ROOT, "proos", "assistjobs.py"), encoding="utf-8").read()
check("  …and nothing here writes to disk",
      ("open(" in SRC or "json.dump" in SRC), False)

# ── 8 · the route ───────────────────────────────────────────────────────────
SRV = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
i = SRV.index('if parts == ["assist", "job"]:')
route = SRV[i:SRV.index('if parts == ["assist", "history"]:', i)]
check("the route is served by the job registry",
      "_assistjobs.view(" in route and "_assistjobs.latest(" in route)
check("  …signed in, always", '"sign in required"' in route)
check("  …and it is your own — the user is passed as the door",
      'user_id=u.get("id")' in route)
check("  …it is a GET, with no POST twin",
      SRV.count('if parts == ["assist", "job"]:'), 1)
check("  …and an expired turn answers honestly rather than erroring",
      '"state": "unknown"' in route)

# the chat route still answers the old way for anything that does not ask
_c = SRV.index('if parts == ["assist", "chat"]:')
chat = SRV[_c:SRV.index('if parts == ["assist", "memory", "forget"]:', _c)]
check("a caller that does not ask for a job still gets the whole answer",
      'b.get("background")' in chat and "return self._send(200, _finish(_turn()))" in chat)
check("  …and both paths owe the same things — journal, room, provider",
      chat.count("_assist_journal_turn(uinfo, _res)"), 1)
check("  …the background path is the same turn, not a second kind of one",
      "_finish(_turn(on_runner=hand))" in chat)

# and the watching hook in assist.chat changes nothing for anyone else
A = open(os.path.join(ROOT, "proos", "assist.py"), encoding="utf-8").read()
check("assist.chat can hand out its runner", "on_runner=None" in A)
check("  …optionally — a caller passing nothing is untouched",
      "if on_runner is not None:" in A)
check("  …and watching can never break the work",
      A[A.index("if on_runner is not None:"):][:400].count("except Exception"), 1)

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
