"""
Frame Art-Mode bench — run: python3 tests/frame_art_bench.py

THE RECURRING ISSUE (Dave, 9 Aug 2026): "the Family Room TV advising it's on
when in Art Mode — this needs to be sorted, it's integration dependent."

LIVE EVIDENCE (read from the box, 9 Aug 08:45):
    media_player.family_room_tv     state "on" · media_title "Art Mode"
                                    · art_mode_status "off"  (MISREPORTING)
    switch.family_room_tv_art_mode  "off"
The home line read "The Family Room TV is on" while the panel was resting on
artwork.

THE CHAIN THAT ALREADY EXISTS: decide() settles an art signal, art counts into
_dark_now, two dark sweeps -> confirmed_dark, and the publish seam turns
_disp_on off — the room reads Off and the summary goes quiet. All of it built.

THE ONE GAP: activities._art_on read the art switch, art_mode_status and
frame_art_mode — but NOT media_title. On this Frame, media_title == "Art Mode"
is the ONLY honest signal (1.0.350 found the same and fixed obs_apps with the
triple; the verdict's detector never got it). Brand truth lives in the
integration's own testimony: any POSITIVE art signal wins, and a panel resting
on artwork is not "on" to the homeowner.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos.activities import _art_on                            # noqa: E402
from proos import ctlbridge                                     # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


TV = "media_player.family_room_tv"
SW = "switch.family_room_tv_art_mode"


def snap(state="on", title=None, art_status=None, sw=None, extra=None):
    a = {}
    if title is not None:
        a["media_title"] = title
    if art_status is not None:
        a["art_mode_status"] = art_status
    s = {TV: {"state": state, "attributes": a}}
    if sw is not None:
        s[SW] = {"state": sw, "attributes": {}}
    if extra:
        s.update(extra)
    return s


# ── 1 · the detector: any POSITIVE art signal wins ──────────────────────────
check("THE LIVE FRAME CASE: media_title 'Art Mode' + art_mode_status "
      "misreporting 'off' + switch off -> ART",
      _art_on(snap(title="Art Mode", art_status="off", sw="off"), TV, SW), True)
check("art switch on -> ART (committed signal, as before)",
      _art_on(snap(sw="on"), TV, SW), True)
check("art_mode_status on -> ART (as before)",
      _art_on(snap(art_status="on"), TV, SW), True)
check("genuinely watching: media_title is the programme -> NOT art",
      _art_on(snap(title="Ted Lasso", art_status="off", sw="off"), TV, SW), False)
check("no art evidence at all -> NOT art (fail open to power)",
      _art_on(snap(), TV, SW), False)
check("case-insensitive title", _art_on(snap(title="art mode"), TV, SW), True)

# ── 2 · end to end: the verdict goes DARK on the resting Frame ──────────────
class Act:
    """Minimal committed activity: one source targeting the display."""
    def __init__(self):
        self.key = "watch_apple_tv"
        self.source_eid = "media_player.family_room_family_room_apple_tv"
        self.targets = [type("T", (), {"entity_id": TV})()]
        self.label = "Watch Apple TV"

    def summary(self, snap):
        return type("S", (), {"ok": False})()


def sweeps(s, n=3):
    mem = {}
    d = None
    for _ in range(n):
        d = ctlbridge.decide("family_room", s, [Act()], None, {}, mem)
    return d


live = snap(title="Art Mode", art_status="off", sw="off",
            extra={"media_player.family_room_family_room_apple_tv":
                   {"state": "off", "attributes": {}}})
d = sweeps(live)
check("resting Frame: confirmed_dark after settled sweeps",
      d["confirmed_dark"], True)
_disp_on = d["disp"] in ("on", "playing", "paused") and not d["confirmed_dark"]
check("  the publish seam's _disp_on is OFF -> room reads Off, summary quiet",
      _disp_on, False)

really_on = snap(title="MasterChef", art_status="off", sw="off",
                 extra={"media_player.family_room_family_room_apple_tv":
                        {"state": "off", "attributes": {}}})
d2 = sweeps(really_on)
check("genuinely-on panel: NOT dark", d2["confirmed_dark"], False)
check("  _disp_on stays ON (a real 'TV is on' is untouched)",
      d2["disp"] in ("on", "playing", "paused") and not d2["confirmed_dark"],
      True)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
