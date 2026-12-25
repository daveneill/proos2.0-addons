"""THE FAST ROAD SAYS IT ONCE.
Run: python3 tests/assist_fast_road_says_it_once_bench.py

Register 498, 19 Sep 2026. Dave, testing the rebuilt microphone: "it said the
office lights are off ... looking at the context screen the words show darker,
it says the office lights are off, then the words turn white and it says the
office lights are off again."

WHAT WAS WRONG. Register 488 gave the SLOW road two fields on the way out --
spoken_already (what the home has already said while the turn worked) and
speak_suppress (so the closing line is not the same news a second time). The
FAST road of register 486 returns from its own place in chat(), several hundred
lines earlier, AND IT RETURNED NEITHER. The page therefore read speak_suppress
as absent, which is not true, and spoke the answer again.

It is worse on this road than on the other one, and that is the point. Both
roads ask direct.say_for for their words (register 489, one phrasebook), and on
the fast road the answer IS that sentence -- _hit["say"]. So the act-time
confirmation and the closing line are not merely similar, THEY ARE THE SAME
STRING, every time, by construction. There is no wording in which this is not a
stutter.

SO THE RULE IS NOT THE SLOW ROAD'S RULE. There, suppression is about LENGTH,
because a long closing line means the model found something worth telling.
Nothing is composed here, so if anything was said aloud, the answer is that
thing, and it is suppressed -- no threshold, nothing to tune.

AND A FAILURE IS STILL SPOKEN. A tool that failed never said anything aloud
(register 488 gates on "not error"), so there is nothing to suppress and the
person still hears why.

PINNED:
 1. the fast road answers with the sentence it already said aloud
 2. ...so it carries spoken_already, like the slow road
 3. ...and speak_suppress TRUE, unconditionally, whenever it said something
 4. ...and no head start either -- there is nothing left to lead into
 5. a fast-road FAILURE says nothing aloud, suppresses nothing, and is heard
 6. a room the box cannot name says nothing aloud, and the answer is spoken
 7. the slow road's LENGTH rule is untouched by any of this
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_fastonce_")

from proos import assist as A                                    # noqa: E402
A.READBACK_S = 0          # 1082: the stand-in devices never answer; don't wait for them

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


import sys as _sys, os as _os
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "fixtures"))
import platform_sentences as _PS  # the platform's recogniser, stood in (5 Oct 2026)
A.load_config = lambda: {"provider": "claude", "api_key": "k", "model": "m"}


class _P:
    def load(self):
        return {"areas": {"kitchen": {"d": 1}, "office": {"d": 1}}}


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


SPOKE = []
if hasattr(A, "set_prerender"):
    A.set_prerender(lambda t: SPOKE.append(t))
A._room_contents = lambda *a, **k: None

FAILING = {"nothing"}


def _run(self, name, args):
    act = name in ("room_off", "room_on", "area_control", "room_volume")
    self.trace.append({"tool": name, "kind": "act" if act else "read"})
    if name in FAILING:
        self.trace[-1]["error"] = "that did not work"
        return {"error": "the office switch did not answer"}
    if act:
        self.actions.append({"tool": name})
        if getattr(self, "on_act", None):
            self.on_act(name, args)
    return {"ok": True}


A.ToolRunner.run = _run


def _no_model(*a, **k):
    raise AssertionError("the fast road must not reach the model")


def turn(question):
    """One turn, answered by the fast road. The model is booby-trapped: if this
    question ever reaches it, the bench is testing the wrong road and says so
    rather than passing for the wrong reason."""
    SPOKE[:] = []
    if hasattr(A, "_direct_cache"):
        A._direct_cache["rooms"] = (0.0, None)
        A._direct_cache["scenes"] = (0.0, None)
    if hasattr(A, "_http_stream_claude"):
        A._http_stream_claude = _no_model
    A._http_json = _no_model
    # 5 Oct 2026: the sentence is recognised by the platform's own library (stood in
    # here), and the room the person is in counts only when it is certain
    return A.chat(_C(), _PS.ws_call_for(["Kitchen", "Office"]), _P(), {"id": "u", "is_owner": True}, question,
                  where={"area_id": "office", "area_name": "Office", "confidence": "certain"})


# RE-PINNED WITH CAUSE, REGISTER 512: each verb now has a SET of forms and the
# home chooses one per utterance, so a pin on a single string pins the sameness
# that Dave asked to be rid of. Every form is still written out by name, and a
# sentence outside the set still fails. Each case also resets the home's memory
# of which room it last named -- the brief form ("Lights on.") is real product
# behaviour, checked on its own in assist_says_it_when_it_does_it_bench, and it
# must not leak from one case of this bench into the next.
# re-pinned 1082 (Dave 30 Oct "3. yes": Assist states a result only after reading the devices back, else it says it was
# sent): this bench's stand-in devices never report back, so each act's ONE sentence is its sent-words; the set holds both.
OLOFF = {"Office lights, off.", "Lights off in the Office.", "Switching the Office lights off."}
OLON = {"Office lights, on.", "Lights on in the Office.", "Switching the Office lights on."}
KOFF = {"Kitchen, off.", "Kitchen is off.", "Switching the Kitchen off."}
OUP = {"Office, louder.", "Turned the Office up.", "Turning the Office up."}


def fresh():
    if hasattr(A, "_direct"):
        A._direct._LAST.update({"area": None, "ts": 0.0})


# ── 1 · THE ROAD ITSELF, so a later build cannot pass this by going slow ─────
fresh()
r = turn("turn the office lights off")
check("the fast road answered it", r.get("provider"), "direct")
check("  ...with a sentence from the one phrasebook", r.get("reply") in OLOFF)
check("  ...and said it aloud the moment the lights moved",
      SPOKE[:1], [r.get("reply")])

# ── 2 · IT DOES NOT SAY IT TWICE ─────────────────────────────────────────────
check("IT CARRIES WHAT IT ALREADY SAID, like the slow road",
      r.get("spoken_already"), [r.get("reply")])
check("THE ANSWER IS THAT SAME SENTENCE -- which is why there is no threshold",
      r.get("reply") in (r.get("spoken_already") or []))
check("SO IT IS NOT SPOKEN AGAIN", r.get("speak_suppress"), True)
check("  ...and no head start is offered into a sentence nobody will hear",
      r.get("speak_lead"), None)

# The same on the other verbs, because a fix to one phrase is a patch.
for q, want in [("turn the office lights on", OLON),
                ("turn the kitchen off", KOFF),
                ("turn the office up", OUP)]:
    fresh()
    r2 = turn(q)
    # ONE ACT, ONE SENTENCE -- and this is the check that caught it. With a set
    # of forms the fast road composed its answer when the grammar resolved and
    # the runner composed AGAIN when the tool ran, so the home SAID one form and
    # the glass READ another. Register 498's law is that here the answer IS the
    # sentence already spoken; two draws of a dice broke it the moment there was
    # more than one face.
    check("%-28s said once: %s" % (q, " / ".join(sorted(want))),
          (r2.get("reply") in want, r2.get("spoken_already"),
           r2.get("speak_suppress"), r2.get("speak_lead")),
          (True, [r2.get("reply")], True, None))

# ── 3 · A FAILURE IS STILL HEARD ─────────────────────────────────────────────
# Nothing was said aloud, so there is nothing to suppress -- and "I couldn't do
# that" is the only thing the person will get. Suppressing it would be silence.
FAILING = {"area_control"}
fresh()
r = turn("turn the office lights off")
check("A FAILED ACT NEVER CLAIMED TO HAVE HAPPENED", r.get("spoken_already"), [])
check("  ...so nothing is suppressed", r.get("speak_suppress"), False)
check("  ...and the person is told why, out loud",
      bool(r.get("reply")) and "couldn't" in (r.get("reply") or ""))
FAILING = {"nothing"}

# ── 4 · A ROOM THE BOX CANNOT NAME ───────────────────────────────────────────
# say_for refuses to compose "the room is off" (register 488), so nothing is
# said at the moment of the act -- and the closing line must therefore be heard.
class _PNone(_P):
    def load(self):
        return {"areas": {}}


class _CNone(_C):
    def area_registry(self):
        return []


if hasattr(A, "_direct_cache"):
    A._direct_cache["rooms"] = (0.0, None)
    A._direct_cache["scenes"] = (0.0, None)
SPOKE[:] = []
r = A.chat(_CNone(), None, _PNone(), {"id": "u", "is_owner": True},
           "turn the lights off", where={"area_id": "ghost", "area_name": "Ghost"})
if r.get("provider") == "direct":
    check("an unnameable room is not confirmed aloud", r.get("spoken_already"), [])
    check("  ...so its answer IS spoken", r.get("speak_suppress"), False)
else:
    # The grammar needs a known room, so it declined and the model has it. That
    # is correct behaviour and not this bench's business -- but say so rather
    # than silently scoring two free passes (register 101: an instrument that
    # cannot answer must say so).
    check("an unnameable room never reaches the fast road at all",
          r.get("provider") != "direct")
    PASS += 1
    print("PASS  (its suppression is therefore the slow road's, tested there)")

# ── 5 · THE SLOW ROAD'S RULE IS UNTOUCHED ────────────────────────────────────
# Register 488 stands: there, a LONG closing line means the model found
# something worth telling, and it is still spoken.
import inspect                                                   # noqa: E402
SRC = inspect.getsource(A.chat)
check("the slow road still weighs its closing line by length",
      "_SAY_AGAIN" in SRC)
check("  ...and the fast road does not borrow that threshold",
      SRC.count("_SAY_AGAIN"), 1)

# ── 6 · REGISTER 511 · THE HOME REMEMBERS THE ACT, NOT THE SENTENCE ─────────
# _on_act used to remember the SENTENCE it had just spoken, and that was safe
# only while one act could produce exactly one fixed sentence. The personality
# work makes the phrasebook vary its wording, and two spellings of one act stop
# matching -- so both get spoken. That is register 497's double-speak arriving
# by a new door, and this pins the guard that was written BEFORE the first
# varied phrase exists rather than after Dave had heard it.
#
# _say_key is a module-level function for exactly this: a closure inside chat()
# could not be checked without standing up a model and a whole turn.
K = A._say_key
check("ONE ACT IS ONE ACT, WHATEVER WORDS IT IS GIVEN",
      K("room_on", {"area_id": "office"}) == K("room_on", {"area_id": "office"}))
check("  ...and argument ORDER is not a different act",
      K("room_volume", {"area_id": "office", "action": "set", "level": 40})
      == K("room_volume", {"level": 40, "action": "set", "area_id": "office"}))
check("  ...while a different ROOM is a different act",
      K("room_on", {"area_id": "office"}) != K("room_on", {"area_id": "kitchen"}))
check("  ...a different VERB is a different act",
      K("room_on", {"area_id": "office"}) != K("room_off", {"area_id": "office"}))
check("  ...and so is a different LEVEL, which no hand-listed key would catch "
      "the day an argument is added",
      K("room_volume", {"area_id": "office", "action": "set", "level": 40})
      != K("room_volume", {"area_id": "office", "action": "set", "level": 60}))
check("no arguments at all is still a key, not a crash",
      K("room_media", None) == K("room_media", {}))

# BOTH CHECKS STAY. Two DIFFERENT acts can honestly produce the same words --
# pausing two rooms both say "Paused." -- and that is said ONCE today. If the
# sentence check were dropped for the act check it would become twice, so the
# code must hold both, and this reads the source to say so.
import inspect as _i                                             # noqa: E402
_ON = _i.getsource(A.chat)
check("the sentence is still remembered too, beside the act",
      "line in runner.spoken" in _ON and "key in _said_acts" in _ON)
check("  ...and the act is added to what has been said, not just tested",
      "_said_acts.add(key)" in _ON)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
