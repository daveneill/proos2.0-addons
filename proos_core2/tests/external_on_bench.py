"""
External-control detection bench — run: python3 tests/external_on_bench.py

MOTIVATING FAILURE (Dave, 2 Aug 2026 — a diagnosis failure, not a system one)
-----------------------------------------------------------------------------
06:20: the Family Room Shield woke itself, CEC lit the TV on HDMI 4, and the
verdict said "Shield on" — CORRECT. The diagnosis then went hunting for TV
pairing faults anyway. "This is exactly the way an installer will not trust
this product... it complicated a simple issue." The discipline: confirm
reality first; if it matches, the only question is causation — and this
event pre-computes that answer as one plain journal line.

RULES PINNED
------------
1. off/idle room -> activity, with NO proos script for that room fired in
   the last 120s => external_control (native remote or CEC).
2. A ProOS script fired recently => NOT external — ours.
3. Active-room transitions, off->off, unknowable errors => never claimed.
4. ISO and epoch last_triggered both parse; malformed entries are skipped.
"""
import os
import sys
import time
import datetime as dt

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos.ctlbridge import ActivityPublisher                  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(f"{name}: wanted {want!r} got {got!r}")
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


ext = ActivityPublisher._external_on
NOW = time.time()


def script(ago, oid="family_room_watch_shield_2"):
    iso = dt.datetime.fromtimestamp(NOW - ago, dt.timezone.utc).isoformat()
    return {"script.proos_" + oid: {"state": "off",
                                    "attributes": {"last_triggered": iso}}}


# ── 1. the 06:20 event: off room, Shield activity up, nothing fired ────────
check("CEC wake of an off room is EXTERNAL",
      ext("off", "watch_shield_2", "family_room",
          script(3600), now=NOW), True)
check("  and from a never-published room too",
      ext(None, "watch_shield_2", "family_room", {}, now=NOW), True)

# ── 2. ProOS's own commands are never called external ──────────────────────
check("script fired 30s ago -> ours, not external",
      ext("off", "watch_shield_2", "family_room", script(30), now=NOW), False)
check("script fired 119s ago -> still ours",
      ext("off", "watch_shield_2", "family_room", script(119), now=NOW), False)
check("epoch-format last_triggered parses too",
      ext("off", "watch_shield_2", "family_room",
          {"script.proos_family_room_tv_off":
           {"attributes": {"last_triggered": NOW - 60}}}, now=NOW), False)

# ── 3. only off->activity transitions can be external wakes ────────────────
check("activity->activity is a switch, not a wake",
      ext("watch_apple_tv", "watch_shield_2", "family_room", {}, now=NOW),
      False)
check("off->off claims nothing",
      ext("off", "off", "family_room", {}, now=NOW), False)
check("off->idle claims nothing",
      ext("off", "idle", "family_room", {}, now=NOW), False)

# ── 4. another room's script never vouches for this room ──────────────────
check("another room's recent script does not make it ours",
      ext("off", "watch_shield_2", "family_room",
          script(30, "bedroom_watch_shield_2"), now=NOW), True)

# ── 5. malformed data is skipped, never fatal ──────────────────────────────
check("malformed last_triggered skipped",
      ext("off", "watch_shield_2", "family_room",
          {"script.proos_family_room_x":
           {"attributes": {"last_triggered": "garbage"}}}, now=NOW), True)
check("null snapshot safe", ext("off", "watch_shield_2", "family_room",
                                None, now=NOW), True)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
