"""
A room's activity is VERIFIED only when the TV agrees on its input; a contradicted activity is not claimed.
run: python3 tests/verified_needs_the_tv_input_bench.py

REGISTER 925 (Dave, 17 Oct 2026, "Yes both" — moving his 2 Aug "commanded + power" ruling): verified only when the TV is
on that activity's input where the TV reports one, otherwise unconfirmed with the reason; "otherwise its not actual state
based awareness its virtual". Read on the box (923a): with the Bedroom TV switched to its own Foxtel app by hand, the room
kept publishing watch_apple_tv "verified: commanded, and the display confirms power". DRIVEN: cmdstate.decide_cmd then
cmdstate.input_verdict on the Bedroom's record (Apple TV → HDMI 1, Shield → HDMI 2, the TV → "TV") and the Samsung's own
readings ("HDMI 1", "HDMI 2", "Foxtel", "TV", none).
Fails on 1.0.969: input_verdict does not exist; the contradicted room publishes the activity as verified.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp()
from proos import cmdstate                                # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


TV, ATV, SH = "media_player.bedroom_tv", "media_player.bedroom_bedroom_apple_tv", "media_player.bedroom_shield_2"
INPUTS = {TV: "TV", ATV: "HDMI 1", SH: "HDMI 2"}                        # the Bedroom's record, read on the box
SOURCE_OF = {"watch_apple_tv": ATV, "watch_shield": SH, "watch_tv": None, "tv_off": None}


def verdict(key, label, tv_source, now=1000.0):
    """decide_cmd for a room whose `key` script fired at 990 and whose TV reads on, then the input check."""
    snap = {"script.%s" % key: {"state": "off", "attributes": {"last_triggered": "1970-01-01T00:16:30+00:00"}}}
    mem = {}
    cs = cmdstate.decide_cmd("bedroom", snap, [(key, "script.%s" % key, label)], True, mem, now=now)
    row = {"entity_id": TV, "state": "on", "attributes": ({"source": tv_source} if tv_source is not None else {})}
    return cs, cmdstate.input_verdict(cs, SOURCE_OF, INPUTS, row)


cs0, cs = verdict("watch_apple_tv", "Watch Apple TV", "HDMI 1")
check("decide_cmd (the 2 Aug machine) still answers commanded + power", cs0.get("confirmed") is True and cs0.get("state") == "watch_apple_tv")
check("Watch Apple TV with the TV on HDMI 1 → verified, the TV agrees", cs["confirmed"] is True and cs["input_check"] == "agrees"
      and cs["state"] == "watch_apple_tv" and cs["tv_reports"] == "HDMI 1")

cs0, cs = verdict("watch_apple_tv", "Watch Apple TV", "Foxtel")
check("Watch Apple TV but the TV reports Foxtel (its own remote) → NOT claimed: the room reads on",
      cs["state"] == "on" and cs["confirmed"] is False and cs["input_check"] == "contradicted")
check("…with the readings for the words: asked Watch Apple TV, the TV reports Foxtel, expected HDMI 1",
      cs["asked"] == "Watch Apple TV" and cs["tv_reports"] == "Foxtel" and cs["expected"] == "HDMI 1")
check("…the commanded key rides along (never lost)", cs["commanded_key"] == "watch_apple_tv")

cs0, cs = verdict("watch_apple_tv", "Watch Apple TV", "HDMI 2")
check("Watch Apple TV but the TV is on the Shield's input → contradicted", cs["input_check"] == "contradicted" and cs["state"] == "on")

cs0, cs = verdict("watch_tv", "Watch TV", "Foxtel")
check("Watch TV with the TV in its own app → verified (on none of the boxes' inputs)", cs["confirmed"] is True and cs["input_check"] == "agrees")
cs0, cs = verdict("watch_tv", "Watch TV", "TV")
check("Watch TV with the TV on its tuner (\"TV\" — its own committed input) → verified", cs["input_check"] == "agrees")
cs0, cs = verdict("watch_tv", "Watch TV", "HDMI 1")
check("Watch TV but the TV is on the Apple TV's input → contradicted", cs["input_check"] == "contradicted")

cs0, cs = verdict("watch_apple_tv", "Watch Apple TV", None)
check("a TV that doesn't report its input → still verified on power, and SAYS the input wasn't reported",
      cs["confirmed"] is True and cs["input_check"] == "unreported" and cs["state"] == "watch_apple_tv")

off = {"state": "off", "label": "Off", "confirmed": True, "commanded_key": "tv_off", "external": False}
check("an off room is left alone", cmdstate.input_verdict(off, SOURCE_OF, INPUTS, {"attributes": {"source": "Foxtel"}}) == off)

src = open(os.path.join(HERE, "..", "proos", "ctlbridge.py"), encoding="utf-8").read()
check("the room's publish runs the input check on every verdict", "cs = _iv(cs, _src_of, rec.get(\"inputs\") or {}, _drow)" in src)
# re-pinned 1078: the reason is now device_verdict's ("Watch Apple TV was sent, but it can't be confirmed: the TV reports
# Foxtel, not HDMI 1"), driven word for word in room_state_is_the_devices_bench.
check("a contradicted room publishes the reason in words",
      'attrs["unconfirmed"] = _dv["unconfirmed"]' in src)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
