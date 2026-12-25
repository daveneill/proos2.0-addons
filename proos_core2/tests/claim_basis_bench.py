"""Every claim carries its basis. Run: python3 tests/claim_basis_bench.py

STAGE 2, 19 Aug 2026. The audit named four places where the engine
"states something it has not read". Re-reading them against the code and
Dave's own rulings, THREE DID NOT SURVIVE:

  · cmdstate's confirmed=True is his 2 Aug ruling working as ruled —
    the published state is COMMANDED plus POWER, never inference.
  · hold_promoted is his 7 Aug anti-flap ruling — the display has not
    gone off since the activity was confirmed, which is a live reading.
  · a single alive source winning the room is marked verified=False and
    never reaches the published state at all (it is diagnostic).

Only the fourth was real — the room playing music that read Off — and
it is fixed (register 230).

But the audit's INSTINCT was right about one thing: the word "verified"
was published with nothing to say what verified it, so every one of
those arguments had to be settled by reading source code. It should be
readable off the sensor.

DRIVEN — every path that publishes a verdict:
 1. verified never travels alone; verified_by says what earned it
 2. commanded + power says exactly that, and does NOT imply the source
    was seen on the input — because nothing read that
 3. a FRESH traffic witness and a HELD one are different claims and say
    so; the hold admits the witness is quiet now
 4. a music room says the speaker itself reports playing
 5. an unverified verdict claims no basis at all — silence, not a story
"""
import ast
import os
import sys
import tempfile

os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_cb_")
HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
SRC = open(os.path.join(HERE, "..", "proos", "ctlbridge.py"),
           encoding="utf-8").read()

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# Every publish site that sets "verified" must set "verified_by" too.
# Counted from the source because these are dict literals built in three
# different code paths; a fourth added later without a basis fails here.
import re                                                        # noqa: E402

blocks = re.findall(r'"verified":[^\n]*\n(?:[^\n]*\n){0,14}?', SRC)
verified_sites = SRC.count('"verified":')
basis_sites = SRC.count('"verified_by"') + SRC.count('attrs["verified_by"]')
check("the basis is published, not just the word", basis_sites >= 3, True)

# 1 · commanded + power
# Re-pinned 17 Oct (register 925): the commanded basis now has three honest forms — the TV confirms power AND its
# input; power only (the TV doesn't report its input, and says so); or power only where no input check applies. The
# old pin matched the 2-line split of the one sentence; the sentence is now one line, the claim is the same or stronger.
# Re-pinned 30 Oct (register 1078, Dave 06:56 "yes" to the Device Truth Review): the AV room's basis is now the devices'
# own readings, built by cmdstate.device_verdict ("the TV reports power on HDMI 1, and the Apple TV reports playing") —
# the "commanded" basis is retired. room_state_is_the_devices_bench drives the words; this pins that the publish uses it.
check("an AV verdict's basis is the devices' own readings (1078), never 'commanded'",
      '"verified_by": ((_dv or {}).get("basis") if cs["confirmed"] else None),' in SRC
      and '"commanded, and the display confirms power' not in SRC, True)   # no published string (history comments may quote it)
check("  …and does NOT claim the source was seen on the input",
      ("seen on the input" in SRC or "source confirmed" in SRC), False)

# 2 · fresh witness vs held witness are different claims
check("a fresh promotion names the independent witness",
      "an independent traffic witness" in SRC, True)
check("a HELD claim admits the witness is quiet now",
      ("held — the display has stayed on" in SRC
       and "witness is quiet now" in SRC), True)
check("  …and the two are chosen apart, not blended",
      'if _prom else' in SRC, True)

# 3 · a music room
check("a music room names the speaker's own reading",
      "the speaker itself reports playing" in SRC, True)

# 4 · an unverified verdict claims NOTHING
check("an unverified music verdict publishes no basis",
      'if d["verified"] else None' in SRC, True)
check("an unverified commanded verdict publishes no basis",
      'if cs["confirmed"] else None' in SRC, True)

# 5 · THE THREE THAT SURVIVED THE RE-READ ARE STILL THERE, UNTOUCHED.
# This build did not overturn a ruling of Dave's; it made each one say
# what it rests on. If a later build quietly removes one, that is a
# different decision and it must be his, not a side effect of this.
check("the 2 Aug ruling stands: the published state is commanded + power",
      'attrs["verified"] = True   # witness-corroborated evidence' in SRC
      and '"verified": cs["confirmed"]' in SRC, True)
check("the 7 Aug anti-flap hold stands",
      "def hold_promoted(" in SRC, True)
# THIS WAS A PIN ON A COMMENT, AND I WROTE IT TODAY (19 Aug 2026,
# register 236). "DIAGNOSTIC attrs" appears exactly once in ctlbridge.py —
# inside a comment — so the inferred value could have been published as the
# room's state and this check would still have passed. The same class as
# the pin that matched its own denial, and the fixture that contained what
# its rule needed. Anchored on the CODE now: the published state is taken
# from the commanded verdict, and the inference is carried in its own
# nested key where nothing downstream can mistake it for the state.
check("the published state comes from the COMMANDED verdict, not inference",
      'd["state"] = cs["state"]' in SRC, True)
check("  …and the inference travels in its own key, clearly labelled",
      '"inference": {"state": d["state"]' in SRC, True)
check("  …carrying its own verified flag, separate from the published one",
      '"verified": d["verified"],' in SRC, True)

# 5b · THE BASIS MUST MATCH THE VERDICT IT IS BOLTED TO (register 244).
# DAVE'S OWN MASTER LOG, screenshotted 19 Aug 2026:
#
#     Study · Verdict · — → off · confirmed —
#     the speaker itself reports playing
#
# Off, and "reports playing", in one sentence. Register 231 — yesterday's
# build, mine — attached ONE fixed phrase to every music verdict whatever
# it said. DRIVEN, because four states need four different readings and a
# source pin would only prove the words exist somewhere.
from proos.ctlbridge import _music_basis                        # noqa: E402
check("a playing room names the speaker's own reading",
      _music_basis({"state": "playing"}),
      "the speaker itself reports playing")
check("an IDLE room does not claim it is playing",
      "playing" in _music_basis({"state": "idle"}), False)
check("  …it says what idle actually is",
      "paused or stopped, not off" in _music_basis({"state": "idle"}), True)
# NOT a substring test: the honest off wording is "NO speaker in the room
# reports playing", which contains "reports playing" and would fail a naive
# search — the check would be measuring letters, not meaning. The claim is
# that off and playing do not say the same thing.
check("AN OFF ROOM DOES NOT SAY WHAT A PLAYING ONE SAYS — the fault itself",
      _music_basis({"state": "off"}) == _music_basis({"state": "playing"}),
      False)
# `off` covers three different causes — the speaker said off, the speaker
# said NOTHING (unavailable/unknown share the bucket), and the clear timer
# ran. The wording must be true of all three and claim none of them.
check("  …and it claims only what is true of every way a room reads off",
      _music_basis({"state": "off"}),
      "no speaker in the room reports playing")
check("a room the TIMER cleared says the timer did it, not the speaker",
      ("the timer did" in _music_basis({"state": "off", "auto_cleared": True})
       and "the speaker did not" in _music_basis({"state": "off",
                                                  "auto_cleared": True})),
      True)
check("  …and a PLAYING room is never overruled by a stale timer flag",
      _music_basis({"state": "playing", "auto_cleared": True}),
      "the speaker itself reports playing")
# The publish site must call it. A helper nothing uses is not a fix.
check("the music sensor publishes the basis THROUGH that helper",
      '"verified_by": _music_basis(d) if d["verified"] else None' in SRC, True)
check("  …and the one fixed phrase it replaced is gone from the publish",
      '"verified_by": ("the speaker itself reports playing"' in SRC, False)

# 6 · THE HISTORY CARRIES THE BASIS TOO (19 Aug 2026, register 238).
# Register 231 put the basis on the live sensor. The Master Log — the
# record an installer reads back a week later, when the room is no longer
# doing the thing — still said only "confirmed". Same unbacked claim,
# just older. Both verdict rows now carry Core's own words.
#
# COUNTED, NOT SPOTTED: there are exactly two verdict emits (music, and
# the main commanded path). A pin proving one of them carries the basis
# is not the claim being made.
_emits = SRC.count('_jrnl.emit(area_slug, "verdict"')
check("both verdict journal emits were found", _emits, 2)
check("  …and EVERY one records the basis alongside the word",
      SRC.count('"verified_by": attrs.get("verified_by")'), _emits)

# FOUND WHILE WIRING THAT THROUGH, and it is a fault of its own: the music
# verdict row wrote `"verified": True` unconditionally while the sensor
# beside it published d["verified"], which is not always true. The row
# claimed more than the reading. History must mirror the sensor.
# The window is measured, not guessed: the first spelling used 400 chars
# and a mutation SURVIVED it — the comment block explaining the fix had
# pushed the line it pins past the end of the window, so the pin was
# reading empty air. Anchor on the emit's own closing brace instead, so
# the window is the arm itself however long the commentary grows.
_i0 = SRC.find('_jrnl.emit(area_slug, "verdict"')
_music_emit = SRC[_i0:SRC.find('"kind": "music"', _i0)]
check("the music verdict arm was found, and is not empty",
      len(_music_emit) > 200 and '"verified"' in _music_emit, True)
check("no journal row asserts confirmation the sensor did not publish",
      '"verified": True,' in _music_emit, False)

# THE WHOLE FILE, SWEPT — not the sites I happened to remember.
# The earlier version of this bench counted basis sites (">= 3") and would
# have passed with a fourth publish site added later carrying no basis.
# Every place that writes the word now has to answer for it.
#
# TWO SITES ARE EXEMPT, and they are named rather than skipped quietly:
#   · the inference verdict's own return dict — internal, never published
#   · the nested "inference" key inside the commanded sensor — that is the
#     diagnostic opinion, deliberately carrying no basis, because it rests
#     on no reading. Giving it one would be the lie this file prevents.
# READ AS A DICT, NOT AS LINES (register 244). The first two spellings of
# this counted LINES: "is there a verified_by within ten lines of the
# verified". Adding the comment that explains today's fix pushed the key
# out of the window and the check failed — for the THIRD time this week a
# pin has measured distance instead of meaning (journal_master_bench,
# register 237; the music emit window, register 238; this).
#
# Parsed now: every dict literal in the file that carries a "verified" key
# must carry a "verified_by" key. Commentary can grow to any length.
#
# TWO DICTS ARE EXEMPT, and they are identified by WHAT THEY ARE:
#   · the inference helper's own return — it also carries "held_now", and
#     it is internal, never published
#   · the nested "inference" block inside the commanded sensor — the
#     diagnostic opinion, which deliberately rests on no reading. Giving
#     it a basis would be the lie this file exists to prevent.
_TREE = ast.parse(SRC)
_bare, _ex = [], 0
for _n in ast.walk(_TREE):
    if not isinstance(_n, ast.Dict):
        continue
    _keys = {k.value for k in _n.keys
             if isinstance(k, ast.Constant) and isinstance(k.value, str)}
    if "verified" not in _keys:
        continue
    if "held_now" in _keys or _keys == {"state", "verified", "held"}:
        _ex += 1
        continue
    if "verified_by" not in _keys:
        _bare.append(_n.lineno)
check("every published claim of confirmation names what confirmed it",
      _bare, [])
check("  …and the two internal exemptions are still exactly two, not a "
      "growing list", _ex, 2)

# 7 · THE THIRD MOUTH. Pro's glass and the Master Log now carry the basis;
# ASSIST SPEAKS OUT LOUD, to a client, and it was handed the bare word.
# Asked "are you sure the lounge is on?", the only answer available to it
# was yes. It gets the reading now — and the doctrine tells it what the
# word costs.
A = open(os.path.join(HERE, "..", "proos", "assist.py"), encoding="utf-8").read()
check("Assist's room verdict can carry the basis",
      'r["verdict"]["verified_by"] = _va["verified_by"]' in A, True)
check("  …and only when the sensor actually claimed AND explained it",
      'if _va.get("verified") and _va.get("verified_by"):' in A, True)
check("  …the key is OMITTED otherwise, not sent as null on every round",
      '"verified_by": (_va.get("verified_by")' in A, False)
check("the doctrine names the field, so the word is not free",
      "verified_by: the reading" in A
      and "confirmed only WITH that reading" in A, True)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
