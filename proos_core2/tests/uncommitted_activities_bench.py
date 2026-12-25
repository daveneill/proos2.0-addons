"""Commissioning earns activities. Run: python3 tests/uncommitted_activities_bench.py

MOTIVATING FAILURE (Dave, 4 Aug 2026): "Why do I have two Home rooms, and
icons on the navbar, and nothing has been committed?"

Both are the same class of fault — the product asserting things nobody
commissioned.

FAULT 1 — PHANTOM ACTIVITIES. An uncommitted room fell through to
`discover_av()` and then ran `build_watch_activities()` over the guess, so
every room that merely HAD equipment was served a full set of invented
activities (watch_family_room_family_room_apple_tv, watch_bedroom_shield_2).
They carry script ids for scripts that do not exist. Consequences, all live
on the box tonight:
  * the dashboard navbar built activity buttons from them (they have a
    `script`, so the 4 Aug gate passed) on a room with nothing committed
  * healthmon raised "commit didn't fully apply · activities still
    provisional", naming entities the installer never chose, on rooms that
    were never commissioned
The irony is that the comment directly above this code already says guessing
"is what minted phantom provisional activities for devices the installer
never committed… producing a 'commit didn't fully apply' alarm no recommit
could ever clear." The committed path was fixed on 4 Aug; the UNCOMMITTED
path kept doing it.
This is pre-reset machinery: the "zero-config provisional path" dates from
when a room was expected to work without commissioning. The model settled
3 Aug replaced it — "monitoring is membership, COMMISSIONING earns
activities."

FAULT 2 — THE SITE IS NOT A ROOM. The monitored publisher added in 1.0.341
swept every HA area, including the whole-home area named "Home" (area_id
`services`, where auto_home_weather places the weather entity). So "Home"
appeared in Pro's ROOMS list a second time, alongside the real home summary.

RULES PINNED
------------
* an uncommitted room is MONITORED: it reports device truth and publishes,
  and it has NO activities at all
* nothing invented can therefore reach the navbar, Pro, or healthmon
* a committed room is untouched (it builds from its record)
* the site area ("Home") is never published as a room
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


# ── FAULT 1: the uncommitted path must not build activities ──────────────
_ctl = open(os.path.join(os.path.dirname(__file__), "..", "proos",
                         "controller.py"), encoding="utf-8").read()
_ref = _ctl[_ctl.index("    def refresh(self):"):]
_ref = _ref[:_ref.index("\n    def ", 10)]

check("the uncommitted room is identified explicitly",
      "_uncommitted" in _ref, True)
check("…and returns BEFORE any activity is built",
      _ref.index("_uncommitted") < _ref.index("build_watch_activities"), True)
check("…serving no activities at all",
      "self.activities = {}" in _ref, True)
check("…while KEEPING its cluster, so the room still monitors",
      "self.cluster = cluster" in _ref, True)
check("discovery still runs (device truth needs it)",
      "discover_av(self.client, self.area_id)" in _ref, True)   # by area id since reg 441
check("the committed path still overlays the record",
      "_routes_for" in _ctl, True)

# the zero-config provisional promise is formally withdrawn, not just unused
# The comment is prose in a wrapped source file, so normalise whitespace and
# case before looking for it. The RULE is that the withdrawal is documented
# next to the code that used to promise it -- not that it sits on one line.
_flat = " ".join(_ref.split()).lower()
check("the withdrawal is recorded where the code used to promise it",
      ("zero-config" in _flat and "commissioning earns activities" in _flat
       and "withdrawn" in _flat), True)

# ── FAULT 2: the site area is not a room ─────────────────────────────────
_cb = open(os.path.join(os.path.dirname(__file__), "..", "proos",
                        "ctlbridge.py"), encoding="utf-8").read()
_sw = _cb[_cb.index("def _sweep_rooms"):_cb.index("def _env_map")]
check("the monitored sweep skips the site area", "_is_site_area" in _sw, True)

isa = getattr(ctlbridge, "_is_site_area", None)
check("_is_site_area() exists", callable(isa), True)
if callable(isa):
    # RE-PINNED 13 Sep 2026 (register 440): the site area is the one carrying
    # the platform's dashboard_system label — its NAME decides nothing.
    check("the labelled area is the site, whatever it is called",
          isa({"name": "Home", "labels": ["dashboard_system"]}), True)
    check("…renamed, it is still the site", isa({"name": "Plant Room", "labels": ["dashboard_system"]}), True)
    check("an area merely NAMED Home is not the site", isa({"name": "Home"}), False)
    check("a real room is not the site", isa({"name": "Family Room", "labels": []}), False)
    check("…nor is a room merely containing the word",
          isa({"name": "Home Theatre"}), False)
    check("junk input is safe", isa(None), False)
    check("a nameless area is not the site", isa({"name": ""}), False)

# the home summary itself is untouched — it is the whole-home voice
check("sensor.proos_home_summary still published",
      "proos_home_summary" in _cb, True)

# ── REGRESSION GATE: monitored rooms still publish (1.0.341) ─────────────
st, asn = ctlbridge.monitored_state(
    ["media_player.family_room_tv"], {"media_player.family_room_tv": {"state": "on"}})
check("a real monitored room still reports", st, "on")
check("…and still carries its members", len(asn), 1)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
