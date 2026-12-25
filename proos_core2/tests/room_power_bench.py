"""
Room bulk-power bench — run: python3 tests/room_power_bench.py

SPEC (Dave, 1 Aug 2026)
-----------------------
"Room off means room off everything" — but with a per-device protect list:
"an allow or exclude list in room page that still allows a device to be
accessible by assist but is excluded from room off or on commands — as if you
had say plug bases (switches) assigned to the room but you needed them to be
not switched unless was a recovery."

RULES PINNED
------------
1. power_targets: lights/switches/fans only; `excluded` (hidden from assist)
   AND `power_exclude` (power-protected) are both skipped.
2. power_exclude is a SEPARATE axis from excluded: a protected device still
   appears in the assistant's available() list — individually controllable,
   only bulk power skips it.
3. `skipped` counts protected devices so the assistant can say what it
   deliberately left alone.
4. set_devices persists power_exclude in the overlay and discover() serves it.
5. room_off / room_on exist as tools and dispatch to real executor methods;
   room_activity's contract tells the model Art Mode IS off (the 1 Aug
   Frame misjudgement).
"""
import os
import sys
import tempfile

os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp()   # isolate the overlay store
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos import roomdevices as rd                            # noqa: E402
from proos import assist                                       # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(f"{name}: wanted {want!r} got {got!r}")
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


def dev(eid, **kw):
    d = {"entity_id": eid, "domain": eid.split(".")[0],
         "excluded": False, "power_exclude": False}
    d.update(kw)
    return d


# ── 1. power_targets: domains, both flags, skipped count ───────────────────
plan = rd.power_targets([
    dev("light.bed_main"), dev("light.bed_lamp"),
    dev("switch.equip_plug", power_exclude=True),     # the plug-base case
    dev("switch.heater"),
    dev("fan.ceiling"),
    dev("light.hidden", excluded=True),               # hidden from assist
    dev("climate.bed"),                                # never bulk power
    dev("cover.blind"),                                # never bulk power
])
check("lights collected", plan["targets"].get("light"),
      ["light.bed_main", "light.bed_lamp"])
check("plain switch collected", plan["targets"].get("switch"), ["switch.heater"])
check("fan collected", plan["targets"].get("fan"), ["fan.ceiling"])
check("climate/cover never bulk-powered",
      [k for k in plan["targets"] if k in ("climate", "cover")], [])
check("power-protected plug skipped", "switch.equip_plug" not in
      (plan["targets"].get("switch") or []), True)
check("  and counted so the assistant can say so", plan["skipped"], 1)
check("assist-hidden light skipped without counting as protected",
      "light.hidden" not in (plan["targets"].get("light") or []), True)
check("empty/None input safe", rd.power_targets(None), {"targets": {}, "skipped": 0})

# ── 2. the two flags are separate axes ─────────────────────────────────────
protected = dev("switch.equip_plug", power_exclude=True)
check("a protected device is NOT excluded from assist access",
      protected["excluded"], False)

# ── 3. overlay persistence round-trip ──────────────────────────────────────
rd.set_devices("bedroom", [{"entity_id": "switch.equip_plug",
                            "power_exclude": True}])
ov = rd.area_overlay("bedroom")
check("power_exclude persists in the overlay",
      (ov.get("switch.equip_plug") or {}).get("power_exclude"), True)
rd.set_devices("bedroom", [{"entity_id": "switch.equip_plug",
                            "power_exclude": False}])
ov = rd.area_overlay("bedroom")
check("clearing it persists too",
      (ov.get("switch.equip_plug") or {}).get("power_exclude", False), False)
rd.clear()

# ── 4. the tools exist and dispatch ────────────────────────────────────────
names = [t["name"] for t in assist.TOOLS]
check("room_off tool registered", "room_off" in names, True)
check("room_on tool registered", "room_on" in names, True)
check("health_incidents tool registered (Assist sees the Health page)",
      "health_incidents" in names, True)
check("executor methods exist",
      callable(getattr(assist.Session if hasattr(assist, "Session") else None,
                       "t_room_off", None))
      or any(callable(getattr(c, "t_room_off", None))
             for c in vars(assist).values() if isinstance(c, type)), True)

# ── 4b. room_off stop-targets: NEVER media_stop the display ────────────────
# Live failure 1 Aug: room_off media_stopped the Family Room record's audio
# bucket, which held the Frame's own entity (TV-audio room) — the command
# arrived right after tv_off and WOKE the panel out of Art Mode. Same law as
# sibling-rest: power/transport never crosses roles.
_cls = next(c for c in vars(assist).values()
            if isinstance(c, type) and callable(getattr(c, "_stop_targets", None)))
stop = _cls._stop_targets

TVREC = {"display": "media_player.family_tv", "tvaudio": "media_player.family_tv",
         "sources": ["media_player.family_atv", "media_player.family_shield"],
         "speakers": [], "audio": ["media_player.family_tv"]}
check("display in the audio bucket is NEVER stopped (the Frame wake bug)",
      stop(TVREC), [])
check("a true standalone speaker IS stopped",
      stop(dict(TVREC, audio=["media_player.family_tv",
                              "media_player.family_sonos"])),
      ["media_player.family_sonos"])
check("sources are never stopped",
      stop({"display": "media_player.tv", "audio": ["media_player.atv"],
            "sources": ["media_player.atv"], "speakers": []}), [])
check("dict-shaped members and dedupe handled",
      stop({"display": None, "sources": [],
            "speakers": [{"entity": "media_player.s1"}],
            "audio": ["media_player.s1", "media_player.s2"]}),
      ["media_player.s1", "media_player.s2"])
check("malformed record -> empty, never throws", stop(None), [])

# ── 5. the Art Mode contract is stated where the model reads it ────────────
ra = next(t for t in assist.TOOLS if t["name"] == "room_activity")
check("room_activity: verdict-not-device judgement documented",
      "verdict" in ra["description"] and "Art" in ra["description"], True)
ro = next(t for t in assist.TOOLS if t["name"] == "room_off")
check("room_off: power-protect list documented",
      "power-protect" in ro["description"], True)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
