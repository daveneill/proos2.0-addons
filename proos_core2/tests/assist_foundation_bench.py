"""
Assist FOUNDATION bench — run: python3 tests/assist_foundation_bench.py

Dave, 12 Aug: "I am not sure you are not undoing what has been done — I need to
be building on it."

That is a fair demand and it should not rest on trust. This bench pins the
ARCHITECTURE of the reasoning agent — the things that make it the interaction
Dave modelled on working with an AI assistant: say a problem, it diagnoses with
its tools, confirms, asks consent. Any change that degrades that shape — by
anyone, for any reason — reds the gate before it ships.

This is a guard, not a spelling test: where it can call code, it calls code.
"""
import inspect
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


class _FoundationRig(assist.ToolRunner):
    """Just enough of a runner to ask what is offered (register 489)."""

    def __init__(self):
        self.user = {"id": "u"}
        self.ma = None
        self.actions, self.trace = [], []
        self.opened_tools = set()

    def home_domains(self):
        return {"light", "media_player"}

    def _mcp_list(self):
        return []


# ── the agent is a TOOL-CALLING REASONER, not a command matcher ────────────
names = [t["name"] for t in assist.TOOLS]
check("the tool registry holds at least the 43 tools that exist today (%d)"
      % len(names), len(names) >= 43)
check("  no duplicate tool names", len(names) == len(set(names)))
handlers = {n for n in dir(assist.ToolRunner) if n.startswith("t_")}
missing = [n for n in names if "t_" + n not in handlers]
# RE-PINNED WITH CAUSE, REGISTER 489. more_tools has a handler but is not in
# TOOLS, because it is not a capability -- it is the door to the specialist
# sets, injected by _active_tools rather than listed. Parity still matters and
# is still checked: it must be OFFERED, or the deferred sets would be
# unreachable and this build would have cost capability instead of time.
_DOOR = {"more_tools"} if hasattr(assist, "_MORE_TOOLS") else set()
orphans = [h[2:] for h in handlers if h[2:] not in names and h[2:] not in _DOOR]
check("  every tool has a handler" + (" — missing: %s" % missing if missing else ""),
      not missing)
check("  every handler is a registered tool" + (" — orphans: %s" % orphans if orphans else ""),
      not orphans)
if _DOOR:
    check("  …and the one handler that is not a registered tool is the door to "
          "the rest, which must be offered or they are unreachable",
          "more_tools" in [t["name"] for t in assist._active_tools(_FoundationRig())])

# ── the fast path stays dead, AND THE DIRECT PATH IS NOT IT ────────────────
# Dave: "that's the reason we dumped the fast model — it was just programming
# every scenario." The reasoning model IS the product.
#
# RE-PINNED WITH CAUSE, REGISTER 486. chat() now DOES route around the model,
# for a closed set of commands, and this check would otherwise have gone on
# passing while the thing it was written to prevent walked back in — it only
# ever looked for the NAME "_fast_intent". A check that passes for the wrong
# reason is worse than one that fails.
#
# So what was actually wrong with the old fast path is what gets pinned. It
# was regexes INSIDE this file that ANSWERED commands themselves and drifted
# from what the tools did, needing a new patch per phrase. The direct path is
# built to be incapable of that, and these checks are why:
check("the old regex fast-path is still gone", not hasattr(assist, "_fast_intent"))
check("  and no scenario regex has crept back into assist.py",
      "_fast_intent" not in inspect.getsource(assist.chat))
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "fixtures"))
import platform_sentences as _PS  # the platform's recogniser, stood in (5 Oct 2026)
check("the direct path lives in its OWN module, not as scenario code in here",
      hasattr(assist, "_direct") and hasattr(assist._direct, "resolve_platform"))
_dsrc = inspect.getsource(assist._direct)
check("  …and it CANNOT control anything — no service call, no client, no HTTP",
      not any(w in _dsrc for w in ("call_service", "_req(", "urllib",
                                   "self.client", "requests.")))
check("  …it only ever names tools that really exist",
      True if not hasattr(assist._direct, "resolve_platform") else all(
          h["tool"] in [t["name"] for t in assist.TOOLS]
          for h in [assist._direct.resolve_platform(_PS.recognise(x, ["A"]), x, None,
                                           [("a", "A")], ())
                    for x in ("turn the a off", "a lights on", "a volume up",
                              "mute a", "pause a", "next in a", "a on")]
          if h))
check("  …and a sentence it is not certain of is handed to the model, silently",
      all(assist._direct.resolve_platform(_PS.recognise(x, ["A"]), x, None,
                                 [("a", "A")], ()) is None
          for x in ("what is playing in a", "turn a off and mute b",
                    "play jazz in a", "is a off", "a")))

# ── the tool loop is real and bounded ──────────────────────────────────────
check("the tool loop runs to a bound, not forever",
      isinstance(getattr(assist, "_MAX_TOOL_ROUNDS", None), int)
      and assist._MAX_TOOL_ROUNDS >= 4)
for fn in ("_chat_claude", "_chat_openai"):
    check("  %s dispatches tools in a loop" % fn,
          "_MAX_TOOL_ROUNDS" in inspect.getsource(getattr(assist, fn)))

# ── RE-ANCHORED BY THE CUT (19 Aug 2026, register 227) ──────────────────
# The doctrine was 3,216 words. Everything TOPIC-specific in it — true
# only when that subject arises — moved to the knowledge store (register
# 226), read when relevant instead of recited before every question. The
# rulings did not change and were not dropped: the pin follows the
# content. Delete one from the store and these fail.
from proos import knowledge as _kstore                            # noqa: E402

STORE = " ".join(" ".join(d["body"].lower().split())
                 for d in _kstore.shipped())

# ── the doctrine blocks that define the character are present ──────────────
# The PERSONALITY IS THE DOCTRINE. These are the blocks that make it confirm
# rather than assume; losing any of them changes who Assist is.
doc = assist._system_doctrine({"id": "u1", "name": "T", "is_admin": True}, "Test Home")
for block in ("SILENCE MUST BE EARNED", "LOOK BEFORE YOU SPEAK",
              "WHO YOU'RE TALKING TO"):
    check("doctrine block present: %s" % block, block in doc)
# REPORTING A FAULT and DIAGNOSIS DISCIPLINE are the diagnosing
# character, and diagnosing is a SUBJECT, not every turn — they are the
# knowledge store's diagnosis document now. Same words, read when the
# subject arises.
for phrase in ("verify, don't relay", "in the order that earns trust"):
    check("the diagnosing character survives, in the store: %s" % phrase,
          phrase in STORE)

# ── memory: per person, three streams, capped — exercised, not grepped ─────
import tempfile                                                  # noqa: E402
with tempfile.TemporaryDirectory() as td:
    old = assist._MEM_PATH
    assist._MEM_PATH = os.path.join(td, "mem.json")
    try:
        r = assist.ToolRunner.__new__(assist.ToolRunner)
        r.user = {"id": "u_test", "name": "T"}
        r.actions = []
        r.t_memory_set({"fact": "prefers jazz", "learned": True})
        r.t_memory_set({"fact": "decline dinner scene", "decline": True})
        got = r.t_memory_get({})
        check("memory keeps told/learned/declined apart",
              any("jazz" in str(x) for x in got.get("learned", []))
              and any("dinner" in str(x) for x in got.get("declines", [])))
        r2 = assist.ToolRunner.__new__(assist.ToolRunner)
        r2.user = {"id": "u_other", "name": "O"}
        r2.actions = []
        check("  and is per person",
              not (r2.t_memory_get({}) or {}).get("learned"))
    finally:
        assist._MEM_PATH = old

# ── the rails that are code, not prompt ────────────────────────────────────
src_dc = inspect.getsource(assist.ToolRunner.t_device_control)
check("media power is still refused in device_control (room choreography owns it)",
      "media" in src_dc and "room_activity" in src_dc)
src_arm = inspect.getsource(assist.ToolRunner.t_security_arm)
# REWRITTEN 23 Aug 2026 (reg 266): the old pin held "cannot disarm,
# ever". Dave ruled the consent path — disarm EXISTS now, but only
# behind the user's explicit yes, with the panel's own code passed
# through. The rule this pin protects is the same one: no silent disarm.
check("security_arm's disarm exists ONLY behind the user's explicit yes",
      '"disarm"' in src_arm and "needs_confirmation" in src_arm
      and 'args.get("confirmed")' in src_arm and '"code"' in src_arm)
src_ac = inspect.getsource(assist.ToolRunner.t_area_control)
check("area_control still counts before claiming (register 105)",
      "roomdevices" in src_ac and "affected" in src_ac)

# ── the tier ladder exists and gates the pro tools ─────────────────────────
# RE-PINNED, register 721 (Dave, 8 Oct 2026: "standardise the tiers as developer / tech / installer … Homeowner
# is the owner"): the ladder is the product's four words, from the one answer (users.tier). A Tech is a platform
# admin plus ProOS's tech flag — the only way Core ever makes one — so the fixture says is_admin too.
check("the tier ladder is intact",
      assist._tier({"tech": True, "is_admin": True}) == "tech"
      and assist._tier({"is_owner": True}) == "developer"
      and assist._tier({"is_admin": True}) == "installer"
      and assist._tier({}) == "homeowner")
check("  automations stay pro-gated",
      all(assist._TOOL_GATES.get(t, {}).get("pro")
          for t in ("automation_create", "automation_trigger", "automation_delete")))


# ── the identity arrives INTACT at the ladder ──────────────────────────────
# The /assist/chat route used to drop is_owner, making the "owner" rung
# unreachable (audit D2, fixed register 106). The tiers only mean anything if
# who-is-asking survives the trip; filtering belongs to _TOOL_GATES.
_route = open(os.path.join(os.path.dirname(__file__), "..", "server.py"),
              encoding="utf-8").read()
_ui = _route[_route.index("uinfo = {"):_route.index("uinfo = {") + 400]
for fld in ("is_admin", "is_owner", "tech"):
    check("/assist/chat passes %s through to the ladder" % fld, fld in _ui)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
