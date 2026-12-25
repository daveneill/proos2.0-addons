# RETIRED 5 Oct 2026 (Dave: "replace it now"): the hand-typed grammar this pinned is gone;
# the platform recognises the sentence. Covered now by tests/fast_road_platform_bench.py.
"""THE DIRECT PATH — CERTAINTY OR NOTHING.
Run: python3 tests/assist_direct_path_bench.py

Register 486, 17 Sep 2026. Dave: "this needs to be like Josh.ai on steroids,
speed is crucial."

Josh is fast because the common commands never reach a language model. ProOS was
sending "kitchen off" on a round trip to a model carrying ~130 tool schemas to
discover that it meant the kitchen, and off. proos/direct.py is the grammar that
stops that: it resolves a sentence to ONE OF ASSIST'S OWN TOOLS, and the same
ToolRunner runs it — so the audit, the journal, the verification, the tier gate
and the room choreography are the ones that were always there.

A FAST PATH WAS DELIBERATELY RETIRED ON 6 AUGUST (A3, Dave: "retire it fully").
That was right and this does not reverse it. What was retired was scenario code
that ANSWERED, inside assist.py, drifting from the tools, needing a patch per
phrase. This module only POINTS. The difference is pinned in
assist_fastpath_retired_bench.py, which was re-pinned with cause in this build.

THE HALF OF THIS BENCH THAT MATTERS IS THE SECOND HALF. A fast wrong answer is
worse than a slow right one, in a product that turns things off in people's
houses. So the "must never match" table is longer than the "must match" table
and it carries the cases that would actually hurt: a room name hiding inside
another word, a scene name with a word stuck on the end, two instructions in one
breath, a question, a number out of range.

PINNED:
 1. the commands that must be instant, and the exact tool + arguments each one
    resolves to — not merely that "something matched"
 2. politeness and wake words never change an instruction
 3. the room is named, or it is the room the person is standing in
 4. ANYTHING NOT CERTAIN RETURNS None, silently, and the model answers
 5. the module cannot control anything — no client, no service call, no HTTP
 6. a room name is matched on word boundaries, never inside another word
 7. a scene is its exact name and nothing near it
 8. the scene list is read LAZILY — a room command never pays for it
 9. a failed read is a miss, never a crash and never a wrong action
10. through chat(): a hit runs the real tool and never calls the model; a tool
    that fails is said plainly and the model is NOT run over the top of it
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_direct_")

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


HAVE = hasattr(A, "_direct") and hasattr(getattr(A, "_direct", None), "resolve")
check("there is a direct path at all", HAVE)
if not HAVE:                       # the OLD file: fail every check, never crash
    class _Stub:
        @staticmethod
        def resolve(*a, **k):
            return None
    A._direct = _Stub()
D = A._direct

ROOMS = [("kitchen", "Kitchen"), ("office", "Office"), ("family_room", "Family Room"),
         ("study", "Study"), ("bedroom", "Bedroom"), ("den", "Den")]
SCENES = [("Movie", "scene.movie"), ("Good Night", "scene.good_night")]
WHERE = {"area_id": "office", "area_name": "Office"}


def R(t, where=WHERE, rooms=ROOMS, scenes=SCENES):
    return D.resolve(t, where, rooms, scenes)


# ── 1 · WHAT MUST BE INSTANT, AND EXACTLY WHAT IT DOES ───────────────────────
# The tool AND its arguments, because "it matched something" is not a check.
MUST = [
    ("turn the kitchen off", "room_off", {"area_id": "kitchen"}),
    ("kitchen off", "room_off", {"area_id": "kitchen"}),
    ("turn off the kitchen", "room_off", {"area_id": "kitchen"}),
    ("kitchen on", "room_on", {"area_id": "kitchen"}),
    ("lights off in the kitchen", "area_control",
     {"area_id": "kitchen", "domain": "light", "action": "turn_off"}),
    ("kitchen lights off", "area_control",
     {"area_id": "kitchen", "domain": "light", "action": "turn_off"}),
    ("bedroom lights on", "area_control",
     {"area_id": "bedroom", "domain": "light", "action": "turn_on"}),
    ("turn the office down", "room_volume", {"area_id": "office", "action": "down"}),
    ("office volume up", "room_volume", {"area_id": "office", "action": "up"}),
    ("mute the kitchen", "room_volume", {"area_id": "kitchen", "action": "mute"}),
    ("unmute the office", "room_volume", {"area_id": "office", "action": "unmute"}),
    ("set the volume to 30 in the study", "room_volume",
     {"area_id": "study", "action": "set", "level": 30}),
    ("study volume 30", "room_volume", {"area_id": "study", "action": "set", "level": 30}),
    ("pause the office", "room_media", {"area_id": "office", "action": "pause"}),
    ("next in the study", "room_media", {"area_id": "study", "action": "next"}),
    ("movie", "scene_apply", {"scene_entity_id": "scene.movie"}),
    ("run good night", "scene_apply", {"scene_entity_id": "scene.good_night"}),
]
for text, tool, args in MUST:
    got = R(text)
    check("instant: %-36s" % ('"' + text + '"'),
          (got or {}).get("tool") and ((got or {}).get("tool"), (got or {}).get("args")),
          (tool, args))

# Every hit says something, and it names the room or the scene rather than
# saying "done" into the air.
for text, _t, _a in MUST:
    got = R(text) or {}
    check("  …and it says so: %-28s" % ('"' + text + '"'),
          bool(str(got.get("say") or "").strip()) and str(got.get("say")).endswith("."))

# ── 2 · POLITENESS IS NOT AN INSTRUCTION ─────────────────────────────────────
# "can you turn the office down" taking the slow road while "turn the office
# down" takes the fast one is the kind of inconsistency that reads as broken.
for lead in ("can you ", "could you ", "please ", "hey proos ", "proos ",
             "would you please ", "just "):
    check("politeness stripped: %r" % (lead + "turn the kitchen off"),
          (R(lead + "turn the kitchen off") or {}).get("tool"), "room_off")
for tail in (" please", " thanks", " thank you", " for me", " now"):
    check("courtesy stripped: %r" % ("turn the kitchen off" + tail),
          (R("turn the kitchen off" + tail) or {}).get("tool"), "room_off")
check("a degree on a step change is still that step change",
      (R("turn the office down a bit") or {}).get("args"),
      {"area_id": "office", "action": "down"})

# ── 3 · THE ROOM IS NAMED, OR IT IS THE ONE THEY ARE IN ──────────────────────
check("no room named -> the room the person is standing in",
      (R("turn it down") or {}).get("args"), {"area_id": "office", "action": "down"})
check("  …and with no room and nowhere to stand, the model has it",
      R("turn it down", where=None), None)
check("a named room beats the room they are standing in",
      (R("turn the kitchen off") or {}).get("args"), {"area_id": "kitchen"})
check("a room that is not COMMISSIONED is not a room",
      R("turn the garage off"), None)

# ── 4 · THE HALF THAT MATTERS: WHAT MUST NEVER MATCH ─────────────────────────
NEVER = [
    # questions are what Assist is for
    ("what is playing in the office", "a question"),
    ("is the kitchen off", "a question without a question mark"),
    ("how loud is the office", "a question"),
    ("why is the family room amplifier offline", "a question"),
    # two instructions are a judgement, not a command
    ("turn the office down and mute the kitchen", "two instructions"),
    ("turn the kitchen off, then the study", "two instructions, comma"),
    ("turn the office down then up", "two instructions, then"),
    # music needs a search first — that is a judgement
    ("play abc in the study", "music needs a lookup"),
    ("play some jazz in the office", "music needs a lookup"),
    # THE DANGEROUS ONES
    ("turn the garden lights off", "a room name hiding inside another word"),
    ("movie time", "a word stuck on the end of a scene name"),
    ("goodnight", "not the scene's name"),
    ("set the volume to 300 in the study", "a number out of range"),
    ("turn everything off in the house", "the whole house is not one tool"),
    ("office", "a room name is not an instruction"),
    ("turn the heating on", "a thing the grammar does not own"),
    ("turn the tv on in the office", "a thing the grammar does not own"),
    ("make the office warmer", "a thing the grammar does not own"),
]
for text, why in NEVER:
    check("NEVER (%s): %r" % (why, text), R(text), None)

# The one that would have been a call-out. A room called Den must not be found
# inside "garden", and this is pinned on its own because a substring match is
# the easiest mistake in the file to make.
check("a room name matches on word boundaries only",
      R("turn the garden off"), None)
check("  …but the room itself still works", (R("turn the den off") or {}).get("args"),
      {"area_id": "den"})

# ── 5 · IT CANNOT DO ANYTHING. IT CAN ONLY POINT. ────────────────────────────
import inspect                                                   # noqa: E402
SRC = inspect.getsource(D) if HAVE else ""
check("the module calls no service", "call_service" not in SRC)
check("  …holds no client", "self.client" not in SRC and "client." not in SRC)
check("  …and makes no request of anything", "urllib" not in SRC
      and "requests." not in SRC and "_req(" not in SRC)
check("every tool it can name is a real Assist tool",
      set(h["tool"] for h in (R(t) for t, _, _ in MUST) if h)
      <= set(t["name"] for t in A.TOOLS))

# ── 6 · THE SCENE LIST IS READ LAZILY, AND A FAILED READ IS A MISS ───────────
# A room command that pays for a full state read is not a fast command.
CALLS = [0]


def lazy():
    CALLS[0] += 1
    return SCENES


for t in ("turn the kitchen off", "office volume up", "pause", "bedroom lights on"):
    R(t, scenes=lazy)
check("four room commands read the scene list ZERO times", CALLS[0], 0)
check("  …a scene command reads it once",
      (R("movie", scenes=lazy) or {}).get("tool") == "scene_apply" and CALLS[0] == 1)


def boom():
    raise RuntimeError("the home could not be read")


check("a scene list that cannot be read is a MISS, not a crash",
      R("movie", scenes=boom), None)
check("  …and no rooms at all is a miss, not a crash",
      R("turn the kitchen off", rooms=()), None)
check("  …empty text is a miss", R(""), None)
check("  …and so is nothing at all", R(None), None)

# ── 7 · THROUGH chat(): THE REAL TOOL RUNS, AND THE MODEL DOES NOT ───────────
A.load_config = lambda: {"provider": "claude", "api_key": "k", "model": "m"}


class _P:
    def load(self):
        return {"areas": {"kitchen": {"display": "x"}, "office": {"display": "y"}}}


class _C:
    def area_registry(self):
        return [{"area_id": "kitchen", "name": "Kitchen"},
                {"area_id": "office", "name": "Office"}]

    def entity_registry(self):
        return []

    def device_registry(self):
        return []

    def snapshot(self, x):
        return {}

    def _req(self, *a, **k):
        return []


RAN, MODEL = [], [0]


def _fake_run(self, name, args):
    RAN.append((name, args))
    if args.get("area_id") == "office" and name == "room_volume":
        return {"error": "the Office has no volume endpoint committed"}
    return {"ok": True}


# RE-PINNED WITH CAUSE, REGISTER 487, AND THE GATE WAS RIGHT TO STOP THE BUILD.
# The provider round is READ AS IT ARRIVES now (_http_stream_claude), so a bench
# that replaced _http_json no longer replaced anything -- it reached the real
# network and came back 401 Unauthorized. That failure was the truth: the thing
# under test had moved. The fake goes on the streaming reader, whose signature
# carries one extra argument (on_text, the hook that starts the home's voice on
# the first sentence), and the RETURN SHAPE IS IDENTICAL -- which is the point
# of register 487's design and is worth a bench of its own.
def _fake_http(*a, **k):
    MODEL[0] += 1
    return {"content": [{"type": "text", "text": "(model)"}],
            "stop_reason": "end_turn", "usage": {}}


A.ToolRunner.run = _fake_run
A._http_json = _fake_http
if hasattr(A, "_http_stream_claude"):
    A._http_stream_claude = _fake_http
A._room_contents = lambda *a, **k: None
# The OLD file has no cache to clear. A bench that CRASHES against the previous
# build proves nothing — it has to fail, check by check.
if hasattr(A, "_direct_cache"):
    A._direct_cache["rooms"] = (0.0, None)
    A._direct_cache["scenes"] = (0.0, None)
U = {"id": "u", "is_owner": True}

RAN.clear(); MODEL[0] = 0
r1 = A.chat(_C(), None, _P(), U, "turn the kitchen off", where=WHERE)
check("a command runs the REAL tool", RAN, [("room_off", {"area_id": "kitchen"})])
check("  …and never calls the model", MODEL[0], 0)
# RE-PINNED WITH CAUSE, REGISTER 512: the phrasebook gained a second form per
# verb, so the home no longer says one fixed string forever -- Dave: "short and
# varied... BETTER than Josh." Both forms are written out here, so a sentence
# outside the set still fails; what is no longer pinned is the sameness.
check("  …says what it did",
      r1.get("reply") in {"Kitchen, off.", "Kitchen is off."})
check("  …and is marked as the direct path, not as a provider's work",
      r1.get("provider"), "direct")
check("  …with no rounds on the clock", (r1.get("timing") or {}).get("rounds"), 0)

# THE ONE THAT KEEPS IT HONEST. The tool may already have moved something, so
# handing the turn to the model afterwards could do it TWICE — and in a house,
# twice is a defect you can hear.
RAN.clear(); MODEL[0] = 0
r2 = A.chat(_C(), None, _P(), U, "office volume up", where=WHERE)
check("a tool that FAILS is said plainly", str(r2.get("reply")).startswith("I couldn't do that"))
check("  …the reason is carried, not swallowed", "volume endpoint" in str(r2.get("reply")))
check("  …the model is NOT run over the top of it", MODEL[0], 0)
check("  …and the tool ran exactly once", len(RAN), 1)

RAN.clear(); MODEL[0] = 0
r3 = A.chat(_C(), None, _P(), U, "what is playing in the kitchen", where=WHERE)
check("a question still goes to the model, untouched", MODEL[0], 1)
check("  …and runs no tool on the way", RAN, [])
check("  …and is still the provider's answer", r3.get("provider"), "claude")

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
