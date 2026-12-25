"""
Assist fast-path retirement bench — run: python3 tests/assist_fastpath_retired_bench.py

Assist Redesign A3 (6 Aug, Dave chose "retire it fully"): the regex reflex that
answered common commands before the model is GONE. One brain now — every request
reasons over the tools. This bench proves the reflex is gone AND that everything
it used to own is still reachable, as a tool the model drives:
  lights on/off/dim -> area_control (light)
  everything off    -> room_off / room_activity
  volume/mute       -> room_volume (endpoint-resolved, deterministic mute)
  pause/play/next    -> room_media
  and room_status is there to LOOK before acting.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import assist                                        # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


# ── the reflex is actually gone ──────────────────────────────────────────────
check("no _fast_intent function", not hasattr(assist, "_fast_intent"))
for r in ("_FAST_OFF", "_FAST_ON", "_FAST_DIM", "_FAST_ROOM_OFF",
          "_FAST_VOL", "_FAST_MUTE", "_FAST_PAUSE", "_ROOM_TAIL"):
    check("no %s regex" % r, not hasattr(assist, r))

# ── everything the reflex owned is a tool the model can drive ────────────────
names = [t["name"] for t in assist.TOOLS]
for tool in ("area_control", "room_off", "room_activity",
             "room_volume", "room_media", "room_status"):
    check("tool present: %s" % tool, tool in names)

# ── the endpoint resolver the tools share is still here (kept from the old path)
check("_room_vol_targets kept", hasattr(assist, "_room_vol_targets"))
check("_area_from_text kept", hasattr(assist, "_area_from_text"))

# ── chat() no longer has a 'local' short-circuit ────────────────────────────
import inspect                                                   # noqa: E402
# THE SOURCE MINUS ITS COMMENTS (register 486; the lesson is register 474's).
# This read the raw source, so the moment register 486's comment EXPLAINED
# that the old path "returned provider local", the check failed — a bench
# tripped by prose about the very thing it forbids. A bench must read code.
src = "\n".join(l for l in inspect.getsource(assist.chat).split("\n")
                if not l.lstrip().startswith("#"))
check("chat() has no fast-path call", "_fast_intent" not in src)
check("chat() no longer returns provider 'local'", '"local"' not in src and "'local'" not in src)

# ── RE-PINNED WITH CAUSE, REGISTER 486 ──────────────────────────────────────
# A direct path is back. This bench is the record of WHY the last one was
# retired, so it is the right place to pin the difference rather than let the
# file quietly go on describing a product that no longer exists.
#
# THE OLD PATH ANSWERED. It held the regexes AND the doing, inside assist.py,
# returning provider "local" — so every new phrase was a new patch and the
# answers drifted from what the tools would have done.
#
# THE NEW PATH ONLY POINTS. It turns a sentence into a tool call and hands it
# to the same ToolRunner the model uses. It cannot answer, cannot control, and
# cannot drift, because the doing was never moved out of the tools.
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "fixtures"))
import platform_sentences as _PS  # the platform's recogniser, stood in (5 Oct 2026)
# 5 Oct 2026: the sentence is recognised by the PLATFORM; ProOS maps the intent (Dave's ruling)
check("the direct path is a module of its own", hasattr(assist, "_direct"))
_d = assist._direct
_src = inspect.getsource(_d)
check("  it does not control anything itself",
      not any(w in _src for w in ("call_service", "_req(", "urllib", "requests.")))
check("  it does not answer anything itself — every hit names a tool",
      all("tool" in h for h in _hits()) if (_hits := lambda: [
          x for x in [_d.resolve_platform(_PS.recognise(t, ["A"]), t, None, [("a", "A")], ()) for t in
                      ("a off", "a on", "a lights off", "a volume up", "mute a",
                       "pause a", "next in a")] if x]) else True)
check("  and the tools it names are the SAME ones the model drives",
      set(h["tool"] for h in _hits()) <= set(t["name"] for t in assist.TOOLS))
check("  every one of them is an ACT tool the old path also owned",
      set(h["tool"] for h in _hits())
      <= {"area_control", "room_off", "room_on", "room_volume", "room_media",
          "scene_apply"})
# THE LAW OF THE MODULE. Anything less than certain belongs to the model, and
# that is what stops this becoming a patch per phrase all over again.
for _miss in ("what is playing in a", "is a off", "turn a off and mute b",
              "play jazz in a", "turn a down then up", "a", "set the volume to 300 in a",
              "how loud is a", "make a warmer"):
    check("  not certain -> the model: %r" % _miss,
          _d.resolve_platform(_PS.recognise(_miss, ["A"]), _miss, None, [("a", "A")], ()) is None)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
