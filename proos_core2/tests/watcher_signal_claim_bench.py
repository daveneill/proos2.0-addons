"""What Core is entitled to CLAIM about a second signal.
Run: python3 tests/watcher_signal_claim_bench.py

AUDIT FINDING A-1/A-3 (15 Aug 2026), the Core half. Health showed
"16 devices watched · 16 two-signal" and Dave, reading his own product:
*"I don't believe a word of it."*

The number came from `has_signal`, which is `bool(self._reach_spec(w))` — a
second signal is BOUND. **A binding is a wire. A wire is not a witness.** The
register already records this exact class going wrong once: *"31 two-signal was
displayed while three of those devices were unreachable"* (8 Aug). The fix then
made the count *consulted*; it did not stop the count claiming devices whose
signal had never opened its mouth.

`report()` now serves `signal`, and the surface counts THAT:

    confirmed  the second signal has TESTIFIED — it resolved to reachable
               True or False. Only this earns "confirmed two ways".
    silent     bound, but it has never answered. The wedge test cannot run;
               this device is watched on state alone and must say so.
    none       nothing bound. Honest, and visible.

WHY IT IS THE LIVE READING AND NOT A STICKY FLAG
------------------------------------------------
A witness that has gone quiet stops counting the moment it goes quiet. A
"it worked once" flag would let the number drift back into fiction, which is
precisely how 8 Aug happened. That behaviour is pinned below (check 4) —
if anyone ever makes this sticky to make a screen look tidier, this bench
goes red.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos.watcher import Watcher  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


ENT = "media_player.bedroom_shield"
TRK = "device_tracker.shield_bedroom"


class Client:
    def __init__(self):
        self.states = {}

    def snapshot(self, eids):
        return {e: {"state": self.states[e]} for e in eids if e in self.states}


def mk(spec=True):
    c = Client()
    t = {"now": 1_000_000.0}
    w = {"name": "Bedroom Shield", "kind": "media", "entity": ENT,
         "healthy_when": "available", "ignore_states": [], "fault_after": 30,
         "platform": "androidtv_remote", "power_aware": True,
         "guidance": "g", "guidance_wedged": "gw"}
    if spec:
        w["reach"] = {"sensor": TRK}
    return Watcher(c, watches=[w], now=lambda: t["now"]), c, t


def signal(watcher):
    return watcher.report()["items"][0]["signal"]


# ── 1 · never ticked: bound, but nothing has testified ─────────────────────
w, c, t = mk()
check("a bound signal that has not yet answered is NOT confirmed",
      signal(w), "silent")
check("  …though the binding itself is still reported honestly",
      w.report()["items"][0]["has_signal"], True)

# ── 2 · the witness speaks: NOW it is confirmed ────────────────────────────
c.states[ENT] = "off"
c.states[TRK] = "home"
w.tick()
check("the witness answers 'home' -> confirmed", signal(w), "confirmed")

# a witness that answers GONE has still testified — it is confirmed evidence,
# and it is what turns "off" into a fault. Absence of the DEVICE is not
# absence of the WITNESS.
w2, c2, t2 = mk()
c2.states[ENT] = "off"
c2.states[TRK] = "not_home"
w2.tick()
check("a witness that answers 'not_home' has ALSO testified -> confirmed",
      signal(w2), "confirmed")

# ── 3 · nothing bound: state-only, and it says so ──────────────────────────
w3, c3, t3 = mk(spec=False)
c3.states[ENT] = "off"
w3.tick()
check("no second signal bound -> 'none', never counted as confirmed",
      signal(w3), "none")

# ── 4 · A WITNESS THAT GOES QUIET STOPS COUNTING (the 8 Aug failure) ───────
# The tracker entity disappears from HA — deleted, renamed, integration
# unloaded. It resolves to neither up nor down. The claim must retreat.
del c.states[TRK]
c.states[ENT] = "off"
t["now"] += 10
w.tick()
check("THE 8 AUG FAILURE: a witness that goes quiet is no longer 'confirmed'",
      signal(w), "silent")
check("  …and the binding is still shown, so the installer can go and fix it",
      w.report()["items"][0]["has_signal"], True)

# and it comes back when the witness does
c.states[TRK] = "home"
t["now"] += 10
w.tick()
check("  …the claim returns when the witness does", signal(w), "confirmed")

# ── 5 · A-6 · AN "I DON'T KNOW" IS NOT "THE DEVICE IS GONE" ───────────────
# RULED BY DAVE, 16 AUG. This block previously pinned the OPPOSITE — it
# recorded, deliberately and in his words, that a tracker saying `unknown` was
# read as GONE, so that changing it would have to be a decision rather than a
# drift. It was decided. The pin is rewritten to the new law, not weakened:
# every check below is stricter than the one it replaces.
#
# WHY IT MATTERED, MEASURED ON HIS OWN BOX: all 111 device trackers come from
# ONE UniFi config entry, and ProOS prefers that controller's view over a TCP
# probe for every watched device. One entry unloading — reboot, firmware,
# expired sign-in — took every witness in the house to `unavailable` in the
# same instant, and the old reading turned that into a red OFFLINE fault on
# every television, each telling him to check a power cable nobody had touched.
#
# `not_home` is still evidence. `unavailable` and `unknown` are silence.
c.states[TRK] = "unknown"
t["now"] += 10
w.tick()
check("a tracker saying 'unknown' has testified to NOTHING", signal(w),
      "silent")
check("  …it does NOT read as 'the device is gone'",
      w.report()["items"][0]["reachable"], None)

c.states[TRK] = "unavailable"
t["now"] += 10
w.tick()
check("an UNAVAILABLE tracker is silence too — that is the integration "
      "dropping out, not the television", w.report()["items"][0]["reachable"],
      None)

# the distinction that carries the whole ruling: a POSITIVE not_home still
# convicts. Losing that would make the second signal decorative.
c.states[TRK] = "not_home"
t["now"] += 10
w.tick()
check("but 'not_home' is still real evidence the device has LEFT",
      w.report()["items"][0]["reachable"], False)

# ── 5b · THE SWITCH TEST STILL PASSES (register 147 must not regress) ──────
# The reason `unavailable` was ever in the DOWN set: Dave pulled the Bedroom
# switch, everything settled to 'off', and Health said All Systems Normal. That
# fix must survive this one. It does — because the witness said `not_home`,
# which is a positive statement, not silence.
w4, c4, t4 = mk()
c4.states[ENT] = "off"
c4.states[TRK] = "not_home"
for _ in range(8):
    w4.tick()
    t4["now"] += 10
check("THE SWITCH TEST: off + witness positively GONE still FAULTS",
      w4.report()["items"][0]["status"], "fault")
check("  …diagnosed offline, as before", w4.report()["items"][0]["verdict"],
      "offline")

# ── 5c · and a MUTE witness no longer convicts a healthy device ────────────
w5, c5, t5 = mk()
c5.states[ENT] = "playing"          # the device itself is perfectly happy
c5.states[TRK] = "unavailable"      # UniFi just unloaded
for _ in range(8):
    w5.tick()
    t5["now"] += 10
check("a HEALTHY device is not condemned by a witness that went quiet",
      w5.report()["items"][0]["status"], "ok")
check("  …and it is listed as MUTE, so the blackout check can name the "
      "real fault", [m["entity"] for m in w5.report()["witness_mute"]], [ENT])
check("  …carrying the SENSOR, because naming the integration means "
      "resolving the sensor's entry, not the device's",
      w5.report()["witness_mute"][0]["sensor"], TRK)

# an address alone is not a witness (register 448: the ip probe is gone) —
# it is single-signal, never a mute witness, never a claim
w6, c6, t6 = mk(spec=False)
w6.watches[0]["reach"] = {"ip": "203.0.113.9"}
w6._rt[ENT] = w6._rt[ENT]
c6.states[ENT] = "playing"
w6.tick()
check("an address-only spec is NOT a witness: not mute, not bound",
      (w6.report()["witness_mute"], w6.report()["items"][0]["has_signal"]), ([], False))


# ── 5d · THE RULING IS A MECHANISM, NOT A COMMENT ─────────────────────────
# Caught while packaging 1.0.423: `_REACH_MUTE` was defined and never
# consulted. The fix worked only because the mute states had been REMOVED from
# _REACH_DOWN — so putting one back would have quietly undone Dave's ruling
# with both constants still sitting there looking correct. `_resolve_reach`
# now consults _REACH_MUTE explicitly, and the module asserts the sets are
# disjoint at import: a state cannot be both a positive statement and silence.
from proos.watcher import _REACH_UP, _REACH_DOWN, _REACH_MUTE   # noqa: E402
check("'unavailable' is SILENCE, and is not also evidence",
      ("unavailable" in _REACH_MUTE) and ("unavailable" not in _REACH_DOWN))
check("'unknown' likewise",
      ("unknown" in _REACH_MUTE) and ("unknown" not in _REACH_DOWN))
check("'not_home' is EVIDENCE, and is not also silence",
      ("not_home" in _REACH_DOWN) and ("not_home" not in _REACH_MUTE))
check("the three sets are disjoint — no state can mean two things",
      bool(_REACH_UP & _REACH_DOWN) or bool(_REACH_DOWN & _REACH_MUTE)
      or bool(_REACH_UP & _REACH_MUTE), False)


# ── 8 · A-13 · THE PORT CONFIRMS, AND AN UNASKED CAMERA SAYS SO ───────────
# Dave, 16 Aug 2026, reading his camera list:
#
#     CAMERA · SECOND SIGNAL NOT ANSWERING
#     AV-Rack — USW-48 port 6 · link up · 100 Mbps · PoE 5.98 W
#
# ProOS printed the answer and denied having it, on ONE line. Two defects in
# one row: a live switch port is the strongest evidence in the building and was
# being ignored; and a healthy camera is DELIBERATELY never probed, so "not
# answering" was wrong twice — nobody asked it.
PORT_LIVE = {"gear": "AV-Rack - USW-48", "port": 6, "gear_online": True,
             "link": True, "speed": 100, "poe": True, "watts": 5.98}
PORT_DARK = dict(PORT_LIVE, link=False, poe=False, watts=0.0)

wp, cp, tp = mk()
cp.states[ENT] = "playing"
wp.port_fn = lambda e: PORT_LIVE
wp.tick()
_i = wp.report()["items"][0]
check("a LIVE switch port confirms the device is present", _i["signal"],
      "confirmed")
check("  …and the surface can say WHICH signal did it", _i["signal_by"], "port")

# the port outranks a witness that has not spoken — it is a measurement
check("  …even though the bound witness never answered", _i["reachable"], None)

# a dark port does not confirm anything
wp.port_fn = lambda e: PORT_DARK
tp["now"] += 10
wp.tick()
check("a port with NO link confirms nothing",
      wp.report()["items"][0]["signal"] == "confirmed", False)

# gear that is itself offline cannot confirm either
wp.port_fn = lambda e: dict(PORT_LIVE, gear_online=False)
tp["now"] += 10
wp.tick()
check("a port on OFFLINE gear confirms nothing",
      wp.report()["items"][0]["signal"] == "confirmed", False)

# ── 8b · the camera that nobody asked ─────────────────────────────────────
# RE-PINNED register 448: the witness is the PLATFORM's tracker for the
# camera (an ip alone is an address, never a witness — the TCP probe is gone).
CAMW = [{"name": "Driveway", "kind": "camera", "entity": "camera.driveway",
         "healthy_when": "available", "ignore_states": [], "fault_after": 60,
         "reach": {"sensor": "device_tracker.driveway_cam", "ip": "10.0.0.9"}, "guidance": "g"}]
cc = Client()
cc.states["camera.driveway"] = "recording"
cc.states["device_tracker.driveway_cam"] = "home"
wc = Watcher(cc, watches=list(CAMW), now=lambda: 1.0)
wc.tick()
check("a healthy camera is never probed, so it is UNASKED — not 'not "
      "answering'", wc.report()["items"][0]["signal"], "unasked")

# with the port as well, it is plainly confirmed
wc2 = Watcher(cc, watches=list(CAMW), now=lambda: 1.0)
wc2.port_fn = lambda e: PORT_LIVE
wc2.tick()
check("  …and with a live port it is CONFIRMED, at the switch",
      (wc2.report()["items"][0]["signal"],
       wc2.report()["items"][0]["signal_by"]), ("confirmed", "port"))

# a camera that is genuinely FAULTY is still asked, and still reported honestly
cc.states["camera.driveway"] = "unavailable"
wc3 = Watcher(cc, watches=list(CAMW), now=lambda: 1.0)
wc3.tick()
check("an UNHEALTHY camera is not excused as 'unasked'",
      wc3.report()["items"][0]["signal"] == "unasked", False)

# ── 6 · the count is a LIST: every item carries its own verdict ────────────
# A-3: "the installer cannot verify a total." Whatever the banner says, it must
# be reconstructable from the items — so every item carries `signal`, always.
rep = w.report()
check("every reported device carries its own signal verdict",
      all("signal" in i for i in rep["items"]), True)
check("  …and the verdict is only ever one of the three honest words",
      all(i["signal"] in ("confirmed", "silent", "none") for i in rep["items"]),
      True)

# ── 7 · ASSIST SAYS THE SAME THING, AND ITS NUMBERS RECONCILE ─────────────
# A-3 on the spoken surface. `home_status` reported watched / confirmed /
# not-answering / no-witness — and a device whose signal was BOUND but had
# never answered belonged to NONE of them, so it silently vanished from the
# statement. A home could hear "16 watched · 9 confirmed · 0 not answering ·
# 0 with no witness" and never learn where the other seven went. This drives
# the real tool against a real Watcher report, and checks the arithmetic.
try:
    from proos.assist import ToolRunner            # noqa: E402
except Exception as _e:                            # noqa: BLE001
    print("SKIP  assist not importable here: %s" % _e)
else:
    ENT2, TRK2 = "media_player.lounge_shield", "device_tracker.shield_lounge"
    ENT3 = "media_player.old_amp"
    cA = Client()
    tA = {"now": 2_000_000.0}
    ws = [
        # bound + answering
        {"name": "Bedroom Shield", "kind": "media", "entity": ENT,
         "healthy_when": "available", "ignore_states": [], "fault_after": 30,
         "power_aware": True, "reach": {"sensor": TRK}},
        # bound + never answered (the device that used to disappear)
        {"name": "Lounge Shield", "kind": "media", "entity": ENT2,
         "healthy_when": "available", "ignore_states": [], "fault_after": 30,
         "power_aware": True, "reach": {"sensor": TRK2}},
        # nothing bound
        {"name": "Old Amp", "kind": "audio", "entity": ENT3,
         "healthy_when": "available", "ignore_states": [], "fault_after": 30},
    ]
    wA = Watcher(cA, watches=ws, now=lambda: tA["now"])
    cA.states[ENT] = "off"
    cA.states[TRK] = "home"      # answers
    cA.states[ENT2] = "off"      # TRK2 deliberately absent: never answers
    cA.states[ENT3] = "off"
    wA.tick()

    tr = ToolRunner(None, None, None, {}, awareness={"watchers": wA.report})
    cov = tr.t_home_status({})["witness_coverage"]
    check("Assist counts the bound-but-mute device instead of losing it",
          cov.get("bound_but_silent"), 1)
    check("  …and every device lands in exactly one bucket",
          cov["confirmed_on_network"] + cov["not_answering"]
          + cov["bound_but_silent"] + cov["no_witness_bound"], cov["watched"])
    check("  …the spoken statement names all four, so it can be checked",
          cov["statement"],
          "3 watched · 1 independently confirmed on the network · 0 not "
          "answering · 1 bound but never answered · 1 with no witness")

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
