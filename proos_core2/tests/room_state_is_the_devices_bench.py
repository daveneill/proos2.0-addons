"""The room's state is what its devices report — run: python3 tests/room_state_is_the_devices_bench.py

Register 1078. Dave, 30 Oct 2026 06:43: "ProOS would report state for everything that has integration and assigned to a
room meaning actual state not I sent an on so it should be on thats assumption … a room can then be commissioned with
activities which in theory is just a scene"; 06:56, on the Device Truth Review: "1. yes … 4. if a device can not confirm
then it can only send". Read on his box 29 Oct: the Bedroom published "commanded, and the display confirms power" — the
2 Aug model, the room named after what ProOS last SENT.

DRIVEN: cmdstate.device_verdict with the Bedroom's real record (Apple TV on HDMI 1, Shield on HDMI 2, the TV's own "TV")
and the Living Room's (Marantz AV switch: TV on HDMI 3, Apple TV on the switch's "Apple TV", Shield on "Blu-ray"), the
states shaped as those devices report them. The last block is a WIRING pin on ctlbridge (source check, named as such).
Fails on 1.0.1202: device_verdict does not exist; the room was named from the command.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos.cmdstate import device_verdict, BOOT_GRACE_S, OFF_GRACE_S   # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s\n        wanted %r\n        got    %r" % (name, want, got))


NOW = 1_800_000_000.0
TV, ATV, SH = "media_player.bedroom_tv", "media_player.bedroom_bedroom_apple_tv", "media_player.bedroom_shield_2"
BED = {"display": TV, "inputs": {TV: "TV", SH: "HDMI 2", ATV: "HDMI 1"}, "avswitch": None}
BACTS = [("watch_apple_tv", "Watch Apple TV", ATV), ("watch_shield", "Watch Shield", SH), ("watch_tv", "Watch TV", TV)]


def bed(tv="on", src="HDMI 1", atv="playing", sh="off", sent=None, ago=None, cs=None):
    snap = {TV: {"state": tv, "attributes": ({"source": src} if src else {})},
            ATV: {"state": atv, "attributes": {}}, SH: {"state": sh, "attributes": {}}}
    mem = {"cmd_last": (sent, dict((k, l) for k, l, _ in BACTS).get(sent, "Off"), NOW - ago) if sent else None}
    return device_verdict(cs or {"state": sent or "off"}, BACTS, BED, snap, TV, tv in ("on", "playing", "paused"),
                          mem, now=NOW)


def short(v):
    return (v["state"], v["label"], v["confirmed"])


# 1. the devices show it — whoever started it. Labels re-pinned 1079 (Dave 07:33): confirmed says where it is, "Apple TV"
#    — not the action, "Watch Apple TV".
v = bed(src="HDMI 1", atv="playing")
check("TV on HDMI 1 and the Apple TV playing: Watching Apple TV, confirmed", short(v), ("watch_apple_tv", "Apple TV", True))
check("…the basis is the devices' own readings, never 'commanded'", v["basis"], "the TV reports power on HDMI 1, and the Apple TV reports playing")
check("…and it never claims who started it", v["external"], False)
check("…the box the devices show rides as the source (for its title and art)", v["source"], ATV)
check("started with the TV's own remote (nothing sent): TV on HDMI 2, Shield on → Watching Shield",
      short(bed(src="HDMI 2", atv="off", sh="on")), ("watch_shield", "Shield", True))
check("Apple TV at its home screen (idle) on HDMI 1: still the Apple TV on screen", short(bed(atv="idle")), ("watch_apple_tv", "Apple TV", True))

# 2. the devices don't show it — no activity is claimed
v = bed(src="HDMI 1", atv="standby", sent="watch_apple_tv", ago=600, cs={"state": "watch_apple_tv"})
check("Apple TV sent, TV on HDMI 1 but the Apple TV asleep: On, not Watching", short(v), ("on", "On", True))
check("…what was sent rides as SENT, with the reason", v["unconfirmed"], "Watch Apple TV was sent, but it can't be confirmed: the Apple TV reports standby")
v = bed(src="Foxtel", atv="playing", sent="watch_apple_tv", ago=600, cs={"state": "watch_apple_tv"})
check("Apple TV sent, then the TV switched to its own Foxtel app with its remote: Watch TV (the TV's own), confirmed",
      short(v), ("watch_tv", "TV", True))
v = bed(src="", atv="playing", sent="watch_apple_tv", ago=600, cs={"state": "watch_apple_tv"})
check("a TV that doesn't report its input can't confirm any activity: On", short(v), ("on", "On", True))
check("…'it can only send'", v["unconfirmed"], "Watch Apple TV was sent, but it can't be confirmed: the TV doesn't report its input")
check("…and the basis is only the power reading", v["basis"], "the TV reports power")
v = bed(src="HDMI 3", atv="off")
check("the TV on an input no activity uses (a console): On, no activity, nothing claimed as sent",
      (short(v), v["unconfirmed"]), (("on", "On", True), None))
check("an old command from an earlier session is not dragged into a new one",
      bed(src="", sent="watch_apple_tv", ago=3 * 3600, cs={"state": "on"})["unconfirmed"], None)

# 3. commands in flight say so, briefly
v = bed(tv="off", src="", atv="off", sent="watch_apple_tv", ago=10, cs={"state": "watch_apple_tv"})
check("Watch Apple TV sent 10 s ago, TV not on yet: Starting Apple TV, not confirmed", short(v), ("watch_apple_tv", "Starting Apple TV", False))
check("…marked as starting, with what is being waited on", (v["starting"], v["unconfirmed"]), (True, "Watch Apple TV was sent; the TV hasn't reported power yet"))
v = bed(src="HDMI 2", atv="standby", sent="watch_apple_tv", ago=8, cs={"state": "watch_apple_tv"})
check("sent 8 s ago, TV on but still on the old input: Starting, until the devices show it", short(v), ("watch_apple_tv", "Starting Apple TV", False))
v = bed(tv="off", src="", atv="off", sent="watch_apple_tv", ago=BOOT_GRACE_S + 30, cs={"state": "off", "missed": {"key": "watch_apple_tv"}})
check("past the start time and the TV never came on: Off (and the miss still rides for Health)",
      (short(v), v.get("missed")), (("off", "Off", True), {"key": "watch_apple_tv"}))
v = bed(tv="on", src="HDMI 1", sent="tv_off", ago=20)
check("Off sent 20 s ago, TV still reporting power: Turning Off, not confirmed", short(v), ("on", "Turning Off", False))
v = bed(tv="on", src="HDMI 1", atv="playing", sent="tv_off", ago=OFF_GRACE_S + 60)
check("long after Off, the TV still on HDMI 1 with the Apple TV playing: the devices win — Watching Apple TV",
      short(v), ("watch_apple_tv", "Apple TV", True))

# 4. no reading is not Off
v = bed(tv="unavailable", src="")
check("the TV reporting nothing (unavailable): No Reading, never Off", short(v), ("unknown", "No Reading", False))
check("off when the TV says off", short(bed(tv="off", src="", atv="off")), ("off", "Off", True))
check("…based on the TV's own report", bed(tv="off", src="", atv="off")["basis"], "the TV reports off")

snap_art = {TV: {"state": "on", "attributes": {"source": "TV", "art_mode_status": "on"}}, ATV: {"state": "off"}, SH: {"state": "off"}}
v = device_verdict({"state": "off"}, BACTS, BED, snap_art, TV, False, {"cmd_last": None}, now=NOW)
# re-pinned 1085 (Dave, 30 Oct "2. yes"): still off, and the label itself now says Art Mode
check("a Frame resting on its artwork (reports on, counted off): off, labelled Art Mode, and says why", (short(v), v["basis"]),
      (("off", "Art Mode", True), "the TV is resting on Art Mode"))

# 5. the Watch TV activity
check("TV on its own input (\"TV\"): Watch TV", short(bed(src="TV", atv="off")), ("watch_tv", "TV", True))

# 6. a room with an AV switch (the Living Room's Marantz)
LTV, AVR, LATV, LSH = ("media_player.living_room_tv", "media_player.marantz_sr5014",
                       "media_player.living_room_living_room_apple_tv", "media_player.living_room_shield_2")
LIV = {"display": LTV, "inputs": {LTV: "TV"},
       "avswitch": {"entity": AVR, "output": "HDMI 3", "inputs": {LSH: "Blu-ray", LATV: "Apple TV"}}}
LACTS = [("watch_apple_tv", "Watch Apple TV", LATV), ("watch_shield", "Watch Shield", LSH), ("watch_tv", "Watch TV", LTV)]


def liv(src="HDMI 3", avr="Apple TV", atv="playing", sh="off"):
    snap = {LTV: {"state": "on", "attributes": {"source": src}}, AVR: {"state": "on", "attributes": ({"source": avr} if avr else {})},
            LATV: {"state": atv, "attributes": {}}, LSH: {"state": sh, "attributes": {}}}
    return device_verdict({"state": "off"}, LACTS, LIV, snap, LTV, True, {"cmd_last": None}, now=NOW)


v = liv()
check("Living Room: TV on the switch's HDMI 3, the Marantz on Apple TV, the Apple TV playing → Watching Apple TV",
      short(v), ("watch_apple_tv", "Apple TV", True))
check("…basis names the switch", v["basis"], "the TV reports power on HDMI 3 through the AV switch on Apple TV, and the Apple TV reports playing")
check("Living Room: the Marantz on Blu-ray with the Shield on → Watching Shield", short(liv(avr="Blu-ray", atv="off", sh="on")), ("watch_shield", "Shield", True))
check("Living Room: the Marantz not reporting its input → On (can't confirm)", short(liv(avr=None)), ("on", "On", True))
check("Living Room: TV on its own tuner → Watch TV", short(liv(src="TV", avr=None, atv="off")), ("watch_tv", "TV", True))

# 6b. REGISTER 1081 — the room's sentence says the same as its label (Dave 08:21: the dashboard "Apple TV", Pro "The TV is
#     on" for the same Bedroom). DRIVEN: sentence.area_sentence / home_fact with what device_verdict now publishes.
from proos import sentence as _sn   # noqa: E402
_devs = {TV: {"role": "display", "state": "on"}, ATV: {"role": "source", "state": "idle"}}
_snap = {TV: {"state": "on", "attributes": {"source": "HDMI 1"}}, ATV: {"state": "idle", "attributes": {}}}
check("1081: the room sentence for a confirmed Apple TV is 'Apple TV' — not 'The TV is on'",
      _sn.area_sentence("watch_apple_tv", "Apple TV", False, _devs, _snap, "Bedroom"), "Apple TV")
check("1081: Starting says Starting", _sn.area_sentence("watch_apple_tv", "Starting Apple TV", False, _devs, _snap, "Bedroom"), "Starting Apple TV")
check("1081: the home line still reads 'Watching Apple TV in the Bedroom'",
      _sn.render_fact(_sn.home_fact("watch_apple_tv", "Apple TV", False, _devs, _snap, "Bedroom")), "Watching Apple TV in the Bedroom")

# 7. WIRING (source check, named as such): Core publishes the device verdict, not the command
src = open(os.path.join(HERE, "..", "proos", "ctlbridge.py"), encoding="utf-8").read()
check("wiring: the room publisher asks device_verdict", "_dv = _devv(cs, _dv_acts, rec, snapall" in src, True)
check("wiring: activity_key is what the room IS (its internal key), never what was sent", '"activity_key": _internal_key,' in src, True)
check("wiring: no 'commanded, and the display confirms power' basis is published any more",
      '"commanded, and the display confirms power"' in src, False)
check("wiring: promote/hold of a guessed activity is retired", 'if False:  # 1078: promote/hold retired' in src, True)

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
