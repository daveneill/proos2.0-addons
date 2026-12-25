"""An Apple TV is put to sleep with its own sleep command — never by disconnecting its driver (register 1032) — DRIVEN.
Run: python3 tests/apple_tv_sleeps_without_disconnecting_bench.py

Found 27 Oct (register 1030, F2): ProOS's "Sleep Apple TV" step was remote.turn_off, which in the platform's code CLOSES
the driver's connection and stops it reconnecting. The Apple TV slept only because the TV's power-off reached it over
HDMI, and ProOS heard nothing from it — Siri Remote, AirPlay, an app — until the next Watch. Measured the same day on
Dave's Bedroom Apple TV (driver 0.18.0+proos.6, tvOS 27): media_player.turn_off put it to sleep within 4 s, the TV went off
with it, and the driver stayed connected.

DRIVES the real generator (build_room_scripts) and the script builder's command (build_command) with a stand-in platform
that DOES report each device's paired remote (so the remote path is really taken where it applies):
 1. TV Off sleeps the Apple TV with media_player.turn_off on the Apple TV itself
 2. …and never sends remote.turn_off to the Apple TV's remote
 3. resting the Apple TV while watching the Shield uses the same real sleep
 4. the Shield still sleeps by its remote (it reports 'on' again after media_player.turn_off — unchanged)
 5. the script builder's "Sleep" for an Apple TV is media_player.turn_off; for a Shield it is still the remote
 6. "Wake" is unchanged (reconnect, then power on)
"""
import json
import os
import sys
import types

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from proos.generator import build_room_scripts                # noqa: E402
from proos import commands                                     # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


TV = "media_player.bedroom_tv"
SHIELD = "media_player.bedroom_shield_2"
ATV = "media_player.bedroom_apple_tv"
REMOTE = {ATV: "remote.bedroom_apple_tv", SHIELD: "remote.bedroom_shield"}
PLATFORM = {ATV: "apple_tv", SHIELD: "androidtv_remote"}


class FakeClient:
    """Answers the two questions the code asks the platform: a device's paired remote, and (for the script builder)
    one device's facts."""

    def render_template(self, tmpl, *_a, **_k):
        for mp, rem in REMOTE.items():
            if json.dumps(mp) in tmpl:
                if "device_entities(device_id(" in tmpl and "ns.r" in tmpl:
                    return json.dumps([rem])
                if "'sf':" in tmpl:
                    return json.dumps({"sf": 128 | 256, "src": [], "dc": None, "name": mp,
                                       "platform": PLATFORM[mp], "remote": rem})
        return "[]"

    def _req(self, *_a, **_k):
        return {}


def dev(entity, integration, dc=None):
    return types.SimpleNamespace(entity=entity, integration=integration, device_class=dc, name=entity)


c = types.SimpleNamespace(area="Bedroom", area_id="bedroom", display=dev(TV, "samsungtv_smart", "tv"),
                          sources=[dev(SHIELD, "androidtv_remote", "tv"), dev(ATV, "apple_tv")], audio=[],
                          display_is_source=True, display_input="TV",
                          label_for=lambda d: {SHIELD: "Shield", ATV: "Apple TV", TV: "TV"}.get(d.entity, d.entity))
COMM = {"routes": {SHIELD: {"input": "HDMI 1"}, ATV: {"input": "HDMI 2"}}, "audio": {"mode": "tv"}, "off_state": "full"}
scripts = build_room_scripts(FakeClient(), c, COMM)


def flat(steps):
    out = []
    for s in steps:
        out.append(s)
        for k in ("then", "else", "sequence"):
            out.extend(flat(s.get(k) or []) if isinstance(s.get(k), list) else [])
    return out


def acts(oid):
    return [(x.get("action"), str((x.get("target") or {}).get("entity_id") or ""))
            for x in flat((scripts.get(oid) or {}).get("sequence") or []) if x.get("action")]


off = acts("proos_bedroom_tv_off")
check("1 · TV Off sleeps the Apple TV with its own sleep (media_player.turn_off on the Apple TV)",
      ("media_player.turn_off", ATV) in off)
check("2 · …and never disconnects its driver (no remote.turn_off to the Apple TV's remote)",
      ("remote.turn_off", REMOTE[ATV]) in off, False)
ws = acts("proos_bedroom_watch_shield")
check("3 · watching the Shield rests the Apple TV with the same real sleep",
      ("media_player.turn_off", ATV) in ws and ("remote.turn_off", REMOTE[ATV]) not in ws)
check("4 · the Shield still sleeps by its remote in TV Off", ("remote.turn_off", REMOTE[SHIELD]) in off)
wa = acts("proos_bedroom_watch_apple_tv")
check("4 · …and when resting it while watching the Apple TV", ("remote.turn_off", REMOTE[SHIELD]) in wa)

sa = commands.build_command(FakeClient(), ATV, "sleep")["step"]
check("5 · script builder: Sleep for an Apple TV is media_player.turn_off on the Apple TV",
      (sa.get("action"), sa["target"]["entity_id"]), ("media_player.turn_off", ATV))
ss = commands.build_command(FakeClient(), SHIELD, "sleep")["step"]
check("5 · …for a Shield it is still its remote", (ss.get("action"), ss["target"]["entity_id"]),
      ("remote.turn_off", REMOTE[SHIELD]))
wk = commands.build_command(FakeClient(), ATV, "wake")["step"]
check("6 · Wake is unchanged: reconnect, then power on",
      [x.get("action") for x in wk.get("then") or [] if x.get("action")], ["remote.turn_on", "media_player.turn_on"])

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
