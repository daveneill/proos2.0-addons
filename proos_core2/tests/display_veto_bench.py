"""
Display-veto bench — run: python3 tests/display_veto_bench.py

MOTIVATING FAILURE (recorder, 2 Aug 2026 14:54-15:04, Family Room — the
genuine misreport the corroboration rung was waiting for)
----------------------------------------------------------------------
The Frame rested on ARTWORK from 14:39, yet the verdict read
watch_shield_2 from 14:54 to 14:59 — the Shield's SESSION (an
androidtv connection that flaps in 3-second blips, 758 verdict changes
logged) verified a watch verdict while the display was dark. Dave:
"not one time did it get it right."

THE RULE PINNED (doctrine: the ladder is DISPLAY-LED)
-----------------------------------------------------
A dark display vetoes every watching verdict. Art mode is off; a dark
panel means nobody is watching, no matter what any source session
claims. Sources may be listed as awake devices — they can never carry
the ROOM to watching against a dark panel.
"""
import os
import sys
import types

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos.ctlbridge import decide                             # noqa: E402

AREA = "family_room"
DISP = "media_player.family_room_tv"
SHD = "media_player.family_room_shield_2"

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(f"{name}: wanted {want!r} got {got!r}")
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


def act(key, source, summary):
    a = types.SimpleNamespace()
    a.key, a.source_eid, a.audio_witness = key, source, None
    a.route = {"display_input": "HDMI 4"}
    a.provisional = False
    a.targets = [types.SimpleNamespace(entity_id=DISP)]
    a.summary = lambda snap, ok=summary: types.SimpleNamespace(ok=ok)
    a.label = key
    return a


def bc():
    b = act("watch_tv", None, True)
    b.route = {"select_source": "TV"}
    b.source_eid = None
    return b


def snap(shd="on", art="on", disp="on", src="HDMI 4"):
    return {DISP: {"state": disp,
                   "attributes": {"source": src, "art_mode_status": art}},
            SHD: {"state": shd, "attributes": {}}}


ART = lambda s, e: str(((s.get(e) or {}).get("attributes") or {})
                       .get("art_mode_status", "")).lower() == "on"


def run(sweeps, acts):
    mem, published = {}, None
    outs = []
    for s in sweeps:
        mem["last"] = published
        out = decide(AREA, s, acts, bc(), {}, mem, art_check=ART)
        outs.append(out)
        if not out["defer"]:
            published = out["state"]
    return published, outs


shd = lambda ok: act("watch_shield_2", SHD, ok)

# ── 1. THE 14:54 MISREPORT: art rest + verified shield session -> OFF ──────
got, _ = run([snap(), snap(), snap()], [shd(True)])
check("artwork rest beats a verified source session (the 14:54 case)",
      got, "off")

# ── 2. hard-off panel + playing source -> off ──────────────────────────────
got, _ = run([snap(disp="off", art="off"), snap(disp="off", art="off")],
             [shd(True)])
check("a hard-off panel beats a playing source", got, "off")

# ── 3. the session FLAP against a dark panel publishes off, once ───────────
got, outs = run([snap(), snap(), snap(shd="off"), snap(), snap(shd="off"),
                 snap()], [shd(True)])
check("session flaps against artwork never churn the verdict", got, "off")
pubs = {o["state"] for o in outs if not o["defer"]}
check("  and no watching state was ever published mid-flap",
      "watch_shield_2" in pubs, False)

# ── 4. a LIT panel on the committed input still verifies normally ──────────
got, _ = run([snap(art="off")], [shd(True)])
check("lit panel + verified session still reads watching", got,
      "watch_shield_2")

# ── 5. lit panel, session dead, display on committed input: display
#      testimony names it (unchanged rung-2 behaviour) ─────────────────────
got, _ = run([snap(art="off", shd="off"), snap(art="off", shd="off")],
             [shd(False)])
check("display testimony still names the dead-session source",
      got, "watch_shield_2")

# ── 6. EVIDENCE MUST SETTLE (recorder 15:01-15:04: art_mode_status flips
#      off/on within seconds, ip_input_source cycles TV/HDMI2/HDMI4, power
#      blinks — every 5s poll told a different story; 758 verdict changes).
#      A reading becomes true only when two consecutive sweeps agree; until
#      then the last settled truth stands. ─────────────────────────────────
stream = [snap(art="on"), snap(art="off", src="HDMI 2"),
          snap(art="on", src="TV"), snap(art="off", src="HDMI 4"),
          snap(art="on", src="HDMI 2"), snap(art="off", src="TV")]
got, outs = run(stream, [shd(True)])
check("a churning panel cannot move a settled verdict", got, "off")
pubs = [o["state"] for o in outs if not o["defer"]]
check("  no watching verdict escaped during the churn",
      any(p and p.startswith("watch") for p in pubs), False)

# a GENUINE wake — two consecutive agreeing sweeps — still lands
got, _ = run([snap(art="on"), snap(art="on"),
              snap(art="off"), snap(art="off"), snap(art="off")],
             [shd(True)])
check("two agreeing sweeps settle a genuine wake to watching",
      got, "watch_shield_2")

# ── 7. THE DISPLAY CHOOSES (recorder 15:25:37, second bench run: the
#      verdict claimed the Shield BEFORE its session even blipped on at
#      15:25:58, while the panel sat on the Apple TV's input). When the
#      settled display input positively names committed source(s), only
#      THEY may claim the room; on the panel's own content, none may.
#      Unreadable/unmapped inputs keep the old evidence order (AVR rooms,
#      brands with no source readback). ────────────────────────────────────
def act2(key, source, d_input, summary):
    a = act(key, source, summary)
    a.route = {"display_input": d_input}
    return a


atv2 = lambda ok: act2("watch_apple_tv", "media_player.family_room_atv",
                       "HDMI 2", ok)
shd4 = lambda ok: act2("watch_shield_2", SHD, "HDMI 4", ok)

got, _ = run([snap(art="off", src="HDMI 2"), snap(art="off", src="HDMI 2")],
             [shd4(True), atv2(False)], )
check("panel on the ATV input: a lively Shield session may NOT claim",
      got != "watch_shield_2", True)
check("  the display's named source takes the room instead",
      got, "watch_apple_tv")

got, _ = run([snap(art="off", src="7plus"), snap(art="off", src="7plus")],
             [shd4(True)])
check("panel on its own content: no external source may claim",
      got, "watch_tv")

got, _ = run([snap(art="off", src=None), snap(art="off", src=None)],
             [shd4(True)])
check("unreadable input keeps the old order (session still verifies)",
      got, "watch_shield_2")

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
