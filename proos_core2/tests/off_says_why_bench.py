"""When a room reads Off because of one of Dave's rulings, it says which — run: python3 tests/off_says_why_bench.py

Register 1085. Stage 5 of the Device Truth Review (docs/ProOS_Device_Truth_Review_2026-10-30.md, B4 and C7). Dave,
30 Oct 06:56: "2. yes" — Art Mode counts as off and the installer's auto-clear timer stays, but the room says WHY, not
a plain Off. Before this build both published the label "Off", the same word as a TV that reports off, so the
dashboard, Pro and Assist could not tell a resting Frame or a timer from a device saying off.

DRIVEN: cmdstate.device_verdict with a Frame resting on its artwork; musicstat.decide_music with a paused speaker
past its clear time; sentence.area_sentence with those labels. The last block is a WIRING pin on the dashboard's room
line (source check, named as such). Fails on 1.0.1210: both labels are "Off".
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos.cmdstate import device_verdict          # noqa: E402
from proos import musicstat as M, sentence as S    # noqa: E402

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
TV, ATV = "media_player.bedroom_tv", "media_player.bedroom_bedroom_apple_tv"
REC = {"display": TV, "inputs": {TV: "TV", ATV: "HDMI 1"}, "avswitch": None}
ACTS = [("watch_apple_tv", "Watch Apple TV", ATV), ("watch_tv", "Watch TV", TV)]

# 1. Art Mode: still off (Dave's ruling), but named
snap = {TV: {"state": "on", "attributes": {"source": "TV", "art_mode_status": "on"}}, ATV: {"state": "off", "attributes": {}}}
v = device_verdict({"state": "off"}, ACTS, REC, snap, TV, False, {"cmd_last": None}, now=NOW)
check("a Frame resting on its artwork is still off", (v["state"], v["confirmed"]), ("off", True))
check("…and its label says Art Mode, not a plain Off", v["label"], "Art Mode")
check("…the basis still says why", v["basis"], "the TV is resting on Art Mode")
snap_off = {TV: {"state": "off", "attributes": {}}, ATV: {"state": "off", "attributes": {}}}
v = device_verdict({"state": "off"}, ACTS, REC, snap_off, TV, False, {"cmd_last": None}, now=NOW)
check("a TV that reports off is a plain Off", (v["state"], v["label"]), ("off", "Off"))

# 2. auto-clear: still off on the installer's clock, but named
SP = "media_player.office_sonos"
rec = {"area_id": "office", "name": "Office", "committed": True, "kind": "music", "speakers": [SP]}
paused = {SP: {"state": "paused", "last_changed": NOW - 3600, "attributes": {"device_class": "speaker"}}}


def music(snapx, pause):
    return M.decide_music(rec, snapx, lambda e: "Office", pause_s=pause, now=NOW)


# 1086 — Dave 30 Oct 11:37: "No auto cleared just off". The label is plain Off; the record still says the timer did it.
d = music(paused, {SP: 600})
check("a speaker paused past its 10-minute clear time is off", (d or {}).get("state"), "off")
check("…and reads plain Off (Dave 11:37: 'just off')", (d or {}).get("label"), "Off")
check("…while the record still marks it cleared by the timer, for Health", (d or {}).get("auto_cleared"), True)
d = music(paused, {})
check("the same speaker with no clear time set is Paused, not cleared", ((d or {}).get("state"), (d or {}).get("label")), ("idle", "Paused"))
off = {SP: {"state": "off", "attributes": {"device_class": "speaker"}}}
d = music(off, {SP: 600})
check("a speaker that reports off itself is a plain Off", (d or {}).get("label"), "Off")

# 3. the room sentence says it too when nothing else is lit
check("sentence: an off room resting on Art Mode reads 'Art Mode'", S.area_sentence("off", "Art Mode", False, {}, {}, "Bedroom"), "Art Mode")
check("sentence: an auto-cleared room reads 'Off' (1086)", S.area_sentence("off", "Auto-Cleared", False, {}, {}, "Office"), "Off")
check("sentence: a plain off room still reads 'Off'", S.area_sentence("off", "Off", False, {}, {}, "Office"), "Off")

# 4. WIRING (source check, named as such): the dashboard's room line repeats Core's off label
dash = open(os.path.join(HERE, "..", "..", "deploy", "dashboard.html"), encoding="utf-8").read()
check("wiring: the dashboard room line shows Core's off label (Art Mode / Auto-Cleared), not a fixed 'Off'",
      "return (k && k.s==='off' && att(k.v,'label')) ? String(att(k.v,'label')) : 'Off';" in dash, True)

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
