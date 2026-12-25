"""Assist's CHECKING is evidence — every tool call is traced, and Core
stamps the turn into the service record itself.
Run: python3 tests/assist_trace_bench.py

STAGE 6 FAMILY, BUILD (16 Aug 2026). Dave, screenshot in hand: Assist
answered "the Bedroom is reporting all devices are healthy" — "but how
do I know it's checking?" Measured true three ways:
 1. only ACTS were recorded (runner.actions); a pure checking turn left
    no trace at all — the reply's evidence footer stayed empty exactly
    when the answer was ALL reads;
 2. the service-record row was POSTed by the Pro glass after the fact —
    the dashboard's Assist wrote nothing, and the record's existence
    depended on the client;
 3. the row carried raw tool ids and entity ids as its words.

THE RULE: the ONE dispatch (ToolRunner.run — both providers ride it)
traces EVERY call — reads and acts, successes and failures — and CORE
stamps the turn into the service journal at the route, attributed to
the verified caller. The glass renders; it no longer writes the record.

DRIVEN — the real ToolRunner.run and the real journal helper:
 1. a READ is traced (kind, tool, target) — checking is visible
 2. an ACT is traced as an act (told apart by the audit it wrote)
 3. a FAILING tool is traced with the failure — and still answers the
    model with the error, exactly as before
 4. an unknown tool answers the same error as before and traces nothing
 5. the turn lands in the service journal from CORE — one assist_turn
    row: attributed, reads and acts split, targets in DATA (the glass
    speaks names, register 118)
 6. a turn that used no tools journals NOTHING — silence is not dressed
    as work
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_atr_"))

from proos import assist as _assist                              # noqa: E402
import server as srv                                             # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


r = object.__new__(_assist.ToolRunner)
r.actions, r.trace = [], []
r.mcp, r._mcp_cache = None, None    # no mirror in this harness
r.t_fake_read = lambda args: {"rooms": 3}
r.t_fake_act = lambda args: (r.actions.append({"tool": "fake_act"})
                             or {"ok": True})
r.t_fake_boom = lambda args: (_ for _ in ()).throw(RuntimeError("wire down"))

# 1 · a read is traced
out = r.run("fake_read", {"area_id": "bedroom"})
check("a READ answers as before", out, {"rooms": 3})
check("  …and is TRACED — checking is visible",
      r.trace, [{"tool": "fake_read", "kind": "read", "target": "bedroom"}])

# 2 · an act is traced as an act ([-1:] guards: an EMPTY trace is the old
# defect — the bench must run red on it, not crash)
r.run("fake_act", {"entity_id": "media_player.bedroom_apple_tv"})
check("an ACT is traced as an act, target kept",
      r.trace[-1:], [{"tool": "fake_act", "kind": "act",
                      "target": "media_player.bedroom_apple_tv"}])

# 3 · a failure is traced AND still answered
out = r.run("fake_boom", {})
check("a failing tool still answers the model with the error",
      out, {"error": "wire down"})
last = r.trace[-1] if r.trace else {}
check("  …and the trace carries the failure",
      (last.get("tool"), last.get("error")), ("fake_boom", True))

# 4 · unknown tool: same words as before, no trace
n = len(r.trace)
out = r.run("no_such_tool", {})
check("an unknown tool answers the same error as before",
      out, {"error": "unknown tool no_such_tool"})
check("  …and traces nothing", len(r.trace), n)

# 5-6 · CORE stamps the turn
EMITTED = []


class FakeJournal:
    @staticmethod
    def emit(room, etype, data=None):
        EMITTED.append({"room": room, "type": etype, "data": dict(data or {})})


srv._journal_mod = FakeJournal
if not hasattr(srv, "_assist_journal_turn"):
    # The helper not existing IS the old defect (the glass wrote the
    # record) — run red, don't crash.
    srv._assist_journal_turn = lambda *a, **k: None
srv._assist_journal_turn({"name": "Dave"}, {"trace": [
    {"tool": "room_health", "kind": "read", "target": "bedroom"},
    {"tool": "get_states", "kind": "read"},
    {"tool": "device_recover", "kind": "act",
     "target": "media_player.bedroom_apple_tv"},
]})
row = EMITTED[0] if EMITTED else {"room": None, "type": None, "data": {}}
check("the turn lands in the service journal from CORE, attributed",
      (len(EMITTED), row["room"], row["type"], row["data"].get("by")),
      (1, "service", "assist_turn", "Dave"))
check("  …reads and acts split, targets in DATA for the glass to name",
      (row["data"].get("reads"), row["data"].get("acts")),
      ([{"tool": "room_health", "target": "bedroom"},
        {"tool": "get_states"}],
       [{"tool": "device_recover",
         "target": "media_player.bedroom_apple_tv"}]))

EMITTED.clear()
srv._assist_journal_turn({"name": "Dave"}, {"trace": []})
srv._assist_journal_turn({"name": "Dave"}, {"reply": "hi"})
check("a turn that used no tools journals NOTHING", EMITTED, [])

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
