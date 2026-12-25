"""monitor.check_room must actually RUN. Run: python3 tests/monitor_check_bench.py

MOTIVATING FAILURE (live log, 4 Aug 2026, found while commissioning):

    [monitor] Family Room check failed: name 'asserted' is not defined

repeating every cycle. The 3 Aug deletion of the pre-reset "state drift"
branch removed the line that BOUND `asserted` but left two readers below
it, so every room health check raised NameError. The check never
completed — which is why Pro's system-state aura stayed lit even with
nothing wrong.

The wider lesson (registered): `import_shadow_bench` catches names that
are shadowed; nothing caught a name that was DELETED. A pure function
that raises on its normal path is invisible to a source-grep bench — it
has to be CALLED.

RULES PINNED
------------
* check_room() runs to completion on healthy, faulted and empty rooms
* it never raises — a monitor that dies takes the aura with it
* `asserted` is None in the state world (rooms claim only COMMANDED
  activities; nothing is asserted back at them)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos import monitor                                    # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


class _Dev:
    def __init__(self, entity, integration="apple_tv", name=None):
        self.entity = entity
        self.integration = integration
        self.name = name or entity
        self.tier = "certified"


class _Cluster:
    def __init__(self, devices):
        self.display = devices[0] if devices else None
        self.sources = devices[1:]
        self.audio = []


class _Client:
    def __init__(self, states):
        self._s = states

    def snapshot(self, eids):
        return {e: self._s[e] for e in eids if e in self._s}


class _Ctrl:
    """The smallest controller shape check_room reads."""
    def __init__(self, area, devices, states):
        self.area = area
        self.cluster = _Cluster(devices)
        self.activities = {}
        self.client = _Client(states)


TV = _Dev("media_player.family_room_tv", "samsungtv_smart", "Family Room TV")
ATV = _Dev("media_player.family_room_apple_tv", "apple_tv", "Family Room ATV")


def _run(ctrl):
    """Call it exactly the way the Monitor loop does, and report the
    exception rather than swallowing it — the live failure was swallowed
    into a log line for a day."""
    try:
        return monitor.check_room(ctrl), None
    except Exception as e:                                   # noqa: BLE001
        return None, e


# ── a healthy room ─────────────────────────────────────────────────────────
h, err = _run(_Ctrl("Family Room", [TV, ATV], {
    TV.entity: {"state": "on"}, ATV.entity: {"state": "idle"}}))
check("a healthy room CHECKS (this raised NameError live)", err, None)
check("…and returns a health object", h is not None, True)
if h is not None:
    check("…with a status", bool(getattr(h, "status", None)), True)
    check("…and asserted is None in the state world",
          getattr(h, "asserted", "MISSING"), None)
    check("…and the summary never trails an empty activity",
          str(getattr(h, "summary", "")).rstrip().endswith("·"), False)

# ── an empty room and a dead device: still must not raise ──────────────────
_, err2 = _run(_Ctrl("Empty", [], {}))
check("an empty room checks without raising", err2, None)

_, err3 = _run(_Ctrl("Bedroom", [TV], {TV.entity: {"state": "unavailable"}}))
check("a room with an unavailable device checks without raising", err3, None)

# ── source pin: every name the function reads is bound before use ──────────
_src = open(os.path.join(os.path.dirname(__file__), "..", "proos",
                         "monitor.py"), encoding="utf-8").read()
_body = _src[_src.index("def check_room"):_src.index("class Monitor")]
check("`asserted` is bound before it is read",
      _body.index("asserted = None") < _body.index("if asserted else"), True)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
