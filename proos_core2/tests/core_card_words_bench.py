"""Core's own words bench — run: python3 tests/core_card_words_bench.py

MOTIVATING FAILURE (Dave, 14 Aug 2026, register 147). The witness card I shipped
that morning read:

    "...bound to network traffic sensors that are no longer in Home Assistant.
     ...Turn the network integration's bandwidth sensors back on, then rebind
     under Systems > Network."

Two breaks in one sentence:

  1. **"Home Assistant" on the glass.** ProOS is white-label. The rule is old and
     absolute — no internal words on any surface (register 123, rule 13). Every
     other mention of those words in Core is a code COMMENT; the only two in text
     that reaches a screen were the two I wrote.
  2. **It named a control that does not exist.** Systems > Network has one
     control — Connect the controller — and it does not touch bandwidth sensors.
     Telling an installer to go and do something the product cannot offer is the
     Fix-now-that-does-nothing fault wearing different words.

WHY NOTHING CAUGHT IT: the no-internal-words rule was benched on pro.html and
dashboard.html — the SURFACES — and never on Core, which is where the sentences
are actually written. A rule enforced on the display but not on the author is
not enforced. This bench closes that: it reads Core's card text, statically and
by CALLING the composer, and fails on any internal word.

SCOPE, STATED: this pins Core's LITERAL card wording. Card text that interpolates
a runtime entity id (check #5's "%s has no traffic witness bound") is the known,
separate item — Dave's "fix 2", not yet ordered — and is listed in KNOWN_ID_TEXT
below so it is a recorded decision rather than a silent pass.
"""
import os
import re
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_words_"))

from proos import netmap as _nm                                  # noqa: E402
_nm.load_registries = lambda *a, **k: ([], [], [])
from proos import healthmon as hm                                # noqa: E402

SRC = open(os.path.join(HERE, "..", "proos", "healthmon.py"),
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


# ── 1 · the words that must never reach a screen ───────────────────────────
BANNED = ["Home Assistant", "HomeAssistant", "home assistant", "hass",
          "config entry", "entity_id"]

# Card text = every "title"/"cause" value in the incident dicts. Comments and
# docstrings are Core talking to itself and are none of this bench's business.
card_text = []
for m in re.finditer(r'"(?:title|cause)":\s*((?:"[^"]*"\s*(?:%[^,\n]*)?\n?\s*)+)',
                     SRC):
    card_text.append(m.group(1))
blob = "\n".join(card_text)
check("card text was found to check", len(card_text) > 5)

for w in BANNED:
    check("no card says %-16r (white-label rule)" % w,
          w.lower() in blob.lower(), False)

# The composed helper strings are card text too (they are pasted into `cause`).
helpers = SRC[SRC.index("def _friendly"):SRC.index("def _ensure")]
for w in BANNED:
    check("…nor do the phrase helpers: %-16r" % w,
          w.lower() in helpers.lower(), False)


# ── 2 · the card must not send the installer to a control that isn't there ──
# The witness card named "Systems > Network" as the place to rebind. That page
# has no such control. A card may name a place ONLY if ProOS puts a control
# there; until it does, it says what is wrong and stops.
check("no card directs the installer to rebind under Systems > Network",
      bool(re.search(r"rebind under Systems", blob)), False)


# ── 3 · CALLED, not just read: compose the real card and inspect its words ──
class _T:
    now = 1_000_000.0

    @staticmethod
    def time():
        return _T.now


class _J:
    @staticmethod
    def emit(*a, **k):
        pass

    @staticmethod
    def broadcast(*a, **k):
        pass


hm.time = _T
hm.journal = _J
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_cw_"), "st.json")

SNAP = {"media_player.lr_shield_2": {"state": "off", "attributes":
                                     {"friendly_name": "Living Room Shield"}},
        "media_player.lr_shield": {"state": "off", "attributes":
                                   {"friendly_name": "Living Room Shield"}}}
WIT = {"media_player.lr_shield": {"sensors": ["sensor.gone"], "min": 0.25}}

seen = set()
hm._witness_integrity(seen, SNAP, WIT, {"media_player.lr_shield_2"})
cards = [i for i in hm.incidents() if i["kind"] == "witness_broken"]
check("the card composes", len(cards), 1)
words = (cards[0].get("title") or "") + " " + (cards[0].get("cause") or "")
for w in BANNED:
    check("the LIVE card says %-16r nowhere" % w, w.lower() in words.lower(),
          False)
check("…and no entity id rides it either",
      ("media_player." in words) or ("sensor." in words), False)
check("…it still names the device in the home's own words",
      "Living Room Shield" in words)

# An unknown device still gets a human phrase, never a blank or an id.
check("a device Core can no longer see is described, not named by id",
      "media_player." in hm._friendly({}, "media_player.ghost"), False)
check("…and the phrase is not empty", len(hm._friendly({}, "x")) > 8)

# ── recorded, not silently passed ──────────────────────────────────────────
KNOWN_ID_TEXT = ["missing_witness", "frozen_session", "link_unstable",
                 "committed_unavailable"]
check("the cards that still interpolate a runtime id are LISTED, not forgotten",
      all(('"kind": "%s"' % k) in SRC for k in KNOWN_ID_TEXT))

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
