"""SAY IT WHEN YOU DO IT, AND DO NOT SAY IT TWICE.
Run: python3 tests/assist_says_it_when_it_does_it_bench.py

Register 488, 17 Sep 2026. Stage 4 of the plan of 17 Sep. Dave: "it does
something then voice comes like 10 seconds later saying what it did."

The act lands at round five. The sentence about it arrives after round eight.
A turn that is still working already has something true to say, and register 466
had already built the channel to say it on: a turn is a JOB, and the page is
watching its step list while it runs.

So a successful act now says itself, at once -- and because register 487 starts
the home's voice the moment a sentence exists, saying it costs a fetch and
nothing else.

ONE PHRASEBOOK. The model reaches the same five verbs the direct path does
(register 486), by reasoning rather than by grammar. When it does, ProOS says
THE SAME WORDS. A product that confirms "the Kitchen is off" one way and
something else the other way is two products, so direct.say_for is the only
place those sentences live and both roads ask it.

AND IT DOES NOT SAY IT TWICE. If the home already confirmed the act aloud, a
short closing line is the same news again. A LONG one is not -- the model found
something worth telling. The rule is about LENGTH, which is measurable, rather
than about meaning, which is not.

PINNED:
 1. one phrasebook, and the direct path asks it rather than carrying a copy
 2. it speaks ONLY for acts whose outcome the call itself completely describes
 3. a READ never speaks; a FAILED act never speaks
 4. a room the box cannot name gets no sentence -- "the room is off" is not
    something a person can check
 5. the same sentence is never queued twice in one turn
 6. the turn carries what it has said, live, where the page is already watching
 7. a short closing line after a spoken act is NOT spoken again
 8. a long one IS -- and its head start is kept
 9. confirming can never break the work
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_sayact_")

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


D = getattr(A, "_direct", None)
HAVE = D is not None and hasattr(D, "say_for")
check("there is one phrasebook", HAVE)
if not HAVE:                       # the OLD file: fail every check, never crash
    class _Stub:
        @staticmethod
        def say_for(*a, **k):
            return None

        @staticmethod
        def resolve_platform(*a, **k):
            return None
    D = _Stub()
    A._direct = D

# ── 1 · WHAT IT WILL SAY, AND WHAT IT WILL NOT ───────────────────────────────
# RE-PINNED WITH CAUSE, REGISTER 512. Dave: "native HA is boring and no
# personality... short and varied... not closest to Josh, BETTER than Josh."
# Each verb had ONE fixed sentence, said identically forever, and this bench
# pinned that sameness in place. It now pins the SET of forms -- every one of
# them written out here in full, so the words are still held by name and not
# merely "whatever the module says" -- and pins the BRIEF form, which is what
# the home uses when it has just named that room moments ago.
#
# NOTHING IS LOOSENED: a sentence outside the set still fails, and the count
# check below fails the day a form is added or removed without this bench being
# told. What changed is that the pin describes a set instead of a single string,
# because the product now says one of a set.
D._LAST.update({"area": None, "ts": 0.0})     # no room has been named yet
SAYS = [
    ("room_off", {"area_id": "k"}, "Kitchen", None,
     {"Kitchen, off.", "Kitchen is off."}, "Off."),
    ("room_on", {"area_id": "k"}, "Kitchen", None,
     {"Kitchen, on.", "Kitchen is on."}, "On."),
    ("area_control", {"domain": "light", "action": "turn_off"}, "Office", None,
     {"Office lights, off.", "Lights off in the Office."}, "Lights off."),
    ("area_control", {"domain": "light", "action": "turn_on"}, "Office", None,
     {"Office lights, on.", "Lights on in the Office."}, "Lights on."),
    ("room_volume", {"action": "up"}, "Office", None,
     {"Office, louder.", "Turned the Office up."}, "Louder."),
    ("room_volume", {"action": "down"}, "Office", None,
     {"Office, quieter.", "Turned the Office down."}, "Quieter."),
    ("room_volume", {"action": "mute"}, "Office", None, {"Office, muted."}, "Muted."),
    ("room_volume", {"action": "unmute"}, "Office", None, {"Office, back on."}, "Back on."),
    ("room_volume", {"action": "set", "level": 30}, "Study", None,
     {"Study, 30%."}, "30%."),
    ("room_media", {"action": "pause"}, "Office", None, {"Paused."}, "Paused."),
    ("room_media", {"action": "next"}, "Office", None, {"Next."}, "Next."),
    ("scene_apply", {}, None, "Movie", {"Movie.", "Movie, on."}, None),
]
for tool, args, room, scene, want, brief in SAYS:
    # Sixty draws: enough that a form which can be chosen will be, and the
    # assertion is on the SET, so a stray sentence fails on the first draw.
    got = {D.say_for(tool, args, room, scene) for _ in range(60)}
    check("says: %-14s %s" % (tool, " / ".join(sorted(want))), got, want)
    if brief is not None:
        check("  …and briefly: %s" % brief,
              D.say_for(tool, args, room, scene, brief=True), brief)

# A FORM ADDED WITHOUT TELLING THIS BENCH IS A FORM NOBODY CHECKED.
check("every form the phrasebook holds is written out above",
      [len(D._SAY["room_off"]), len(D._SAY["room_on"]), len(D._SAY_SCENE),
       len(D._SAY_LIGHT["turn_on"]), len(D._SAY_LIGHT["turn_off"]),
       len(D._SAY_VOL["up"]), len(D._SAY_VOL["down"]),
       len(D._SAY_VOL["mute"]), len(D._SAY_VOL["unmute"]),
       len(D._SAY_MEDIA)],
      [2, 2, 2, 2, 2, 2, 2, 1, 1, 5])

# ── 1b · THE ROOM'S NAME IS DROPPED ONLY WHEN IT WAS JUST SAID ───────────────
# Register 512, and this is the half Josh does not have: a person standing in
# their office does not need to be told which office. Josh names the room every
# single time.
D._LAST.update({"area": None, "ts": 0.0})
check("a first command names the room", D.brief_for("office", now=100.0), False)
check("  …and DECIDING does not count as saying it",
      D.brief_for("office", now=100.0), False)
D.spoke_of("office", now=100.0)
check("  …once it has been said, the next one is brief",
      D.brief_for("office", now=104.0), True)
check("  …but a DIFFERENT room is always named",
      D.brief_for("kitchen", now=104.0), False)
check("  …and half a minute later it is named again",
      D.brief_for("office", now=100.0 + D.BRIEF_WINDOW + 1), False)
# A SILENT ACT CLAIMS NOTHING. A sentence is composed before the act runs and
# may never be said at all -- the tool fails, or the box cannot name the room.
# Recording at that moment would drop a name the home had not earned.
D._LAST.update({"area": None, "ts": 0.0})
D.spoke_of(None, now=200.0)
check("an act that said nothing leaves no memory behind",
      D.brief_for("office", now=201.0), False)

# THE NARROWNESS IS THE POINT. Anything whose outcome depends on what was FOUND
# has no entry, because a confirmation that cannot be wrong is the only kind
# worth saying before the answer has arrived.
SILENT = [
    ("music_play", {"area_id": "o", "media_uri": "x"}, "Office", None, "what it found"),
    ("health_incidents", {}, None, None, "a reading, not an act"),
    ("device_recover", {"entity": "x"}, "Office", None, "an outcome it cannot know yet"),
    ("scene_create", {"name": "X"}, "Office", None, "not a confirmation of state"),
    ("area_control", {"domain": "switch", "action": "turn_off"}, "Office", None,
     "a switch is not a light, and ProOS does not know what it drives"),
    ("area_control", {"domain": "cover", "action": "open_cover"}, "Office", None, "not a light"),
    ("room_volume", {"action": "set", "level": "loud"}, "Study", None, "not a number"),
    ("room_volume", {"action": "sideways"}, "Study", None, "not an action it knows"),
    ("room_media", {"action": "rewind"}, "Office", None, "not an action it knows"),
    ("scene_apply", {}, None, None, "a scene it cannot name"),
]
for tool, args, room, scene, why in SILENT:
    check("silent (%s): %s" % (why, tool), D.say_for(tool, args, room, scene), None)

# ── 2 · THE DIRECT PATH ASKS IT, RATHER THAN CARRYING A COPY ─────────────────
import inspect                                                   # noqa: E402
DSRC = inspect.getsource(D) if HAVE else ""
check("the direct path composes nothing of its own",
      '"say": say_for(' in DSRC)
# RE-PINNED WITH CAUSE, REGISTER 512: the forms moved into lists, so counting
# one exact string no longer describes them. What this was really checking --
# the words exist in ONE place and the direct path holds no copy of them -- is
# unchanged, and the resolver's sentence must be one the phrasebook could have
# produced.
check("  …and the sentences live in exactly one place",
      DSRC.count('"%s is off."'), 1)
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "fixtures"))
import platform_sentences as _PS  # the platform's recogniser, stood in (5 Oct 2026)
ROOMS = [("kitchen", "Kitchen"), ("office", "Office")]
D._LAST.update({"area": None, "ts": 0.0})
check("  …so the two roads say the same words",
      (D.resolve_platform(_PS.recognise("turn the kitchen off", ["Kitchen", "Office"]), "turn the kitchen off", None, ROOMS, ()) or {}).get("say")
      in {"Kitchen, off.", "Kitchen is off."})

# ── 3 · DRIVEN: A TURN THAT ACTS, THEN TALKS ─────────────────────────────────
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
    act = name in ("room_off", "area_control", "room_volume")
    self.trace.append({"tool": name, "kind": "act" if act else "read"})
    if name in FAILING:
        return {"error": "that did not work"}
    if act:
        self.actions.append({"tool": name})
        if getattr(self, "on_act", None):
            self.on_act(name, args)
    return {"ok": True}


A.ToolRunner.run = _run


def turn(calls, final, question="do the thing"):
    SPOKE[:] = []
    if hasattr(A, "_direct_cache"):
        A._direct_cache["rooms"] = (0.0, None)
        A._direct_cache["scenes"] = (0.0, None)
    seq = list(calls) + [None]
    n = [0]

    def _stream(u, b, h, on_text=None):
        i = n[0]
        n[0] += 1
        if i < len(calls):
            c = calls[i]
            return {"content": [{"type": "tool_use", "id": "t%d" % i,
                                 "name": c[0], "input": c[1]}],
                    "stop_reason": "tool_use", "usage": {}}
        # A FAKE THAT DOES NOT STREAM IS NOT A FAKE OF A STREAM. The real
        # reader hands text out as it arrives, which is what starts the voice
        # on the opening sentence (register 487); a fake that returns the whole
        # answer in one piece silently removes the thing being checked.
        if on_text:
            grown = ""
            for word in final.split(" "):
                grown += (" " if grown else "") + word
                on_text(grown)
        return {"content": [{"type": "text", "text": final}],
                "stop_reason": "end_turn", "usage": {}}

    if hasattr(A, "_http_stream_claude"):
        A._http_stream_claude = _stream
    A._http_json = _stream
    return A.chat(_C(), None, _P(), {"id": "u", "is_owner": True}, question,
                  where={"area_id": "office", "area_name": "Office"})


# REGISTER 512: one act now has a SET of forms, so a scenario asserts which set
# each sentence came from and in what order -- not one fixed string. And every
# scenario starts from a home that has named no room, because the brief form is
# real behaviour (checked on its own above) that must not LEAK between two
# unrelated scenarios: an instrument that inherits the last test reports the
# last test.
KOFF = {"Kitchen, off.", "Kitchen is off.", "Switching the Kitchen off."}
# re-pinned 1082 (Dave 30 Oct "3. yes": Assist states a result only after reading the devices back, else it says it was
# sent): this bench's stand-in devices never report back, so each act's ONE sentence is its sent-words; the set holds both.
OLOFF = {"Office lights, off.", "Lights off in the Office.", "Switching the Office lights off."}


def said(r, *sets):
    got = r.get("spoken_already") or []
    return len(got) == len(sets) and all(g in s for g, s in zip(got, sets))


TWO = [("room_off", {"area_id": "kitchen"}),
       ("area_control", {"area_id": "office", "domain": "light", "action": "turn_off"})]

D._LAST.update({"area": None, "ts": 0.0})
r = turn(TWO, "Done - both are off.")
check("the acts said themselves while the turn was still working", said(r, KOFF, OLOFF))
check("  …and their audio was started at once, not after the answer",
      SPOKE[:2], r.get("spoken_already"))
check("A SHORT CLOSING LINE IS THE SAME NEWS AGAIN, so it is not spoken",
      r.get("speak_suppress"), True)
check("  …and no head start is offered for it either", r.get("speak_lead"), None)

D._LAST.update({"area": None, "ts": 0.0})
r = turn(TWO, "Both are off. While I was there I noticed the Family Room amplifier "
              "has not answered a network probe in four hours, and its switch port "
              "shows a link but no traffic. I can power-cycle that port if you want.")
check("A LONG ONE FOUND SOMETHING WORTH TELLING, so it IS spoken",
      r.get("speak_suppress"), False)
check("  …and it still gets its head start", bool(r.get("speak_lead")))

# ── 4 · A READ SAYS NOTHING. A FAILED ACT SAYS NOTHING. ──────────────────────
r = turn([("home_status", {})], "Everything is answering.")
check("a read never speaks", r.get("spoken_already"), [])
check("  …and nothing is suppressed on its account", r.get("speak_suppress"), False)

FAILING = {"room_off"}
r = turn([("room_off", {"area_id": "kitchen"})], "I could not turn the Kitchen off.")
check("AN ACT THAT FAILED NEVER CLAIMS TO HAVE HAPPENED", r.get("spoken_already"), [])
FAILING = {"nothing"}

# ── 5 · A ROOM IT CANNOT NAME GETS NO SENTENCE ───────────────────────────────
# "The room is off" is not something a person can check.
r = turn([("room_off", {"area_id": "a_room_not_commissioned"})], "Done.")
check("a room the box cannot name is not confirmed aloud", r.get("spoken_already"), [])

# ── 6 · THE SAME SENTENCE IS NEVER QUEUED TWICE ──────────────────────────────
D._LAST.update({"area": None, "ts": 0.0})
r = turn([("room_off", {"area_id": "kitchen"}),
          ("room_off", {"area_id": "kitchen"})], "Done.")
check("the same confirmation is not said twice in one turn", said(r, KOFF))

# ── 7 · CONFIRMING CAN NEVER BREAK THE WORK ──────────────────────────────────
if hasattr(A, "set_prerender"):
    def _boom(t):
        raise RuntimeError("the voice engine is not there")
    A.set_prerender(_boom)
D._LAST.update({"area": None, "ts": 0.0})
r = turn(TWO, "Done - both are off.")
check("a voice that cannot be started does not stop the turn",
      r.get("reply") == "Done - both are off." and said(r, KOFF, OLOFF))
if hasattr(A, "set_prerender"):
    A.set_prerender(None)

# ── 8 · THE TURN CARRIES IT WHERE THE PAGE IS ALREADY WATCHING ───────────────
from proos import assistjobs as J                                # noqa: E402
JSRC = open(os.path.join(HERE, "..", "proos", "assistjobs.py"), encoding="utf-8").read()
check("the job reports what has been said, live", '"spoken": _spoken(rec)' in JSRC)
check("  …read off the runner as it is written, like the step list",
      'getattr(runner, "spoken"' in JSRC)
check("  …and kept once the turn is over, when the runner is let go",
      'rec["spoken"] = list(getattr(rec.get("runner"), "spoken", None) or [])' in JSRC)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
