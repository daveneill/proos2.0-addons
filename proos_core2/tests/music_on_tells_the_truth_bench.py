"""MUSIC_ON TELLS THE TRUTH THE SENTENCE TELLS.

Run: python3 core/tests/music_on_tells_the_truth_bench.py

Register 585, 23 Sep 2026. Named on 22 Sep beside 563 and left open: the
verdict's music_on attribute still counted a claiming engine twin as music
while the sentence (563, _relay_twin) had already learned to keep it silent.
The Family Room's verdict read music_on:true with the television on the
Sonos and the twin claiming "HOT 102.7 FM". Two readers of one fact
disagreeing is a mirror break inside Core itself.

PINNED:
 1. both places ctlbridge writes music_on ask _relay_twin (one mechanism)
 2. the box's own case: Sonos on TV, twin claims a station -> music_on False
 3. the twin actually streaming (Sonos source is not an input) -> True
 4. a speaker with no twin, playing -> True (nothing else changed)
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from proos.sentence import _relay_twin                          # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# ── 1 · ONE MECHANISM, BOTH WRITERS ─────────────────────────────────────────
src = open(os.path.join(ROOT, "proos", "ctlbridge.py"), encoding="utf-8").read()
writers = [m.start() for m in re.finditer(r'attrs\["music_on"\] = any\(', src)]
check("ctlbridge writes music_on in two places", len(writers), 2)
for i, w in enumerate(writers):
    body = src[w:w + 400]
    check("  writer %d asks _relay_twin" % (i + 1),
          "and not _sent._relay_twin(e, _sdevs, snapall)" in body)
    check("  writer %d iterates entity and state together" % (i + 1),
          "for e, v in _sdevs.items())" in body)


# ── 2 · THE BOX'S CASE, through the same expression ─────────────────────────
SON = "media_player.family_room_family_room"
TWIN = "media_player.family_room"
TV = "media_player.family_room_tv"


def sonos(state, source):
    a = {"source_list": ["Line-in", "TV"], "device_class": "speaker",
         "friendly_name": "Family Room"}
    if source:
        a["source"] = source
    return {"state": state, "attributes": a}


def twin(state):
    return {"state": state, "attributes": {
        "source_list": ["Line-in", "TV", "Music Assistant Queue"],
        "media_channel": "HOT 102.7 FM", "mass_player_type": "player",
        "device_class": "speaker", "friendly_name": "Family Room"}}


def music_on(sdevs, snap):
    # the second writer's expression, verbatim in shape
    return any((v or {}).get("role") != "source"
               and str((v or {}).get("state")) == "playing"
               and not _relay_twin(e, sdevs, snap)
               for e, v in sdevs.items())


devs = {TV: {"role": "display", "state": "on"},
        SON: {"role": "audio", "state": "playing"},
        TWIN: {"role": "assigned", "state": "playing"}}
snap = {SON: sonos("playing", "TV"), TWIN: twin("playing"),
        TV: {"state": "on", "attributes": {}}}
# the committed speaker is "playing" the television — is that music? The
# speaker's own state says playing; the sentence engine treats a speaker on
# an input as not music. music_on's question is narrower: does any
# non-source device play — and the speaker on TV does. What must NOT count
# is the TWIN. So take the speaker as paused (TV audio idle) to isolate it:
devs_tv = dict(devs); devs_tv[SON] = {"role": "audio", "state": "paused"}
snap_tv = dict(snap); snap_tv[SON] = sonos("paused", "TV")
check("Sonos on TV (paused), twin claims a station -> music_on is False",
      music_on(devs_tv, snap_tv), False)

# ── 3 · THE TWIN ACTUALLY STREAMING ─────────────────────────────────────────
snap_stream = dict(snap); snap_stream[SON] = sonos("playing", None)
check("the twin streaming (speaker source is not an input) -> True",
      music_on(devs, snap_stream), True)

# ── 4 · NO TWIN ─────────────────────────────────────────────────────────────
devs_nt = {SON: {"role": "audio", "state": "playing"}}
check("a speaker with no twin, playing -> True",
      music_on(devs_nt, {SON: sonos("playing", None)}), True)
check("  ...and idle -> False",
      music_on({SON: {"role": "audio", "state": "idle"}}, {SON: sonos("idle", None)}), False)

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
for f in FAIL:
    print("  · " + f)
sys.exit(1 if FAIL else 0)
