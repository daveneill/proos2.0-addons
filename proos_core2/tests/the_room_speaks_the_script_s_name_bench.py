"""The room's verdict speaks the activity's own name — plan item 8, register 644.
Run: python3 tests/the_room_speaks_the_script_s_name_bench.py

Dave, 29 Sep (his Savant triggers): "needs to be just watch_tv … not all this other
shit". The verdict published the internal key watch_<entity object id> —
watch_family_room_family_room_apple_tv — while the generator names the same activity
watch_apple_tv. Register 22: readers join on identity (activity_key / source), never on
key text. BEHAVIOUR, driven:
 1. a source activity speaks the generator's script name (prefix proos_<area_id>_ off)
 2. watch_tv, tv_off unchanged; off / on / playing / idle pass through
 3. a key whose script does not carry the room's prefix keeps its key — never guessed
 4. no area id → untouched (register 440: no name-slug fallback)
 5. the sweep applies it to the verdict BEFORE publishing, and keeps the internal key in
    activity_key (one wording pin, named as such)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos.ctlbridge import clean_activity_name as clean  # noqa: E402
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1; print("PASS  " + name)
    else:
        FAIL.append(name); print("FAIL  " + name + "  wanted %r got %r" % (want, got))


CM = [("watch_family_room_family_room_apple_tv", "script.proos_family_room_watch_apple_tv", "Watch Apple TV"),
      ("watch_family_room_shield", "script.proos_family_room_watch_shield", "Watch Shield"),
      ("watch_tv", "script.proos_family_room_watch_tv", "Watch TV"),
      ("tv_off", "script.proos_family_room_tv_off", "TV Off")]
check("1 · Apple TV speaks watch_apple_tv", clean("watch_family_room_family_room_apple_tv", CM, "family_room"), "watch_apple_tv")
check("1 · Shield speaks watch_shield", clean("watch_family_room_shield", CM, "family_room"), "watch_shield")
check("2 · watch_tv and tv_off unchanged", (clean("watch_tv", CM, "family_room"), clean("tv_off", CM, "family_room")), ("watch_tv", "tv_off"))
check("2 · room states pass through", [clean(s, CM, "family_room") for s in ("off", "on", "playing", "idle")], ["off", "on", "playing", "idle"])
check("3 · a script without the room's prefix keeps its key",
      clean("watch_x", [("watch_x", "script.someone_elses_x", "X")], "family_room"), "watch_x")
check("4 · no area id → untouched", clean("watch_family_room_shield", CM, None), "watch_family_room_shield")
src = open(os.path.join(HERE, "..", "proos", "ctlbridge.py"), encoding="utf-8").read()
i_clean = src.index('cs["state"] = clean_activity_name(cs.get("state"), _cmds, area_slug)')
i_pub = src.index('d["state"] = cs["state"]')
check("5 (wording pin) · the sweep cleans the verdict before it is published", i_clean < i_pub)
# re-pinned 1078: activity_key keeps the INTERNAL key of the activity the devices show (no longer the commanded one)
check("5 (wording pin) · …and activity_key keeps the internal key", '_internal_key = cs.get("state")' in src
      and '"activity_key": _internal_key,' in src and src.index('_internal_key = cs.get("state")') < i_clean)
print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
