"""Confirmation-arrives journal bench — run: python3 tests/verdict_confirmed_bench.py

THE DEFECT (Dave, 13 Aug 2026, on Pro's Health page): the Master Log's
verdict row said "off → Watch Apple TV · unconfirmed" while the live room
row directly above it said "confirmed". BOTH WERE TRUE. The verdict journal
event is written AT TRANSITION TIME — for a commanded watch that is inside
the boot grace, before the display has lit, so `verified` is false. The
display confirms seconds later and the LIVE sensor moves on to verified —
but no journal event ever recorded that arrival, so history understates
forever and one screen shows a contradiction.

(This also closes register 120's open question: confirmation DOES arrive
for watch — later than the transition — and until this build the journal
had no way to say so. No watch confirmation was EVER journaled: the journal
only wrote on state CHANGE, and the verified flip changes no state.)

THE RULE PINNED HERE
--------------------
1. A verdict journaled UNVERIFIED gets exactly ONE follow-up "confirmed"
   journal event, the first sweep the SAME state reads verified — carrying
   the activity it confirms and what confirmed it.
2. Never again on the 2-second republishes (once per transition, ever).
3. NEVER for a verdict that was verified at transition time — there is
   nothing to correct.
4. Never for a state the room has already left unconfirmed.

Exercised by CALLING the code: the pure gate (confirm_due) directly, and
the full sweep through ActivityPublisher with a stub client + stub journal.
"""
import os
import sys
import time
import types

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import proos.ctlbridge as CB                                    # noqa: E402
from proos.ctlbridge import ActivityPublisher                   # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


# ── 1. the pure gate ───────────────────────────────────────────────────────
confirm_due = getattr(CB, "confirm_due", None)
check("confirm_due exists (the one gate for the confirmed event)",
      callable(confirm_due), True)

if callable(confirm_due):
    # the defect case: transition journaled unverified, then confirmation
    m = {}
    check("transition sweep itself never emits (the verdict row carries it)",
          confirm_due(m, "watch_apple_tv", False, True), False)
    check("still unverified -> nothing", confirm_due(m, "watch_apple_tv", False, False), False)
    check("confirmation ARRIVES -> emit exactly once",
          confirm_due(m, "watch_apple_tv", True, False), True)
    check("2s republish -> never again (once per transition)",
          confirm_due(m, "watch_apple_tv", True, False), False)
    # rule 3: verified at transition -> nothing to correct, ever
    m2 = {}
    check("verified-at-transition verdict never earns a follow-up",
          confirm_due(m2, "on", True, True), False)
    check("  and later republishes stay silent",
          confirm_due(m2, "on", True, False), False)
    # rule 4: the room moved on before confirmation came
    m3 = {}
    confirm_due(m3, "watch_apple_tv", False, True)
    check("moved on unconfirmed (new transition) -> the old wait is dropped",
          confirm_due(m3, "off", True, True), False)
    check("  and the new state never inherits it",
          confirm_due(m3, "off", True, False), False)

# ── 2. the full sweep, stub client + stub journal ──────────────────────────
DISP = "media_player.bedroom_tv"
ATV = "media_player.bedroom_apple_tv"
SCRIPT = "script.proos_bedroom_watch_apple_tv"
SENSOR = "sensor.proos_activity_bedroom"

PROJECT = {"areas": {
    "Bedroom": {"name": "Bedroom", "area_id": "bedroom", "kind": "tv",
                "committed": True, "display": DISP, "sources": [ATV],
                # 1078: a real committed record carries the inputs Pro set (the Bedroom's Apple TV is on HDMI 1); the
                # room's state now needs them to see the Apple TV on screen.
                "inputs": {ATV: "HDMI 1"},
                "audio": [], "speakers": []}}}


class FakeClient:
    def _req(self, method, path, payload=None):
        return {}

    def render_template(self, *_a, **_k):
        return "[]"

    def area_registry(self):
        return []


def make_activity():
    a = types.SimpleNamespace()
    a.key, a.source_eid = "watch_apple_tv", ATV
    a.route = {"select_source": "HDMI 1"}
    a.audio_witness = None
    a.provisional = False
    a.label = "Watch Apple TV"
    a.targets = [types.SimpleNamespace(entity_id=DISP)]
    # the source testifies only when its session is genuinely playing
    a.summary = lambda s: types.SimpleNamespace(
        ok=(s.get(ATV) or {}).get("state") == "playing")
    return a


def get_controller(_name):
    ctrl = types.SimpleNamespace()
    ctrl.activities = {"watch_apple_tv": make_activity()}
    ctrl._script_entity_for = lambda a: SCRIPT
    return ctrl


def snap(disp_on=False, atv_playing=False, fired_at=None):
    # fired_at is ABSOLUTE: the bench's sweeps are milliseconds apart, so a
    # relative "8s ago" would predate the room's off-settle and cmdstate
    # would rightly refuse to let the command claim the session.
    s = {DISP: {"state": ("on" if disp_on else "off"),
                "attributes": {"source": "HDMI 1"} if disp_on else {}},
         ATV: {"state": ("playing" if atv_playing else "off"),
               "attributes": {}},
         SENSOR: {"state": "off", "attributes": {}}}
    if fired_at is not None:
        s[SCRIPT] = {"state": "off",
                     "attributes": {"last_triggered": fired_at}}
    return s


def build():
    events = []
    CB._jrnl = types.SimpleNamespace(
        emit=lambda room, etype, data=None: events.append(
            {"room": room, "type": etype, "data": dict(data or {})}))
    pub = ActivityPublisher(FakeClient(),
                            types.SimpleNamespace(load=lambda: PROJECT),
                            get_controller, enabled=lambda: True,
                            witnesses={})
    return pub, events


def confirmed_events(events):
    return [e for e in events if e["type"] == "confirmed"]


# ── SCENARIO A — the reported defect, end to end ───────────────────────────
pub, events = build()
pub._sweep_rooms(snap())                 # settle darkness…
pub._sweep_rooms(snap())                 # …two sweeps agree: room is off
events.clear()

# the installer taps Watch Apple TV: script fires NOW, panel still booting
T_CMD = time.time()
pub._sweep_rooms(snap(fired_at=T_CMD))
verd = [e for e in events if e["type"] == "verdict"]
check("A: commanded watch inside boot grace journals the transition",
      len(verd), 1)
check("A:   and that verdict row is honestly unverified",
      verd[0]["data"].get("verified") if verd else None, False)
check("A:   no confirmed event yet — nothing has confirmed",
      confirmed_events(events), [])

# the panel lights and the source plays; display testimony settles in two
pub._sweep_rooms(snap(disp_on=True, atv_playing=True, fired_at=T_CMD))
pub._sweep_rooms(snap(disp_on=True, atv_playing=True, fired_at=T_CMD))
ce = confirmed_events(events)
check("A: confirmation ARRIVES -> ONE journal event to the room", len(ce), 1)
if ce:
    check("A:   in the room's own journal", ce[0]["room"], "bedroom")
    check("A:   naming the activity it confirms",
          ce[0]["data"].get("activity"), "watch_apple_tv")
    check("A:   and what confirmed it (power readback)",
          ce[0]["data"].get("witness"), "power")

# the 2-second republishes must never repeat it
pub._sweep_rooms(snap(disp_on=True, atv_playing=True, fired_at=T_CMD))
pub._sweep_rooms(snap(disp_on=True, atv_playing=True, fired_at=T_CMD))
check("A: republish sweeps never re-emit (once per transition)",
      len(confirmed_events(events)), 1)

# ── SCENARIO B — verified at transition: no follow-up, ever ────────────────
pub2, events2 = build()
pub2._sweep_rooms(snap())
pub2._sweep_rooms(snap())
events2.clear()
# display lights EXTERNALLY (no command): cs is on/external, confirmed True
pub2._sweep_rooms(snap(disp_on=True))
pub2._sweep_rooms(snap(disp_on=True))
pub2._sweep_rooms(snap(disp_on=True))
verd2 = [e for e in events2 if e["type"] == "verdict"]
check("B: the external-on verdict is verified at transition time",
      bool(verd2) and verd2[-1]["data"].get("verified"), True)
check("B: a verdict verified at transition NEVER gets a confirmed event",
      confirmed_events(events2), [])

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
