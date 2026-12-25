"""A TV OR SPEAKER IS NEVER POWERED RAW BY VOICE — register 732.
Run: python3 tests/voice_never_powers_a_tv_raw_bench.py

Found while designing stage A4 (9 Oct 2026), in my own 1.0.872 (register 731), before it reached the box:
"turn off the bedroom TV" is recognised by the platform as HassTurnOff on a NAMED media player, and 872
handed every such sentence to the platform's own agent — which switches that one box off and leaves the
Apple TV, the soundbar and the input where they were. A room's AV power is choreographed by its
activities (Pro's law: "media power is choreographed per room — use room_activity").

DRIVEN: direct.platform_can_take over platform-shaped recognitions.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))

from proos import direct as D  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


def R(intent, slots=None, targets=()):
    slots = dict(slots or {})
    return {"intent": {"name": intent}, "slots": slots,
            "details": {k: {"name": k, "value": v, "text": str(v)} for k, v in slots.items()},
            "targets": {t: {"matched": True} for t in targets}, "match": True,
            "source": "builtin", "fuzzy_match": False}


ROOMS = [("bedroom", "Bedroom"), ("office", "Office")]
take = lambda rec, text: D.platform_can_take(rec, text, ROOMS)  # noqa: E731

check("'turn off the bedroom tv' (a named TV): not the platform's agent — Assist runs TV Off",
      take(R("HassTurnOff", {"name": "Bedroom TV"}, ["media_player.bedroom_tv"]), "turn off the bedroom tv"), None)
check("'turn on the bedroom apple tv': not powered raw either",
      take(R("HassTurnOn", {"name": "Bedroom Apple TV"}, ["media_player.bedroom_apple_tv"]), "turn on the bedroom apple tv"), None)
check("'turn off the speakers in the office' (media_player domain, a room): not raw",
      take(R("HassTurnOff", {"area": "Office", "domain": "media_player"}, ["media_player.office_office"]),
           "turn off the speakers in the office"), None)
check("…even when the platform names no target, the domain alone declines it",
      take(R("HassTurnOff", {"area": "Office", "domain": "media_player"}), "turn off the speakers in the office"), None)
# what stays the platform's
check("a fan in a room still goes to the platform's agent",
      take(R("HassTurnOn", {"area": "Office", "domain": "fan"}, ["fan.office"]), "turn on the fan in the office"), "HassTurnOn")
check("a named lamp still goes to the platform's agent",
      take(R("HassTurnOn", {"name": "Desk Lamp"}, ["light.desk_lamp"]), "turn on the desk lamp"), "HassTurnOn")
check("a named speaker's volume is not power: still the platform's",
      take(R("HassSetVolume", {"name": "Office", "volume_level": 30}, ["media_player.office_office"]), "set office volume to 30"),
      "HassSetVolume")
# ProOS's own room off is untouched
r = D.resolve_platform(R("HassTurnOff", {"area": "Bedroom"}), "turn off the bedroom", None, ROOMS, ())
check("'turn off the bedroom' is still ProOS's own room_off", (r or {}).get("tool"), "room_off")

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
