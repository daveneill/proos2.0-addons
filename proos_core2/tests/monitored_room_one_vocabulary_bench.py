"""ONE VOCABULARY FOR A PAUSED SPEAKER — a room ProOS only watches reads it
the same way as a room it runs.
Run: python3 tests/monitored_room_one_vocabulary_bench.py

14 Sep 2026, register 454. Dave, on a box where nothing is commissioned yet
and every Sonos is silent: "why does the bedroom report as on … I thought we
fixed this ages ago as paused for audio is off but only after the time
period which is why we have the Auto clear when paused on each Sonos device."

He is right, and it was fixed — in the MUSIC producer (musicstat), which
serves COMMITTED rooms: paused, idle and stopped are one silence for a
speaker, and the installer's per-speaker auto-clear window then presents the
room off, on the same clock as the homeowner's card. Pro's own screen
promises exactly that: "the resident's dashboard card AND the room's live
status both read Off … Disabled keeps the room Idle until it plays again."

The room list he was reading is the MONITORED path (membership without
commissioning), and it carried a second, shorter vocabulary of its own —
on/playing/paused light the room, idle does not, no clock at all. So the
same speaker got two different verdicts depending on whether its room had
been commissioned. On his box that surfaced as one room out of five: the
Bedroom Sonos sits on Line-in, which Sonos parks at "paused", while the
others sit at "idle" — the same silence, two words from the integration,
and only one of them reached the list.

RULES DRIVEN (the real modules; the platform faked):
 1. a SPEAKER (the platform's own device_class) is read with the music
    vocabulary: only "playing" is sound
 2. the installer's auto-clear window decides when the silence becomes Off,
    on the same clock as the card: inside the window the room is still in
    use; past it the room is Off and the member reads off
 3. Disabled (no label) keeps a silent speaker's room in use, as Pro's
    screen promises — never a clock ProOS invented
 4. a VIDEO member is untouched: a paused Apple TV is a room that is on
 5. one vocabulary, not a copy: the monitored path uses musicstat's own
    state words and its own effective-state clock
 6. a member that did not answer is still not a member's verdict (DEAD
    states skipped), and a room with no members says nothing
"""
from __future__ import annotations

import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_mv_"))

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


def bare(src):
    return "\n".join(l for l in src.splitlines() if not l.lstrip().startswith("#"))


from proos.ctlbridge import monitored_state                       # noqa: E402
from proos import musicstat as _music                             # noqa: E402

NOW = 1_000_000.0
SPK = "media_player.bedroom_bedroom"          # a Sonos, as the platform sees it
TV = "media_player.bedroom_shield"            # a streamer: no device_class


def snap(state, secs_ago=0.0, eid=SPK, speaker=True):
    attrs = {"friendly_name": "Bedroom"}
    if speaker:
        attrs["device_class"] = "speaker"
    return {eid: {"state": state, "attributes": attrs,
                  "last_changed": NOW - secs_ago}}


W30 = {SPK: 30}

# 1 · the music vocabulary
check("a speaker that is PLAYING lights the room",
      monitored_state([SPK], snap("playing"), W30, NOW)[0], "on")
for s in ("paused", "idle", "stopped", "buffering"):
    check("  …%-9s is one silence: in use until the window, Off past it"
          % s,
          (monitored_state([SPK], snap(s, 5), W30, NOW)[0],
           monitored_state([SPK], snap(s, 5), W30, NOW)[1][SPK]["state"],
           monitored_state([SPK], snap(s, 31), W30, NOW)[0]),
          ("on", s, "off"))

# 2 · the installer's clock decides when silence becomes Off
check("inside the auto-clear window the room is still in use",
      monitored_state([SPK], snap("paused", 29), W30, NOW)[0], "on")
check("  …past it the room is Off — the same clock as the homeowner's card",
      monitored_state([SPK], snap("paused", 31), W30, NOW)[0], "off")
check("  …and the member reads off with it, so card and status cannot disagree",
      monitored_state([SPK], snap("paused", 31), W30, NOW)[1][SPK]["state"], "off")
check("  …idle clears on the same clock as paused (one silence)",
      (monitored_state([SPK], snap("idle", 31), W30, NOW)[0],
       monitored_state([SPK], snap("idle", 29), W30, NOW)[0]), ("off", "on"))
check("  …a speaker that is PLAYING is never cleared by a clock",
      monitored_state([SPK], snap("playing", 9999), W30, NOW)[0], "on")
check("  …an unknowable clock never blanks a room (no last_changed)",
      monitored_state([SPK], {SPK: {"state": "paused",
                                    "attributes": {"device_class": "speaker"}}},
                      W30, NOW)[0], "on")

# 3 · Disabled is the installer's choice, and it is honoured
check("Disabled (no label): the silent speaker's room stays in use, "
      "as Pro's screen promises",
      monitored_state([SPK], snap("paused", 9999), {}, NOW)[0], "on")
check("  …and with no clock passed at all, likewise",
      monitored_state([SPK], snap("paused", 9999))[0], "on")

# 4 · video is untouched
check("a paused video source is a room that is ON — a TV paused is a TV on",
      monitored_state([TV], snap("paused", 9999, eid=TV, speaker=False), W30, NOW)[0],
      "on")
check("  …and an off one is off",
      monitored_state([TV], snap("off", 10, eid=TV, speaker=False), W30, NOW)[0], "off")

# 5 · one vocabulary, not a copy of one
CB = bare(open(os.path.join(ROOT, "proos", "ctlbridge.py"), encoding="utf-8").read())
fn = CB[CB.index("def monitored_state("):CB.index("class ActivityPublisher")]
check("the monitored path borrows the music module's own words and clock "
      "rather than keeping a second copy of them",
      "_music._eff_state(" in fn and "_music._IDLE" in fn
      # the old short list survives only as the VIDEO reading, behind the
      # speaker branch — a paused Apple TV is still a room that is on
      and fn.index("_is_speaker(eid, snapall)") < fn.index("if s in LIT:"))
check("  …and the publisher hands it the installer's window and the clock",
      "monitored_state(aeids, snapall, self._pause_cfg()" in CB)
check("  …the words themselves are still musicstat's, unchanged",
      (_music._IDLE, _music._CLEARED[:2]),
      (("paused", "idle", "stopped", "buffering"), ("off", "standby")))

# 6 · unchanged guards
check("a member that did not answer is not counted",
      monitored_state([SPK], snap("unavailable"), W30, NOW), ("off", {}))
check("  …a room with no members says nothing at all",
      monitored_state([], {}, W30, NOW), ("off", {}))
check("  …and a non-media_player member is not a room's verdict",
      monitored_state(["switch.bedroom_bedroom_3"],
                      {"switch.bedroom_bedroom_3": {"state": "on",
                                                    "attributes": {}}},
                      W30, NOW), ("off", {}))

# 7 · the two paths now agree about the same speaker
rec = {"kind": "music", "name": "Bedroom", "speakers": [SPK],
       "committed": True}
d = _music.decide_music(rec, snap("paused", 31), None, W30, NOW)
check("committed and monitored say the same thing about one paused speaker",
      (d["state"], monitored_state([SPK], snap("paused", 31), W30, NOW)[0]),
      ("off", "off"))
d2 = _music.decide_music(rec, snap("paused", 5), None, W30, NOW)
check("  …and inside the window, likewise (in use, not silent)",
      (d2["state"] != "off", monitored_state([SPK], snap("paused", 5), W30, NOW)[0]),
      (True, "on"))

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
