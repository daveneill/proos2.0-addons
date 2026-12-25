"""The 30-minute blindfold comes off — and the oldest RED row goes green.
Run: python3 tests/committed_unavailable_bench.py

STAGE 3 BUILD 1 (16 Aug 2026). HA announces a device unavailable within
seconds — its fastest, most native fact. ProOS's ONLY consumer of that fact
for committed devices (`committed_unavailable`, the oldest check in
healthmon) wrapped it in a 30-MINUTE threshold: a committed device could
vanish and the product stayed silent for half an hour. It was also the
Awareness Claims Matrix's row #1 — listed RED (no bench) since 9 Aug.
The whole-product audit called it "the day's failure in miniature".

WHAT REPLACES IT: the native reading, reported after a SHORT, DECLARED
confirmation window (UNAVAIL_SECS = 180 s — PATIENCE class, long enough to
ride out an HA restart's transients, seconds-scale not minutes-scale), and
the card SAYS what its window is, so the debounce is on the glass instead
of hidden in a constant.

DRIVEN — healthmon.scan() with a controlled clock, nothing reads source:
 1. a committed device going unavailable does not accuse instantly — the
    patience window is real
 2. sustained past the window -> the incident opens, and the window is
    SECONDS-scale (≤ 300 s) — this check is the deletion: it goes red on
    any future 30-minute regression
 3. the card states its own confirmation window — debounce on the glass
 4. a blip that recovers inside the window never accuses
 5. the device coming back clears the incident
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_cu_"))

from proos import netmap as _nm                                  # noqa: E402
_nm.load_registries = lambda *a, **k: ([], [], [])
from proos import healthmon as hm                                # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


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
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_cu2_"), "st.json")

SRC = "media_player.family_room_apple_tv"


class _Act:
    key = "watch_apple_tv"
    source_eid = SRC
    targets = []
    provisional = False


class _Ctrl:
    _record_fault = None
    activities = {"watch_apple_tv": _Act()}


class _Proj:
    @staticmethod
    def load():
        return {"areas": {"family_room": {
            "committed": True, "name": "Family Room", "area_id": "family_room",
            "sources": [{"entity": SRC}]}}}


def sweep(state):
    hm.scan({SRC: {"state": state, "attributes": {}}}, _Proj,
            lambda r: _Ctrl(), {})


def cards():
    return [i for i in hm.incidents() if i["kind"] == "committed_unavailable"]


def reset():
    hm._first_bad.clear()
    hm._open.clear()
    _T.now = 1_000_000.0


# 1 · the patience window is real
reset()
sweep("unavailable")
check("a committed device going unavailable does not accuse instantly",
      len(cards()), 0)

# 2 · sustained past the window -> the incident opens, in SECONDS not minutes
check("THE DELETION: the confirmation window is seconds-scale (≤ 300 s), "
      "never the 30-minute blindfold", hm.UNAVAIL_SECS <= 300)
check("  …and it is still a real window (> 30 s), not instant",
      hm.UNAVAIL_SECS > 30)
_T.now += hm.UNAVAIL_SECS + 1
sweep("unavailable")
check("sustained past the declared window -> the card opens",
      len(cards()), 1)

# 3 · the debounce is on the glass
check("the card states its own confirmation window",
      "confirm" in cards()[0]["cause"].lower()
      and str(int(hm.UNAVAIL_SECS)) in cards()[0]["cause"])

# 4 · a blip never accuses
reset()
sweep("unavailable")
_T.now += 30
sweep("playing")                       # back before the window elapsed
_T.now += hm.UNAVAIL_SECS + 5
sweep("playing")
check("a blip that recovers inside the window never accuses",
      len(cards()), 0)

# 5 · recovery clears
reset()
sweep("unavailable")
_T.now += hm.UNAVAIL_SECS + 1
sweep("unavailable")
check("(setup) the card is open", len(cards()), 1)
_T.now += 10
sweep("playing")
check("the device coming back clears the incident", len(cards()), 0)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
