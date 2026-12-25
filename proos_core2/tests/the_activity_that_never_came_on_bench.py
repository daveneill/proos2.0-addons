"""The activity that never came on is a fault — register 513, plan item 3, register 643.
Run: python3 tests/the_activity_that_never_came_on_bench.py

29 Sep, Family Room: Watch Apple TV fired three times; each time the room read the
activity, then off 90 s later, and nothing was said. cmdstate computed the answer and
discarded it. BEHAVIOUR, driven:
 1. inside the boot grace a fresh watch command is "starting", no miss
 2. past the grace with the display never on since the fire → `missed` (what, when)
 3. the display came on after the fire and later went off → NOT a miss (it landed)
 4. tv_off is never a miss
 5. healthmon turns the room's missed_activity into a card: what was asked, when, which
    display, what it reads and since-when (the platform's own last_changed)
 6. the card is for the household too (they pressed it) and carries fired + read-back
 7. it clears when the display comes on (the sensor stops carrying the miss)
"""
import os, sys, time
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", "/tmp/proos_bench_missed")
os.makedirs(os.environ["PROOS_DATA_DIR"], exist_ok=True)
from proos.cmdstate import decide_cmd, BOOT_GRACE_S  # noqa: E402
from proos import healthmon as H                      # noqa: E402
H.STATE_PATH = os.path.join(os.environ["PROOS_DATA_DIR"], "health_state.json")
if os.path.exists(H.STATE_PATH):
    os.remove(H.STATE_PATH)
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1; print("PASS  " + name)
    else:
        FAIL.append(name); print("FAIL  " + name + "  wanted %r got %r" % (want, got))


T0 = 1_790_000_000.0
CMDS = [("watch_apple_tv", "script.proos_fr_watch_apple_tv", "Watch Apple TV"),
        ("tv_off", "script.proos_fr_tv_off", "TV Off")]


def snap(fired_eid, at):
    iso = datetime.fromtimestamp(at, timezone.utc).isoformat()
    return {e: {"state": "off", "attributes": {"last_triggered": iso if e == fired_eid else None}} for _, e, _ in CMDS}


# 1 · inside the grace
mem = {}
decide_cmd("fr", snap(None, 0), CMDS, False, mem, now=T0 - 3600)      # an earlier dark sweep
r = decide_cmd("fr", snap("script.proos_fr_watch_apple_tv", T0), CMDS, False, mem, now=T0 + 10)
check("1 · inside the boot grace: starting, no miss", (r["state"], "missed" in r), ("watch_apple_tv", False))
# 2 · past the grace, never on
r = decide_cmd("fr", snap("script.proos_fr_watch_apple_tv", T0), CMDS, False, mem, now=T0 + BOOT_GRACE_S + 5)
check("2 · past the grace the room reads off (true)", r["state"], "off")
check("2 · …and the miss rides alongside: what and when", r.get("missed"),
      {"key": "watch_apple_tv", "label": "Watch Apple TV", "fired_at": T0})
# 3 · came on, then went off → landed
mem = {}
decide_cmd("fr", snap(None, 0), CMDS, False, mem, now=T0 - 60)
decide_cmd("fr", snap("script.proos_fr_watch_apple_tv", T0), CMDS, True, mem, now=T0 + 20)   # display came on
r = decide_cmd("fr", snap("script.proos_fr_watch_apple_tv", T0), CMDS, False, mem, now=T0 + 600)
check("3 · it came on after the fire, later went off: not a miss", "missed" in r, False)
# 4 · tv_off
mem = {}
r = decide_cmd("fr", snap("script.proos_fr_tv_off", T0), CMDS, False, mem, now=T0 + 600)
check("4 · tv_off is never a miss", "missed" in r, False)

# 5–7 · the card
now = time.time()
lc = datetime.fromtimestamp(now - 26 * 3600, timezone.utc).isoformat()
S = {"sensor.proos_activity_family_room": {"state": "off", "attributes": {
        "area": "Family Room", "missed_activity": {"key": "watch_apple_tv", "label": "Watch Apple TV",
                                                   "fired_at": now - 120, "display": "media_player.family_room_tv"}}},
     "media_player.family_room_tv": {"state": "off", "last_changed": lc,
                                     "attributes": {"friendly_name": "Family Room TV"}}}
seen = set(); H._missed_check(S, seen); H._sweep_clears(seen)
cards = [i for i in H.incidents() if i["kind"] == "activity_missed"]
check("5 · a missed activity is a card", len(cards), 1)
c = cards[0] if cards else {}
check("5 · …named for the room and the display", c.get("title"), "Family Room — Family Room TV never came on")
check("5 · …saying what was asked", "Watch Apple TV" in c.get("cause", ""))
check("5 · …what the display reads and for how long", ('"off"' in c.get("cause", ""), "26 hours" in c.get("cause", "")), (True, True))
check("6 · the household sees it (they pressed it)", c.get("audience"), H.AUD_HOME)
check("6 · …and it carries fired + read-back", (c.get("fired", {}).get("activity"), c.get("read_back", {}).get("state")), ("watch_apple_tv", "off"))
S["sensor.proos_activity_family_room"]["attributes"].pop("missed_activity")
seen = set(); H._missed_check(S, seen); H._sweep_clears(seen)
check("7 · the display came on: the card clears", [i for i in H.incidents() if i["kind"] == "activity_missed"], [])
print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
