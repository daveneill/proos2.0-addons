"""
App-on-display bench — run: python3 tests/app_on_display_bench.py

MOTIVATING FAILURE (recorder, 2 Aug 2026 08:42–08:47, Family Room)
------------------------------------------------------------------
With the app_list committed, the panel reports BUILT-IN APPS as its source
("7plus", "Disney+"), oscillating with "TV" every few seconds. The ladder
knew the tuner but not apps, so the verdict flickered watch_tv <->
Confirming. Dave: "as soon as you change to one of the apps the dashboard
changes to confirming — it does not know that an app is a state."

RULES PINNED (all brand-agnostic — no app names in the engine)
--------------------------------------------------------------
1. An app-shaped source (NOT input-shaped) on a display whose installer
   committed a display-as-source activity IS that activity: watch_tv,
   stable, no hold.
2. The 08:45 oscillation ("TV" <-> "7plus" per sweep) publishes ONE state.
3. Input-shaped sources (HDMI 2 …) route to source activities exactly as
   before; a room with NO display-as-source activity is untouched.
4. Regression: sweep gates elsewhere pin the classic scenarios unchanged.
"""
import os
import sys
import types

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos.ctlbridge import decide                             # noqa: E402

AREA = "family_room"
DISP = "media_player.family_room_tv"
ATV = "media_player.family_room_apple_tv"

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(f"{name}: wanted {want!r} got {got!r}")
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


def act(key, source, route=None, summary=False):
    a = types.SimpleNamespace()
    a.key, a.source_eid, a.route, a.audio_witness = key, source, route, None
    a.provisional = False
    a.targets = [types.SimpleNamespace(entity_id=DISP)]
    a.summary = lambda snap, ok=summary: types.SimpleNamespace(ok=ok)
    a.label = key
    return a


def bc(tuner="TV"):
    b = act("watch_tv", None, route={"select_source": tuner}, summary=True)
    b.source_eid = None
    return b


def snap(src, disp="on", art="off"):
    return {DISP: {"state": disp,
                   "attributes": {"source": src, "art_mode_status": art}}}


ART = lambda s, e: str(((s.get(e) or {}).get("attributes") or {})
                       .get("art_mode_status", "")).lower() == "on"


def run(sweeps, acts, bcast):
    mem, published = {}, None
    for s in sweeps:
        mem["last"] = published
        out = decide(AREA, s, acts, bcast, {}, mem, art_check=ART)
        if not out["defer"]:
            published = out["state"]
    return published, out


atv = lambda **kw: act("watch_family_room_apple_tv", ATV,
                       route={"display_input": "HDMI 2"}, **kw)

# ── 1. a built-in app IS the display-as-source activity ────────────────────
got, out = run([snap("7plus")], [atv()], bc())
check("app source classifies as watch_tv", got, "watch_tv")
check("  not held (a state, not a mystery)", out["held_now"], False)
got, _ = run([snap("Disney+")], [atv()], bc())
check("any app name works — no app table in the engine", got, "watch_tv")

# ── 2. the 08:45 oscillation publishes ONE stable state ────────────────────
got, out = run([snap("TV"), snap("7plus"), snap("TV"), snap("Disney+")],
               [atv()], bc())
check("TV <-> app oscillation stays watch_tv throughout", got, "watch_tv")
check("  and never holds", out["held_now"], False)

# ── 3. inputs still route; no display-as-source activity = untouched ───────
got, _ = run([snap("HDMI 2"), snap("HDMI 2")], [atv(summary=True)], bc())
check("input-shaped source still routes to the source activity",
      got, "watch_apple_tv")
got, out = run([snap("7plus"), snap("7plus")], [atv()], None)
check("room with NO tuner activity: app source does not invent watch_tv",
      got != "watch_tv", True)

# ── 4. Live TV and the panel's apps are TWO DIFFERENT THINGS (Dave, 2 Aug):
#       the tuner is live_tv; a built-in app is the app, by name ────────────
_, out = run([snap("TV")], [atv()], bc())
check("tuner reads live_tv", out["self_content"], "live_tv")
_, out = run([snap("7plus")], [atv()], bc())
check("a built-in app reads as the app, by name", out["self_content"], "7plus")
_, out = run([snap("HDMI 2")], [atv(summary=True)], bc())
check("an external input carries no self content", out["self_content"], None)
_, out = run([snap("Disney+"), snap("Disney+", art="on"),
              snap("Disney+", art="on"), snap("Disney+", art="on")],
             [atv()], bc())
check("a dark panel carries no self content", out["self_content"] is None
      or out["state"] == "off", True)

# ── 5. off still wins: dark panel beats any source string ──────────────────
# (settle layer, 2 Aug: art needs two agreeing sweeps to settle, then two
# settled-dark sweeps to confirm — one extra sweep vs the original pin)
got, _ = run([snap("7plus"), snap("7plus", art="on"), snap("7plus", art="on"),
              snap("7plus", art="on")], [atv()], bc())
check("art rest goes off even with a stale app source", got, "off")

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
