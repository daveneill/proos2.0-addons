"""
Commanded-state bench — run: python3 tests/cmdstate_bench.py

THE PRODUCT RESET (Dave, 2 Aug 2026, ruled after three inference builds in
one afternoon each found a new way the panel lies):
  "We are never going to reliably say what the TV is doing and what mode
   it is in... this has to be based on the actual device being on or off
   ... what we said the device was going to do when we control it — then
   we can confirm if it switched."

THE RULES BEING PINNED
----------------------
1. Room activity = what ProOS COMMANDED, confirmed. No command = no
   activity claim, ever.
2. External changes are device facts: a room lit with no valid command
   reads "on" — never a guess at what is on screen.
3. A command belongs to the on-session it started: once the room settles
   off, the old command cannot resurrect a claim.
4. tv_off commanded + room dark = Off confirmed; still lit after grace =
   Off unconfirmed (a fact for incidents, not a fight — observe only).
5. A fresh watch command bridges boot: room not lit yet reads the
   commanded activity, unconfirmed ("Starting"), inside the grace window.
6. Sessions never flip a room on (enforced by the caller feeding
   disp_on from real power signals only).
"""
import os
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos.cmdstate import decide_cmd                          # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(f"{name}: wanted {want!r} got {got!r}")
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


ATV_S = "script.proos_family_room_watch_apple_tv"
SHD_S = "script.proos_family_room_watch_shield"
OFF_S = "script.proos_family_room_tv_off"
CMDS = [("watch_apple_tv", ATV_S, "Watch Apple TV"),
        ("watch_shield_2", SHD_S, "Watch Shield"),
        ("tv_off", OFF_S, "Off")]

NOW = 1000000.0


def snap(**fired_ago):
    s = {}
    for eid, ago in ((ATV_S, fired_ago.get("atv")),
                     (SHD_S, fired_ago.get("shd")),
                     (OFF_S, fired_ago.get("off"))):
        attrs = {}
        if ago is not None:
            dt = datetime.fromtimestamp(NOW - ago, tz=timezone.utc)
            attrs["last_triggered"] = dt.isoformat()
        s[eid] = {"state": "off", "attributes": attrs}
    return s


def run(steps):
    """steps: list of (snap, disp_on, t_offset). Returns last result + all."""
    mem, outs = {}, []
    for sn, disp_on, dt in steps:
        outs.append(decide_cmd("family_room", sn, CMDS, disp_on, mem,
                               now=NOW + dt))
    return outs[-1], outs


# ── 1. commanded + lit = the activity, confirmed ───────────────────────────
r, _ = run([(snap(atv=30), True, 0)])
check("commanded watch + lit room reads the activity", r["state"],
      "watch_apple_tv")
check("  confirmed (we did it and the room is on)", r["confirmed"], True)
check("  labelled from the activity", r["label"], "Watch Apple TV")

# ── 2. NO command + lit = 'on', a device fact — never a guess ──────────────
r, _ = run([(snap(), True, 0)])
check("lit room with no command reads plain 'on'", r["state"], "on")
check("  flagged external", r["external"], True)

# a command from a PREVIOUS session (before the room settled off) does not
# resurrect: off settles, then native remote lights the room again
r, _ = run([(snap(atv=10), True, 0),
            (snap(atv=100), False, 90),
            (snap(atv=200), True, 190)])
check("an old command cannot claim a NEW on-session", r["state"], "on")
check("  external", r["external"], True)

# ── 3. dark room = off; tv_off confirmed ───────────────────────────────────
r, _ = run([(snap(off=20), False, 0)])
check("commanded off + dark room = Off confirmed", r["state"], "off")
check("  confirmed", r["confirmed"], True)

# tv_off commanded but room STILL lit after grace: REALITY WINS — the
# room reads on; the failed off rides along unconfirmed for incidents.
r, _ = run([(snap(off=200), True, 0)])
check("off commanded, room still lit past grace -> on, failed off carried",
      (r["state"], r["commanded_key"], r["confirmed"]),
      ("on", "tv_off", False))

# ── 4. boot grace: fresh watch cmd, room not lit yet -> Starting ───────────
r, _ = run([(snap(atv=5), False, 0)])
check("fresh command, room not lit yet: the activity, unconfirmed",
      (r["state"], r["confirmed"]), ("watch_apple_tv", False))
# but an old watch command on a dark room is just off
r, _ = run([(snap(atv=500), False, 0)])
check("stale command on a dark room is Off", r["state"], "off")

# ── 5. newer command replaces older ────────────────────────────────────────
r, _ = run([(snap(atv=100, shd=10), True, 0)])
check("the newest command names the room", r["state"], "watch_shield_2")

# tv_off newest then user lights room natively -> new session, 'on'
r, _ = run([(snap(atv=300, off=100), False, 0),
            (snap(atv=310, off=110), True, 10),
            (snap(atv=320, off=120), True, 20)])
check("after commanded off, a native wake is a new external session",
      r["state"], "on")

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
