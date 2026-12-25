"""Assist says it happened only when the devices show it — otherwise it says it was sent.
run: python3 tests/assist_says_sent_until_confirmed_bench.py

Register 1082 — stage 3 of the Device Truth Review (docs/ProOS_Device_Truth_Review_2026-10-30.md, F1–F4). Dave, 30 Oct
06:56: "3. yes" (Assist only states a result after reading the devices back, otherwise "sent"); "if a device can not
confirm then it can only send". Before this, the quick replies ("Office is off.", "Lights on in the Office.",
"Playing.") were composed before the command and spoken whenever the call didn't error — the devices were never read.

DRIVEN: assist._act_confirmed with a stand-in client whose snapshot answers as the devices would (lights that switch, a
light that stays on, a room whose sensor says off or still on), direct.say_for / direct.sent_for for the words. The last
block is a WIRING pin (source check, named as such). Fails on 1.0.1206: _act_confirmed and sent_for do not exist.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import assist as A, direct as D                    # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s\n        wanted %r\n        got    %r" % (name, want, got))


class Client:
    """Answers each read from a script of snapshots, one per read (the last one repeats)."""
    def __init__(self, *snaps):
        self.snaps, self.reads = list(snaps), 0

    def snapshot(self, ents):
        s = self.snaps[min(self.reads, len(self.snaps) - 1)]
        self.reads += 1
        return {e: s[e] for e in ents if e in s}


nosleep = lambda _s: None
L1, L2, SENS = "light.office_ceiling", "light.office_lamp", "sensor.proos_activity_office"
LIGHTS_OFF = {"domain": "light", "action": "turn_off", "area_id": "office"}
out_lights = {"ok": True, "target_ids": [L1, L2]}

# 1. lights: confirmed only when every light the act moved reports it
c = Client({L1: {"state": "on"}, L2: {"state": "on"}}, {L1: {"state": "off"}, L2: {"state": "off"}})
check("both Office lights report off on the second read → confirmed", A._act_confirmed(c, "area_control", LIGHTS_OFF, out_lights, wait_s=5, sleep=nosleep), True)
c = Client({L1: {"state": "off"}, L2: {"state": "on"}})
check("one light stays on (an offline bulb) → NOT confirmed", A._act_confirmed(c, "area_control", LIGHTS_OFF, out_lights, wait_s=0, sleep=nosleep), False)
check("…so Assist says it is switching them, not that they are off",
      D.sent_for("area_control", LIGHTS_OFF, "Office"), "Switching the Office lights off.")
check("…while a confirmed act keeps its done-words",
      D.say_for("area_control", LIGHTS_OFF, "Office") in ("Office lights, off.", "Lights off in the Office."), True)

# 2. room off: the room's own state (Core's, from the devices) is the read-back
c = Client({SENS: {"state": "off"}})
check("room off and the room reads off → confirmed", A._act_confirmed(c, "room_off", {"area_id": "office"}, {"ok": True}, wait_s=0, sleep=nosleep), True)
c = Client({SENS: {"state": "on"}})
check("room off but the TV still reports power → NOT confirmed", A._act_confirmed(c, "room_off", {"area_id": "office"}, {"ok": True}, wait_s=0, sleep=nosleep), False)
check("…said as sent: 'Switching the Office off.'", D.sent_for("room_off", {"area_id": "office"}, "Office"), "Switching the Office off.")
check("a possessive room takes no article: 'Switching Bec's Office off.'", D.sent_for("room_off", {}, "Bec's Office"), "Switching Bec's Office off.")

# 3. volume and transport: their own read-back decides
check("volume read back as moved → confirmed", A._act_confirmed(None, "room_volume", {"action": "up"}, {"ok": True, "confirmed": True}), True)
check("volume read back as NOT moved → not confirmed", A._act_confirmed(None, "room_volume", {"action": "up"}, {"ok": True, "confirmed": False}), False)
check("…said as 'Turning the Office up.'", D.sent_for("room_volume", {"action": "up"}, "Office"), "Turning the Office up.")
check("play not confirmed → 'Starting it.' (never 'Playing.')", D.sent_for("room_media", {"action": "play"}), "Starting it.")

# 4. nothing can be read
check("a scene has nothing to read back → None (said as sent)", A._act_confirmed(None, "scene_apply", {"scene": "goodnight"}, {"ok": True}), None)
check("…'Setting Goodnight.'", D.sent_for("scene_apply", {}, scene_name="Goodnight"), "Setting Goodnight.")
check("an act that errored is never confirmed", A._act_confirmed(None, "room_off", {"area_id": "office"}, {"error": "x"}), False)

# 4b. 1082b — the platform's own agent and the AI's plans
class R:
    client = Client({L1: {"state": "off"}})
check("the platform's agent turned a light off and it reads off → its words stand",
      A.ToolRunner._platform_confirmed(R(), [L1], "lights_off", wait_s=0, sleep=nosleep), True)
check("…a blind it says it closed, with nothing on/off to read → 'Sent.' (not confirmed)",
      A.ToolRunner._platform_confirmed(R(), ["cover.office_blind"], "blinds_close", wait_s=0, sleep=nosleep), False)
check("an AI plan with an app check still to run is not confirmed (said 'Sent to …')",
      A._plan_confirmed(None, [{"tool": "app_launch", "args": {}, "result": {"ok": True, "verify": {"device": "x"}}}]), False)
check("an AI plan whose light step reads back → confirmed",
      A._plan_confirmed(Client({L1: {"state": "off"}, L2: {"state": "off"}}), [{"tool": "area_control", "args": LIGHTS_OFF, "result": out_lights}]), True)

# 5. WIRING (source check, named as such)
src = open(os.path.join(HERE, "..", "proos", "assist.py"), encoding="utf-8").read()
check("wiring: the act-time sentence is chosen after reading back", "if _act_confirmed(client, tool, args, out) is not True:" in src, True)
check("wiring: the tool's result reaches the read-back", "self.on_act(name, args or {}, out)" in src, True)
check("wiring: the fast road's reply is the sentence settled on after the read-back",
      'reply = (runner.said_for_act.get(_say_key(_hit["tool"], _hit["args"])) or _hit["say"]' in src, True)
check("wiring: nothing to say and nothing confirmed is 'Sent.', not 'Done.'",
      '("Done." if isinstance(_out, dict) and _out.get("confirmed") is True else "Sent.")' in src, True)
check("wiring: area lights hand their entities to the read-back", 'out["target_ids"] = [d.get("entity_id") for d in targets' in src, True)

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
