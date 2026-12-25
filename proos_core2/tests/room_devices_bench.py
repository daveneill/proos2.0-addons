"""
Room-devices builder bench — run: python3 tests/room_devices_bench.py

THE TRUST AUDIT (2 Aug, second pass) found the devices{} builder had the
known role-overwrite bug plus siblings. Live proof: the Family Room TV
published role "source" — the TV Off pill's gate failed and the art check
never applied. One builder, one schema, pinned here.

RULES
-----
A1. First role wins: a display committed ALSO as a source stays display.
A2. speakers[] is included (legacy records keep speakers/audio separate).
A3. tvaudio gets a role (audio) — committed facts beat brand heuristics.
Art classes as off for displays. Sessions labelled per integration.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos.ctlbridge import room_devices                       # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(f"{name}: wanted {want!r} got {got!r}")
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


TV = "media_player.family_room_tv"
ATV = "media_player.family_room_atv"
SON = "media_player.family_room_sonos"
BAR = "media_player.family_room_soundbar"

REC = {"display": TV, "tvaudio": BAR,
       "sources": [TV, ATV],                 # the TV is ALSO a source (A1)
       "speakers": [SON], "audio": [],
       "meta": {ATV: {"integration": "apple_tv"},
                TV: {"integration": "samsungtv_smart"}}}

SNAP = {TV: {"state": "on", "attributes": {"art_mode_status": "off"}},
        ATV: {"state": "idle", "attributes": {}},
        SON: {"state": "playing", "attributes": {}},
        BAR: {"state": "idle", "attributes": {}}}

d = room_devices(REC, SNAP)

check("A1: display committed also as source STAYS display",
      d[TV]["role"], "display")
check("A2: speakers[] devices are in the map", SON in d, True)
check("  with role audio", d[SON]["role"], "audio")
check("A3: tvaudio has a role", d.get(BAR, {}).get("role"), "audio")
check("session platforms labelled session", d[ATV]["signal"], "session")
check("power platforms labelled power", d[TV]["signal"], "power")

art = dict(SNAP)
art[TV] = {"state": "on", "attributes": {"art_mode_status": "on"}}
check("art classes as off", room_devices(REC, art)[TV]["state"], "off")

check("music room (no display) maps its speakers",
      room_devices({"speakers": [SON], "audio": [], "meta": {}},
                   SNAP)[SON]["role"], "audio")
check("broken record -> {} (callers omit, never publish)",
      room_devices(None, SNAP), {})

# A4 (3 Aug): a room with TWO displays maps them BOTH — the second was
# committed but invisible to every consumer
TV2 = "media_player.family_room_tv_2"
REC2 = dict(REC, displays=[TV, TV2])
SNAP2 = dict(SNAP)
SNAP2[TV2] = {"state": "on", "attributes": {}}
d2 = room_devices(REC2, SNAP2)
check("A4: second display is in the map", TV2 in d2, True)
check("  with role display", d2.get(TV2, {}).get("role"), "display")
check("  primary keeps role display", d2[TV]["role"], "display")

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
