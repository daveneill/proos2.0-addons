"""READS RUN TOGETHER. ANYTHING THAT ACTS RUNS IN ORDER.
Run: python3 tests/assist_reads_run_together_bench.py

Register 490, 17 Sep 2026. Stage 5 of the plan of 17 Sep.

When a round asked for several things at once, Core ran them one after another.
Three reads of 300ms each were 900ms of a turn for no reason.

THE ORDER AN ACT HAPPENS IN IS PART OF THE INSTRUCTION. "Turn the amplifier on,
then select the input" is not the same instruction backwards. So the rule is not
"run acts in parallel carefully" — it is that ONE act in the round puts the
WHOLE round back in order, exactly as it always was.

THE HALF OF THIS BENCH THAT MATTERS is the derivation. _READ_TOOLS is written
down in assist.py rather than worked out at runtime, because a tool wrongly
believed to be a read would be run beside another one. So this bench walks every
handler, and everything each one calls on self, looking for the writing verbs —
_audit, call_service, ws_call, a POST/DELETE/PUT, a save, a file write — and
FAILS IF THE WRITTEN LIST AND THAT ANALYSIS EVER DISAGREE. Adding a write to one
of these tools reds the gate rather than quietly making it unsafe.

PINNED:
 1. the written list matches what the code actually does, tool by tool, walked
    transitively — a helper that writes makes its caller a writer
 2. and a handler this bench cannot see into counts as a writer, not a reader
 3. several reads run together
 4. ONE act and the whole round is in order again
 5. the results always come back in the order they were asked for
 6. a reader that throws does not take the round with it
 7. one call is not parallelised, and neither is none
 8. the record of what happened is written under a lock, because reads now run
    on more than one thread
"""
import inspect
import os
import re
import sys
import tempfile
import time

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_par_")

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


HAVE = hasattr(A, "_READ_TOOLS") and hasattr(A, "_run_calls")
check("reads can run together at all", HAVE)
if not HAVE:                       # the OLD file: fail every check, never crash
    A._READ_TOOLS = frozenset()
    A._run_calls = lambda runner, calls: [
        runner.run(c.get("name"), c.get("input") or {}) for c in calls]

# ── 1 · THE DERIVATION. THIS IS THE ONE THAT MATTERS. ────────────────────────
# The writing verbs. _audit is the one that decides it at runtime (the runner
# calls a tool an "act" when the side-effect audit grew), and the rest are the
# ways a tool reaches the home or the disk.
HINTS = ("_audit(", "call_service", "ws_call", '_req("POST', "_req('POST",
         '_req("DELETE', "_req('DELETE", '_req("PUT', "_req('PUT",
         "save(", ".write(", "os.replace")


def _src(name):
    fn = getattr(A.ToolRunner, name, None)
    try:
        return inspect.getsource(fn)
    except Exception:                                            # noqa: BLE001
        return ""


def writes(name, seen=None):
    """Does this method, or anything it calls on self, write? A method this
    cannot see into counts as a writer -- unproven is not proven safe."""
    seen = seen or set()
    if name in seen:
        return False
    seen.add(name)
    src = _src(name)
    if not src:
        return True
    if any(h in src for h in HINTS):
        return True
    for h in set(re.findall(r"self\.(_?[a-z][a-z0-9_]*)\(", src)):
        if h != name and hasattr(A.ToolRunner, h) and writes(h, seen):
            return True
    return False


derived = {t["name"] for t in A.TOOLS if not writes("t_" + t["name"])}
written = set(A._READ_TOOLS)
check("every tool called a read really only looks",
      sorted(written - derived), [])
check("  …and no tool that only looks was left out",
      sorted(derived - written), [])
check("  …so the list and the code agree, tool for tool", written, derived)
check("the list is not empty, or this build does nothing", len(written) > 10)

# Named individually, so a later build that makes one of these write has to
# come here and change its name as well as the code.
for t in ("home_status", "room_status", "rooms_overview", "device_liveness",
          "health_incidents", "get_states", "weather", "verify", "scenes_list",
          "memory_get", "locks_status", "cameras_status", "security_status"):
    check("a read: %s" % t, t in written)
# And the ones that must NEVER be in it.
for t in ("room_off", "room_on", "room_volume", "room_media", "area_control",
          "device_control", "scene_apply", "scene_create", "lock_control",
          "security_arm", "music_play", "app_launch", "automation_create",
          "device_recover", "memory_set", "knowledge_write", "incident_fix"):
    check("NEVER a read: %s" % t, t not in written)


# ── 2 · DRIVEN ──────────────────────────────────────────────────────────────
class Rig:
    def __init__(self, delay=0.25, boom=()):
        self.trace, self.actions, self.order = [], [], []
        self.delay, self.boom = delay, set(boom)

    def run(self, name, args):
        time.sleep(self.delay)
        self.order.append(name)
        if name in self.boom:
            raise RuntimeError("that reader fell over")
        return {"ok": name}


def calls(*names):
    return [{"name": n, "input": {}, "id": "c%d" % i} for i, n in enumerate(names)]


r = Rig()
t0 = time.time()
out = A._run_calls(r, calls("home_status", "room_status", "device_liveness"))
took = time.time() - t0
check("three reads run together", took < 0.6)
check("  …and all three really ran", sorted(r.order),
      ["device_liveness", "home_status", "room_status"])
check("  …with their results in the order they were ASKED for",
      [o["ok"] for o in out], ["home_status", "room_status", "device_liveness"])

# THE ONE THAT KEEPS IT SAFE. "Turn the amplifier on, then select the input" is
# not the same instruction backwards.
r = Rig()
t0 = time.time()
out = A._run_calls(r, calls("home_status", "room_off", "device_liveness"))
took = time.time() - t0
check("ONE ACT puts the whole round back in order", took >= 0.7)
check("  …in exactly the order it was asked for",
      r.order, ["home_status", "room_off", "device_liveness"])
check("  …and the results still line up with the calls",
      [o["ok"] for o in out], ["home_status", "room_off", "device_liveness"])

r = Rig()
A._run_calls(r, calls("room_on", "room_volume"))
check("two acts run one after the other", r.order, ["room_on", "room_volume"])

r = Rig()
t0 = time.time()
A._run_calls(r, calls("home_status"))
check("one call is not worth a thread", (time.time() - t0) < 0.6)
check("no calls at all is no work", A._run_calls(Rig(), []), [])

# ── 3 · A READER THAT FALLS OVER DOES NOT TAKE THE ROUND WITH IT ────────────
# The OLD file has no _run_calls to catch it, so the throw escapes. A bench
# that CRASHES against the previous build proves nothing -- it has to fail.
try:
    out = A._run_calls(Rig(boom=("room_status",)),
                       calls("home_status", "room_status", "weather"))
except Exception:                                                # noqa: BLE001
    out = [{}, {}, {}]
check("a reader that throws is reported as an error", "error" in (out[1] or {}))
check("  …and the others still answered",
      [out[0].get("ok"), out[2].get("ok")], ["home_status", "weather"])

# ── 4 · THE RECORD IS WRITTEN UNDER A LOCK ──────────────────────────────────
# list.append is atomic in CPython today. The record of what a home did is not
# something to rest on that.
SRC = open(os.path.join(HERE, "..", "proos", "assist.py"), encoding="utf-8").read()
check("the trace is written under a lock", "with _TRACE_LOCK:" in SRC)
check("  …and the lock exists", "_TRACE_LOCK = threading.Lock()" in SRC)

# ── 5 · AND THE LOOP USES IT ────────────────────────────────────────────────
BODY = SRC[SRC.index("def _chat_claude("):SRC.index("_OPENAI_RESPONSES")]
check("the tool loop runs a round through it", "_run_calls(runner, calls)" in BODY)
check("  …and no longer runs them one at a time itself",
      "for b in calls:\n            out = runner.run(" in BODY, False)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
