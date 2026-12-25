"""A device that does not exist is NOT a broken device — and the mirror
is named to the model that holds it.
Run: python3 tests/no_such_entity_bench.py

FOUND LIVE ON DAVE'S BOX (16 Aug 2026), read through the bridge before
believing anyone: Assist said "the Sonos in the Office is currently
unavailable" TWICE. The box's own registry says ZERO media_players are
unavailable — the Office Sonos (media_player.office_office, platform
sonos) was paused. Core 1.0.473 running, stream seeded, MCP mirror
connected with 78 tools.

MEASURED CAUSE — one word doing two jobs. `snapshot()` answers
"unavailable" for BOTH:
  * an entity that EXISTS and whose integration reports unavailable
    (a real dead device), and
  * an entity that IS NOT ON THIS BOX AT ALL (a guessed or stale id).
The model asked about an id the house doesn't have, was told
"unavailable", and reported a healthy Sonos as broken. It could not
have known better: the reading itself was ambiguous. Dave's law —
"if it was reading actual not virtual it would not be able to be
wrong" — broken by an overloaded word, not by a rule.

SECOND HALF, same fault line: the mirror's 78 tools were IN the
model's hand (register 218) and the doctrine never said so, so it kept
answering from the narrow ProOS reads and stopped at the first dead
end instead of looking. Dave: "go look for an alternative."

DRIVEN — the real snapshot paths and the real state shaper:
 1. REST: an id the box does NOT have is marked missing
 2. REST: an id the box HAS, reporting unavailable, is NOT missing —
    a dead device is still a dead device
 3. stream: the same two answers from the live cache
 4. the model-facing shaper says NO SUCH ENTITY in words, and never
    the word that means broken
 5. …while a real unavailable device still reads unavailable
 6. internal callers are UNCHANGED: the raw snapshot still carries
    state "unavailable" for a missing id, so no watcher changes its
    mind (compatibility pinned deliberately)
PINNED (doctrine text):
 7. the doctrine NAMES the platform's own tools and tells the model to
    look with them when a ProOS tool cannot answer
 8. …and forbids reporting a device broken from an id it guessed
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_nse_"))

from proos import assist as _assist                              # noqa: E402
from proos.live_ha import RestHAClient                           # noqa: E402
from proos.ha_stream import HaStream                             # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


REAL = [
    {"entity_id": "media_player.office_office", "state": "paused",
     "attributes": {"friendly_name": "Office"}},
    {"entity_id": "media_player.dead_amp", "state": "unavailable",
     "attributes": {"friendly_name": "Dead Amp"}},
]

# 1-2 · the REST path
c = RestHAClient("home", "http://x", "t")
c._req = lambda m, p, d=None: REAL if p == "/api/states" else {}
snap = c.snapshot(["media_player.office_office", "media_player.dead_amp",
                   "media_player.sonos_office"])
check("REST: an id the box does NOT have is marked missing",
      snap["media_player.sonos_office"].get("missing"), True)
check("REST: a real unavailable device is NOT missing",
      (snap["media_player.dead_amp"]["state"],
       snap["media_player.dead_amp"].get("missing")),
      ("unavailable", False))
check("  …and a live device is untouched",
      snap["media_player.office_office"]["state"], "paused")

# 3 · the stream path
s = HaStream("http://x:8123", "t")
s._seed(REAL)
s._connected = True
import time as _t                                                # noqa: E402
s._last_rx = _t.time()
ssnap = s.snapshot(["media_player.office_office", "media_player.sonos_office",
                    "media_player.dead_amp"])
check("stream: the same two answers from the live cache",
      (ssnap["media_player.sonos_office"].get("missing"),
       ssnap["media_player.dead_amp"].get("missing"),
       ssnap["media_player.office_office"]["state"]),
      (True, False, "paused"))

# 4-5 · the model-facing shaper
gone = _assist._slim_state(snap["media_player.sonos_office"])
check("the shaper says NO SUCH ENTITY in words",
      (gone.get("state"), gone.get("missing"),
       "no such entity" in str(gone.get("note", "")).lower()),
      (None, True, True))
check("  …and never the word that means broken",
      "unavailable" in str(gone).lower(), False)
dead = _assist._slim_state(snap["media_player.dead_amp"])
check("a real unavailable device still reads unavailable",
      (dead.get("state"), dead.get("missing")), ("unavailable", None))

# 6 · internal callers unchanged (compatibility, deliberate)
check("the RAW snapshot still says 'unavailable' for a missing id — no "
      "watcher changes its mind",
      snap["media_player.sonos_office"]["state"], "unavailable")

# 7-8 · the doctrine names the mirror
doc = _assist._system_doctrine({"id": "o", "is_owner": True}, "Home")
low = doc.lower()
# The pin names the CONCRETE thing the model must reach for (the ha_
# prefix) — a first spelling checked only the prose and survived a
# mutation that gutted the opening sentence.
check("the doctrine NAMES the platform's own tools and says to LOOK",
      ("platform's own tools" in low and "ha_" in low
       and "not a last resort" in low), True)
check("  …and forbids calling a device broken from a guessed id",
      ("no such entity" in low or "does not exist" in low), True)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
