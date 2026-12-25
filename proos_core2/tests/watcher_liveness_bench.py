"""
Watcher liveness bench (W3) — run: python3 tests/watcher_liveness_bench.py

THE HOLE (audit, 9 Aug 2026 — ProOS_Awareness_Full_Audit_2026-08-09.md §1a):
the watcher is the layer whose "31 devices watched · 31 two-signal" the Health
page shows — and it EXEMPTED every power_aware watch (all media/display/audio)
from the reachability probe: "off + unreachable is a normal resting state".
Two gates enforced it:
  1. healthy path:   `if spec and not pa` — a pa device at "off" is healthy,
     probe never consulted;
  2. unhealthy path: `if pa and reachable is not True` -> STANDBY — even an
     UNAVAILABLE pa device whose witness said GONE was filed as resting.
So the second signal was BOUND for the AV class but never CONSULTED, and Dave's
dead switch produced "All Systems Normal". The count was truthful; the implied
claim was false.

THE RULE THIS PINS (Dave's ruling: prove it with confirmed evidence):
  * pa device, ANY state, witness GONE (debounced)  -> FAULT, verdict offline
  * pa device, off, witness PRESENT                 -> OK (a normal off room)
  * pa device, off, NO witness / unknown            -> exactly as before
    (fail open — never invent a fault without evidence)
  * pa device, UNAVAILABLE, no witness / unknown    -> FAULT, verdict "unavailable" (register 1019, Dave 26 Oct:
    the platform's own word — it used to be filed as a calm standby)
  * pa device, unavailable, witness PRESENT         -> integration-wedged
    (the existing two-signal wedge case, unchanged)
  * always-on devices                               -> unchanged
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos.watcher import Watcher, OK, FAULT, STANDBY, PENDING  # noqa: E402
from proos.watcher import V_OFFLINE, V_INTEGRATION              # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


class Client:
    def __init__(self):
        self.states = {}

    def snapshot(self, eids):
        return {e: {"state": self.states[e]} for e in eids if e in self.states}


def mk(power_aware=True, spec=True, kind="media"):
    """A watcher with one Shield-shaped watch + a controllable clock."""
    c = Client()
    t = {"now": 1000000.0}
    w = {"name": "Bedroom Shield", "kind": kind,
         "entity": "media_player.bedroom_shield",
         "healthy_when": "available", "ignore_states": [],
         "fault_after": 30, "platform": "androidtv_remote",
         "guidance": "g", "guidance_wedged": "gw"}
    if power_aware:
        w["power_aware"] = True
    if spec:
        w["reach"] = {"sensor": "device_tracker.shield_bedroom"}
    watcher = Watcher(c, watches=[w], now=lambda: t["now"])
    return watcher, c, t


def run(watcher, c, t, state, tracker, seconds, step=10):
    c.states["media_player.bedroom_shield"] = state
    if tracker is not None:
        c.states["device_tracker.shield_bedroom"] = tracker
    end = t["now"] + seconds
    watcher.tick()
    while t["now"] < end:
        t["now"] += step
        watcher.tick()
    return watcher._rt["media_player.bedroom_shield"]


# ── 1 · THE SWITCH TEST: off + witness gone -> FAULT offline, past debounce ──
w, c, t = mk()
rt = run(w, c, t, "off", "not_home", 60)
check("pa device off + witness GONE (debounced) -> FAULT", rt.status, FAULT)
check("  verdict is offline (genuinely down)", rt.verdict, V_OFFLINE)
item = [i for i in w.report()["items"]][0]
check("  the Health item is a red fault", item["status"], "fault")
check("  and the report's overall is not ok", w.report()["status"] == OK, False)

# ── 2 · the normal off room: off + witness PRESENT -> OK, silent ────────────
w, c, t = mk()
rt = run(w, c, t, "off", "home", 60)
check("pa device off + witness PRESENT -> OK (no false alarm)", rt.status, OK)

# ── 3 · fail open: off with NO witness bound stays exactly as before ────────
w, c, t = mk(spec=False)
rt = run(w, c, t, "off", None, 60)
check("pa device off + NO witness -> OK (fail open, never invent)", rt.status, OK)

# ── 4 · the existing wedge case is unchanged: unavailable + witness PRESENT ─
w, c, t = mk()
rt = run(w, c, t, "unavailable", "home", 60)
check("pa unavailable + witness PRESENT -> FAULT", rt.status, FAULT)
check("  verdict integration (wedged, device itself fine)", rt.verdict, V_INTEGRATION)

# ── 5 · unavailable + witness UNKNOWN is the PLATFORM'S unavailable (register 1019) ──
# RE-PINNED to Dave's ruling, 26 Oct ("Yes" — show what the platform says). This line used to pin STANDBY: the
# platform said unavailable, nothing else answered, and ProOS filed it as calm resting — a judgement no reading made.
# It is not "invented dead" either: the verdict says only what the platform said.
w, c, t = mk()
c.states["device_tracker.shield_bedroom"] = "unknowable"   # neither up nor down
rt = run(w, c, t, "unavailable", "unknowable", 60)
check("pa unavailable + witness UNKNOWN -> FAULT, not a calm standby (1019)", rt.status, FAULT)
check("  …verdict 'unavailable' — the platform's word, not 'offline'", rt.verdict, "unavailable")
w, c, t = mk(spec=False)
rt = run(w, c, t, "unavailable", None, 60)
check("pa unavailable + NO witness bound -> FAULT 'unavailable' too (1019)", (rt.status, rt.verdict), (FAULT, "unavailable"))

# ── 6 · recovery: witness comes back, device answers again -> OK ────────────
w, c, t = mk()
run(w, c, t, "off", "not_home", 60)
rt = run(w, c, t, "off", "home", 20)
check("witness returns -> the fault clears", rt.status, OK)

# ── 7 · debounce: a tracker blip shorter than fault_after never faults ──────
w, c, t = mk()
rt = run(w, c, t, "off", "not_home", 20)          # 20s < fault_after 30s
check("a short witness blip stays sub-fault (amber at worst)",
      rt.status in (PENDING, OK), True)

# ── 8 · DISPLAYS ARE A CLASS APART (Dave, 9 Aug): "normal TVs — MAC/WoL is
#     used to turn them on, the network is off in standby." A panel that is
#     off AND gone from the network is RESTING, not dead — red-faulting every
#     switched-off TV is the alert-spam failure mode this product exists to
#     avoid. The witness still rules the panel everywhere else:
#       display off + witness GONE      -> OK (normal standby, calm)
#       display unavailable + GONE      -> FAULT offline (the dead-lamp shape)
#       display believed-on + GONE      -> FAULT (the wedge/believed-on case)
w, c, t = mk(kind="display")
rt = run(w, c, t, "off", "not_home", 60)
check("display off + witness GONE -> OK (panels leave the network in standby)",
      rt.status, OK)
w, c, t = mk(kind="display")
rt = run(w, c, t, "unavailable", "not_home", 60)
check("display UNAVAILABLE + witness GONE -> still a FAULT", rt.status, FAULT)
check("  verdict offline", rt.verdict, V_OFFLINE)
w, c, t = mk(kind="display")
rt = run(w, c, t, "on", "not_home", 60)
check("display believed-ON + witness GONE -> still a FAULT", rt.status, FAULT)
# and the always-on classes keep the strict rule
w, c, t = mk(kind="audio")
rt = run(w, c, t, "off", "not_home", 60)
check("audio off + witness GONE stays a FAULT (always-on class)", rt.status, FAULT)

# ── 9 · LIGHTING (REVERSED 27 Oct, register 1025 — the rule below is history; the first check now pins a FAULT) (Dave, 9 Aug): "smart bulbs can
#     still be physically switched off at the wall or the lamp itself." Cutting
#     wall power kills the bulb's radio entirely -> unavailable + witness gone,
#     the EXACT shape of a dead device — and it happens every day, on purpose.
#     The evidence cannot tell wall-switch from failure, so the honest, calm
#     answer is "no power" (standby), never a red fault. The state stays
#     visible (Health pill + Assist device_liveness), so nothing is hidden —
#     it just isn't an alarm. The witness still rules everywhere else:
# REGISTER 1025 — RE-PINNED: Dave reversed the 9 Aug lighting rule on 27 Oct ("report what the platform reports from
# the integration"). This line used to pin STANDBY; a lamp switched off at its own switch and a failed bulb read the
# same to the platform, and telling them apart is Assist's job with the integration and network tools, when asked.
w, c, t = mk(kind="lighting")
rt = run(w, c, t, "unavailable", "not_home", 60)
check("lighting UNAVAILABLE + witness GONE -> FAULT, what the platform reports (1025)", rt.status, FAULT)
check("  verdict offline — its own connection reading says it left the network", rt.verdict, V_OFFLINE)
w, c, t = mk(kind="lighting")
rt = run(w, c, t, "unavailable", "home", 60)
check("lighting UNAVAILABLE + witness PRESENT -> FAULT (wedged, bulb has power)",
      rt.status, FAULT)
check("  verdict integration", rt.verdict, V_INTEGRATION)
w, c, t = mk(kind="lighting")
rt = run(w, c, t, "on", "not_home", 60)
check("lighting believed-ON + witness GONE -> still a FAULT (contradiction)",
      rt.status, FAULT)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
