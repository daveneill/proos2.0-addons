"""REGISTER 1999 — THE SWEEP CHECKS ONLY WHAT THE PLATFORM HAS IN A ROOM (Dave 17 Dec 2026 19:08, IMG_4496, on Core 1.0.1957:
the Full Sweep still showed "Cleo Cam — already on …" and "Home told the box … media_player.office_speaker is not reporting now").
CAUSE: sweep.run took its device list from the room setup saved in Pro (Home's committed audio still names office_speaker,
the Cleo Cam speaker) — not from the platform, where Cleo Cam is in no room. Dave's ruling (17 Dec): the platform's room is the
truth; a device taken out of a room is forgotten and not monitored. FIX: a saved member is checked only while the platform holds
it in that room. Registries unreadable -> nothing is dropped (blind is not broken)."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import sweep as S  # noqa: E402
fails = 0
def check(name, got, want):
    global fails
    ok = got == want
    if not ok: fails += 1
    print(("  ok    " if ok else "  FAIL  ") + name + ("" if ok else "  got %r want %r" % (got, want)))
f = getattr(S, "_in_platform_room", None)
check("the sweep has one filter for it", callable(f), True)
if callable(f):
    members = [("Home", "home", "media_player.office_speaker", "audio"),
               ("Home", "home", "media_player.front_door_speaker", "audio"),
               ("Kitchen", "kitchen", "media_player.kitchen", "audio"),
               ("Kitchen", "kitchen", "light.kitchen", "source")]
    devs = [{"id": "cleo", "area_id": None}, {"id": "door", "area_id": "home"}, {"id": "k", "area_id": "lounge"}]
    ents = [{"entity_id": "media_player.office_speaker", "device_id": "cleo", "area_id": None},
            {"entity_id": "media_player.front_door_speaker", "device_id": "door", "area_id": None},
            {"entity_id": "media_player.kitchen", "device_id": "k", "area_id": "kitchen"},
            {"entity_id": "light.kitchen", "device_id": "k", "area_id": None}]
    got = [m[2] for m in f(members, devs, ents)]
    check("only members the platform holds in that room are checked", got, ["media_player.front_door_speaker", "media_player.kitchen"])
    check("registries unreadable: nothing dropped", len(f(members, [], [])), 4)
src = open(os.path.join(HERE, "..", "proos", "sweep.py"), encoding="utf-8").read()
check("run() checks the filtered list", bool(re.search(r"members = _in_platform_room\(_committed_members\(r\), devs, ents\)", src)), True)
print("\n%d failed" % fails); sys.exit(1 if fails else 0)
