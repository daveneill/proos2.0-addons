"""One health system, bounded — plan item 5, register 649.
Run: python3 tests/one_judge_per_device_bench.py

Three faults in how Health looked at the house, found by the 1 Oct audit:
  a. the health scan ran every 30th sweep, so a slow house waited minutes for it
  b. one room that could not be read aborted the scan — or silently reset its own
     pending timers, so a fault that kept happening never reached its window
  c. a watched device had TWO judges: the watcher (which asks the network and the
     controller) and committed_unavailable's own 180-second clock — so a resting
     display the watcher had rightly called standby still got an "unreachable" card

BEHAVIOUR, driven — healthmon.scan() and ActivityPublisher.sweep() with a
controlled clock; nothing reads source:
 1. a watched device the watcher calls FAULTED is a card at once, in the watcher's
    words, marked as the watcher's verdict
 2. a watched device the watcher calls STANDBY gets no card, however long
 3. a watched device the watcher is still deciding on (amber) gets no card yet
 4. the watcher coming back to standby clears the card
 5. an UNWATCHED device keeps this check's own window
 6. a room whose controller cannot be built does not reset its own pending timer —
    the fault still reaches its window
 7. …and does not close its open card (we did not look; nothing new is known)
 8. a room that throws mid-scan does not stop the next room being scanned
 9. the health scan runs on the wall clock: not again inside a minute however many
    sweeps, and again once a minute has passed
10. (register 653, rig T1c) the watcher watching a DIFFERENT entity of the same platform
    device (remote.x vs the room's media_player.x) is still that device's one judge
11. a device the watcher says has NO PATH because its own switch is down gets no card of
    its own — the gear card names it
"""
import os
import sys
import tempfile
import types

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_oj_"))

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
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_oj2_"), "st.json")

TV = "media_player.family_room_tv"
ATV = "media_player.office_apple_tv"


class _Act:
    def __init__(self, src):
        self.key = "watch"
        self.source_eid = src
        self.targets = []
        self.provisional = False


class _Ctrl:
    _record_fault = None

    def __init__(self, src):
        self.activities = {"watch": _Act(src)}


AREAS = {
    "family_room": {"committed": True, "name": "Family Room", "area_id": "family_room",
                    "sources": [{"entity": TV}]},
    "office": {"committed": True, "name": "Office", "area_id": "office",
               "sources": [{"entity": ATV}]},
}


class _Proj:
    @staticmethod
    def load():
        return {"areas": AREAS}


BROKEN = set()


def ctrl_for(room):
    if room in BROKEN:
        raise RuntimeError("record cannot be built")
    return _Ctrl(TV if room == "Family Room" else ATV)


WATCH = {}
hm.WATCHERS = lambda: {"items": [dict(entity=e, **v) for e, v in WATCH.items()]}


def sweep(tv="unavailable", atv="playing", snap=None):
    hm.scan(snap if snap is not None else
            {TV: {"state": tv, "attributes": {}}, ATV: {"state": atv, "attributes": {}}},
            _Proj, ctrl_for, {})


def cards(eid=None):
    return [i for i in hm.incidents() if i["kind"] == "committed_unavailable"
            and (eid is None or i.get("subject") == eid)]


def reset():
    hm._first_bad.clear()
    hm._open.clear()
    hm._room_ids.clear()
    BROKEN.clear()
    WATCH.clear()
    _T.now = 1_000_000.0


# 1 · faulted → at once, in the watcher's words
reset()
WATCH[TV] = {"status": "fault", "verdict": "integration",
             "guidance": "Family Room TV stopped answering its integration; the network still sees it."}
sweep()
c = cards(TV)
check("1 · a watched device the watcher faulted is a card at once", len(c), 1)
check("1 · …in the watcher's words", (c[0].get("cause") if c else ""),
      WATCH[TV]["guidance"])
check("1 · …marked as the watcher's verdict", (c[0].get("judged_by"), c[0].get("verdict")) if c else None,
      ("watcher", "integration"))

# 4 · watcher back to standby clears it
WATCH[TV] = {"status": "standby", "verdict": "standby"}
_T.now += 5
sweep()
check("4 · the watcher calling it standby clears the card", len(cards(TV)), 0)

# 2 · standby, however long
reset()
WATCH[TV] = {"status": "standby", "verdict": "standby"}
sweep()
_T.now += hm.UNAVAIL_SECS * 20
sweep()
check("2 · a resting display the watcher calls standby gets no card, however long",
      len(cards(TV)), 0)

# 3 · amber
reset()
WATCH[TV] = {"status": "amber", "verdict": "pending"}
sweep()
_T.now += hm.UNAVAIL_SECS + 1
sweep()
check("3 · still being decided by the watcher → no card yet", len(cards(TV)), 0)

# 5 · unwatched keeps its own window
reset()
sweep()
check("5 · an unwatched device does not accuse instantly", len(cards(TV)), 0)
_T.now += hm.UNAVAIL_SECS + 1
sweep()
check("5 · …and does past its own window", len(cards(TV)), 1)

# 6 · a room that cannot be built keeps its pending timer
reset()
sweep()                                          # timer starts
_T.now += hm.UNAVAIL_SECS - 10
BROKEN.add("Family Room")
sweep()                                          # room unreadable this pass
BROKEN.clear()
_T.now += 20
sweep()
check("6 · a pass that could not read the room does not reset its timer", len(cards(TV)), 1)

# 7 · …nor close its open card
BROKEN.add("Family Room")
_T.now += 5
sweep(tv="playing")
check("7 · a pass that could not read the room leaves its open card standing", len(cards(TV)), 1)
BROKEN.clear()
sweep(tv="playing")
check("7 · …and the next real look clears it", len(cards(TV)), 0)

# 8 · one room throwing does not stop the next
reset()
_orig_dead = hm._dead_state


def _boom(st):
    if st == "boom":
        raise ValueError("unreadable state")
    return _orig_dead(st)


hm._dead_state = _boom
try:
    sweep(tv="boom", atv="unavailable")
    _T.now += hm.UNAVAIL_SECS + 1
    sweep(tv="boom", atv="unavailable")
finally:
    hm._dead_state = _orig_dead
check("8 · a room that throws mid-scan does not stop the next room", len(cards(ATV)), 1)

# 10 · same device, different entity
REMOTE = "remote.family_room_tv"
_nm.load_registries = lambda *a, **k: ([], [{"id": "dev_tv"}],
                                       [{"entity_id": TV, "device_id": "dev_tv"},
                                        {"entity_id": REMOTE, "device_id": "dev_tv"}])
reset()
WATCH[REMOTE] = {"status": "standby", "verdict": "standby"}
sweep()
_T.now += hm.UNAVAIL_SECS * 3
sweep()
check("10 · the watcher on remote.x is the judge for the room's media_player.x (same device)",
      len(cards(TV)), 0)
WATCH[REMOTE] = {"status": "fault", "verdict": "offline", "guidance": "Family Room TV is off the network."}
_T.now += 5
sweep()
check("10 · …and its fault is the card, in its words",
      [c.get("cause") for c in cards(TV)], ["Family Room TV is off the network."])

# 11 · no path while the gear is down
reset()
WATCH[REMOTE] = {"status": "fault", "verdict": "no_path", "guidance": "no network path: Bedroom Switch is offline"}
hm._gear_down = ["Bedroom Switch"]
_orig_infra = hm._infra_check
hm._infra_check = lambda now, snap, seen: None        # keep the gear-down reading for this pass
try:
    sweep()
    _T.now += hm.UNAVAIL_SECS * 3
    sweep()
finally:
    hm._infra_check = _orig_infra
    hm._gear_down = []
check("11 · no path because its switch is down → no card of its own (the gear card names it)",
      len(cards(TV)), 0)
_nm.load_registries = lambda *a, **k: ([], [], [])

# 9 · wall clock in the sweep
from proos import ctlbridge as cb                                # noqa: E402

clock = {"t": 5000.0}
cb.time = types.SimpleNamespace(**{k: getattr(cb.time, k) for k in ("time", "sleep", "strftime", "localtime", "gmtime")
                                   if hasattr(cb.time, k)}, monotonic=lambda: clock["t"])


class Client:
    def _req(self, method, path, payload=None):
        if method == "GET" and path == "/api/states":
            return [{"entity_id": "light.x", "state": "on", "attributes": {}}]
        return {}

    def all_states(self):
        return [{"entity_id": "light.x", "state": "on", "attributes": {}}]

    def render_template(self, *_a, **_k):
        return "[]"

    def area_registry(self):
        return []


scans = []
p = cb.ActivityPublisher(Client(), types.SimpleNamespace(load=lambda: {"version": 1, "areas": {}}),
                         lambda a: None, enabled=lambda: True, witnesses={})
p.healthcheck = lambda snap: scans.append(clock["t"])
p._sweep_rooms = lambda snap: None
p._reconcile_published = lambda snap: None
p._sweep_host = lambda: None
p.sweep()
check("9 · the first sweep runs the health scan", len(scans), 1)
for _ in range(40):                       # 40 sweeps, 1 s apart: inside the minute
    clock["t"] += 1
    p.sweep()
check("9 · not again inside a minute, however many sweeps", len(scans), 1)
clock["t"] += 25
p.sweep()
check("9 · again once a minute has passed", len(scans), 2)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
