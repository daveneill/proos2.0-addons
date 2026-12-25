"""An answered "off" is not a dead session — the disagreement goes on the glass.
Run: python3 tests/frozen_offtraffic_bench.py

STAGE 3 BUILD 3 (16 Aug 2026). Census H16: `frozen_session` counted "off"
as a dead state, so a console or streamer in standby pulling an overnight
OS update at more than 0.25 MB/s — while honestly reporting "off" — earned
a CRITICAL "integration session frozen" card claiming "the device is
alive; the integration's session is dead" (false: the integration had just
answered), and an automatic reload of a healthy integration when auto-heal
was armed.

THE SPLIT THAT REPLACES THE RULE:
- link DEAD (unavailable/unknown/absent) + traffic  -> frozen_session,
  critical, reload, auto-heal. The claim is TRUE: the session is gone
  while the device demonstrably lives. Unchanged, pinned here.
- "off" + traffic -> a READINGS-DISAGREE card (off_with_traffic, warning):
  both readings stated, the witness threshold stated, the two possible
  explanations named WITHOUT choosing (a background update, or a session
  lost mid-use reporting a phantom off), a reload offered as a BUTTON —
  and never fired automatically. ProOS cannot tell the two apart and says
  so, which is the law.

The Apple TV's real 2 Aug wedge (phantom "off" mid-playback) stays visible
to the installer through the new card; the overnight-update lie dies.

DRIVEN — healthmon.scan with a controlled clock:
 1. unavailable + traffic sustained -> frozen_session, critical (unchanged)
 2. "off" + traffic sustained -> NO frozen_session
 3.   …an off_with_traffic warning instead: readings, threshold, honesty
 4. AUTO_HEAL armed: off+traffic NEVER auto-reloads (the update protection)
 5. AUTO_HEAL armed: unavailable+traffic still reloads (unchanged)
 6. off + traffic under the threshold -> nothing at all
 7. traffic stopping clears the disagree card
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_ot_"))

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


class _Client:
    def __init__(self):
        self.calls = []

    def _req(self, method, path, data=None):
        self.calls.append((method, path, dict(data or {})))
        return {}

    def reloads(self):
        return [c for c in self.calls if "reload_config_entry" in c[1]]


hm.time = _T
hm.journal = _J
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_ot2_"), "st.json")

SRC = "media_player.family_room_apple_tv"
RATE = "sensor.apple_tv_family_room_data_rate_2"
WIT = {SRC: {"sensors": [RATE], "min": 0.25}}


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


def sweep(state="off", rate=1.5):
    hm.scan({SRC: {"state": state, "attributes": {}},
             RATE: {"state": str(rate), "attributes": {}}},
            _Proj, lambda r: _Ctrl(), WIT)


def kind(k):
    return [i for i in hm.incidents() if i["kind"] == k]


def reset(auto=False):
    hm._first_bad.clear()
    hm._open.clear()
    hm.AUTO_HEAL = auto
    hm.CLIENT = _Client()
    _T.now = 1_000_000.0
    import proos.sessmon as _sm
    hm._sess.clear() if hasattr(hm, "_sess") else None


# 1 · the true frozen session is unchanged
reset()
sweep("unavailable")
_T.now += hm.FROZEN_SECS + 1
sweep("unavailable")
check("link-dead + traffic sustained -> frozen_session, unchanged",
      len(kind("frozen_session")), 1)
check("  …critical, with the reload action",
      (kind("frozen_session")[0]["severity"],
       kind("frozen_session")[0]["actions"][0]["kind"]),
      ("critical", "reload"))

# 2-3 · "off" + traffic: the disagreement goes on the glass, honestly
reset()
sweep("off")
_T.now += hm.FROZEN_SECS + 1
sweep("off")
check("'off' + traffic NEVER opens frozen_session — an answered off is a "
      "live session", len(kind("frozen_session")), 0)
cards = kind("off_with_traffic")
check("  …a readings-disagree card opens instead", len(cards), 1)
check("  …warning, not critical", cards[0]["severity"], "warning")
c = cards[0]["cause"]
check("  …it states BOTH readings and the threshold",
      "off" in c and "1.50" in c and "0.25" in c)
check("  …and admits what ProOS cannot tell, without choosing",
      "cannot tell" in c)
check("  …the reload is offered as a button",
      cards[0]["actions"][0]["kind"], "reload")

# 4 · the update protection: never an automatic reload for an answered off
reset(auto=True)
sweep("off")
_T.now += hm.FROZEN_SECS + 1
sweep("off")
check("AUTO_HEAL armed: off+traffic NEVER auto-reloads a healthy "
      "integration", len(hm.CLIENT.reloads()), 0)

# 5 · the true frozen session still heals
reset(auto=True)
sweep("unavailable")
_T.now += hm.FROZEN_SECS + 1
sweep("unavailable")
check("AUTO_HEAL armed: link-dead + traffic still reloads (unchanged)",
      len(hm.CLIENT.reloads()), 1)

# 6 · under the threshold: nothing
reset()
sweep("off", rate=0.1)
_T.now += hm.FROZEN_SECS + 1
sweep("off", rate=0.1)
check("off + traffic under the witness threshold -> nothing at all",
      len(kind("off_with_traffic")) + len(kind("frozen_session")), 0)

# 7 · traffic stopping clears the card
reset()
sweep("off")
_T.now += hm.FROZEN_SECS + 1
sweep("off")
check("(setup) the disagree card is open", len(kind("off_with_traffic")), 1)
_T.now += 10
sweep("off", rate=0.0)
check("traffic stopping clears the disagree card",
      len(kind("off_with_traffic")), 0)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
