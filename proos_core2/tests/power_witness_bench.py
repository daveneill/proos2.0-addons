"""The remote is CONNECTIVITY, not power. Run: python3 tests/power_witness_bench.py

CORRECTED DOCTRINE (Dave, 7 Aug 2026): the 4 Aug rule — "a media_player whose
paired remote. entity is on is ON, even if the session says off" — was WRONG from
the start, and because most brand media players present the same way it has to be
brand-agnostic.

LIVE EVIDENCE that overturned it (Family Room Apple TV, 7 Aug): the media_player
session read OFF while remote. read ON — and the device was genuinely OFF. The
remote entity is "on" whenever Home Assistant can still REACH the device (standby
included), so it CANNOT distinguish 'genuinely on with a wedged session' from
'off but reachable'. Reading it as power invents an "on" that isn't there — the
"says Apple TV is on while it's off" the homeowner saw.

THE RULE NOW
------------
* the media_player SESSION is the device's state — always, every brand
* a paired remote. (or device_tracker/cast link) is CONNECTIVITY, never power —
  it is NOT consulted for on/off here
* session off + remote on  -> OFF (the honest session; no invented 'on')
* nothing is 'wedged on' by a connectivity signal any more
* a genuinely-on-but-wedged session is caught by the room's TRAFFIC witness
  (real streaming bandwidth), never the remote
* one rule, every surface: committed rooms (room_devices) and monitored rooms
  (monitored_state) both read the honest session
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos import ctlbridge                                  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


ATV = "media_player.family_room_family_room_apple_tv"
REM = "remote.family_room_family_room_apple_tv"
TV = "media_player.family_room_tv"

es = getattr(ctlbridge, "effective_state", None)
check("effective_state() exists", callable(es), True)
if not callable(es):
    print(f"\n{PASS} checks passed, {len(FAIL)} failed")
    sys.exit(1)

# ── THE CORE FIX: remote on + session off -> OFF (remote is connectivity) ────
WIT = {ATV: {"state": "off"}, REM: {"state": "on"}}
check("session off + remote on -> OFF (the honest session)", es(ATV, WIT)[0], "off")
check("…and it is NOT wedged (no invented on)", es(ATV, WIT)[1], False)

# an unavailable/unknown session stays honest — never forced 'on' by the remote
check("session unavailable + remote on -> unavailable (not invented on)",
      es(ATV, {ATV: {"state": "unavailable"}, REM: {"state": "on"}})[0],
      "unavailable")
check("session unknown + remote on -> unknown",
      es(ATV, {ATV: {"state": "unknown"}, REM: {"state": "on"}})[0], "unknown")

# ── HONEST CASES STAY HONEST ────────────────────────────────────────────────
check("both off -> off", es(ATV, {ATV: {"state": "off"}, REM: {"state": "off"}})[0], "off")

# ── THE SESSION ALWAYS SPEAKS ───────────────────────────────────────────────
check("a playing session -> playing", es(ATV, {ATV: {"state": "playing"}, REM: {"state": "off"}})[0], "playing")
check("paused -> paused", es(ATV, {ATV: {"state": "paused"}})[0], "paused")
check("idle -> idle (the session's to report, not power)", es(ATV, {ATV: {"state": "idle"}})[0], "idle")

# ── FAIL OPEN / SAFETY ──────────────────────────────────────────────────────
check("a plain media_player, no remote -> its raw state", es(TV, {TV: {"state": "off"}})[0], "off")
check("…never marked wedged", es(TV, {TV: {"state": "off"}})[1], False)
check("a non-media entity is returned untouched",
      es("light.kitchen", {"light.kitchen": {"state": "off"},
                           "remote.kitchen": {"state": "on"}})[0], "off")
check("junk input is safe", es(None, None), (None, False))
check("missing entity is safe", es(ATV, {})[0], None)

# ── ONE RULE, EVERY SURFACE: the remote never forces a room 'on' ────────────
_st, _asn = ctlbridge.monitored_state([ATV], WIT)
check("a MONITORED room reads the honest session (off)", _st, "off")
check("…carries the honest state, not an invented on",
      _asn.get(ATV, {}).get("state"), "off")

REC = {"area_id": "family_room", "name": "Family Room", "committed": True,
       "display": TV, "sources": [ATV],
       "meta": {ATV: {"integration": "apple_tv"}}}
_devs = ctlbridge.room_devices(REC, dict(WIT, **{TV: {"state": "on"}}))
check("a COMMITTED room reads the source's honest session (off)",
      _devs.get(ATV, {}).get("state"), "off")
check("…still labelled a session-class signal (capability, not power)",
      _devs.get(ATV, {}).get("signal"), "session")
check("…and is NOT wedged", "wedged" in _devs.get(ATV, {}), False)

# ── ART STILL CLASSES AS OFF (2 Aug, must not be undone) ────────────────────
_art = ctlbridge.room_devices(
    {"area_id": "a", "name": "A", "committed": True, "display": TV},
    {TV: {"state": "on", "attributes": {"art_mode_status": "on"}}})
check("art still classes as off at the source", _art.get(TV, {}).get("state"), "off")

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
