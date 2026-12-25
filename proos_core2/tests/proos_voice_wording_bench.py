"""THE WORDS DAVE ACTUALLY SAYS REACH THE FAST ROAD, AND THE PRODUCT HAS A VOICE.
Run: python3 tests/proos_voice_wording_bench.py
(Renamed 5 Oct 2026 from proos_voice_and_grammar_bench.py: with the grammar half retired it
only reads server.py, so by the gate's own law it says it is a wording test.)

Registers 514 and 515, 19 Sep 2026, and both were found by READING HIS BOX
rather than by reasoning about the code.

── 515 · THE FAST ROAD HAD NEVER FIRED FOR HIM ──────────────────────────────
Dave, after a day of it: "its slower... confirming when turning on and quicker
when turning off." It was neither. Out of his own homeowner conversation:

    1:08 PM  "Turn office light off."   ->  "Office light is off."
    1:07 PM  "Turn office light on."    ->  "The Office light is on."

Those are the MODEL's words, not the phrasebook's. The grammar held "turn
lights on" and "light on" but NOT "turn light on" -- singular, with a verb in
front, which is how he speaks. Every command he had ever given went the slow
road, three to twelve seconds, and nothing reported it: a miss is silent BY
DESIGN, so the product cannot tell you its fast road is not being used.

Fixed structurally, not by adding two strings (his law: no per-scenario rules):
the words are written ONE way and the sentence is folded to that way before
matching, after the room has been lifted out.

── 514 · THE PRODUCT HAD NO VOICE, AND NOTHING COULD SAY SO ─────────────────
/voice/status, read from his box before a line was written:

    engine: tts.home_assistant_cloud   chosen_missing: false
    voice: null    language: null

The engine was right all along. NOTHING HAD EVER BEEN CHOSEN, so the cloud
spoke with its own default -- an Australian female -- and that is the voice
this product has had since it first spoke. "No voice chosen" was a silent,
valid state, which is why it survived months of listening.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))

PASS = 0
FAIL = []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# ── 1–5 RETIRED, 5 OCT 2026 (Dave's ruling: "replace it now") ───────────────
# The hand-typed grammar these sections pinned is gone: the platform's own sentence
# library recognises the sentence now, and ProOS maps the intent to its own tool
# (fast_road_platform_bench.py drives that mapping). Whether the platform hears Dave's
# own words -- "Turn office light on." -- is a reading on HIS box, not a bench: it is
# on the box checklist for the 1.0.825 install, through the platform's debug command.

# ── 6 · THE PRODUCT HAS A VOICE, AND IT IS NAMED IN CODE ────────────────────
SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("the ProOS voice is named in the product, not left to a setting",
      'PROOS_VOICE = "RyanNeural||chat"' in SRV)
check("  ...on the engine the product chose", 'PROOS_VOICE_ENGINE = "tts.home_assistant_cloud"' in SRV)
# en-GB is not decoration: this box lists its voices in en-AU (its own
# language), and register 345 proved a voice is applied ONLY when the call
# names its language too. Ryan is British. They travel together or he is
# silently ignored and the engine's default speaks -- which is the whole fault.
check("  ...with the LANGUAGE that makes a British voice actually speak",
      'PROOS_VOICE_LANG = "en-GB"' in SRV)
# RE-PINNED 18 Oct 2026, register 933: the product now has TWO voices in order -- the local
# British voice, then Ryan -- so the single return became a loop over PROOS_VOICES (driven in
# the_local_voice_first_never_google_translate_bench.py).
check("nothing chosen is no longer silence — the product voice is used",
      "return eng, _pv, _pl" in SRV and "(PROOS_VOICE_ENGINE, PROOS_VOICE, PROOS_VOICE_LANG)" in SRV)
check("  ...and the product's engine is preferred over whatever enumerated first",
      SRV.count("for _pe, _pv, _pl in PROOS_VOICES:") >= 2)

# ── 7 · A STATUS THAT CANNOT REPORT THE PRODUCT SOUNDING WRONG IS NOT A STATUS
# This is the half that let it last for months. /voice/status reported the
# SAVED voice -- null -- and said nothing about what that null meant.
for key in ["product_voice", "speaking_voice", "product_voice_in_force",
            "engine_default_speaking"]:
    check("  /voice/status reports %s" % key, ('"%s"' % key) in SRV)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
