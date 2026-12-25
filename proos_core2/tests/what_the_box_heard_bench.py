"""WHAT THE BOX ACTUALLY HEARD — register 734.
Run: python3 tests/what_the_box_heard_bench.py

Read on Dave's box, 9 Oct 2026 8:42 pm, through the platform's own recogniser (debug, reads only) and one
harmless question to its agent. The recognitions below are VERBATIM from the box, not a stand-in:
  - "turn off the family room" came back as {name: Family Room} on the Family Room's Sonos (the speaker
    is itself named "Family Room"), not {area: Family Room} — so ProOS's room off was never reached
    (and since 873 it went to the slow road);
  - "set the office volume to 30" came back as {name: Office} on one speaker;
  - "what time is it" was answered with response_type action_done and nothing in success or failed —
    1.0.872 recorded that question as an act.
DRIVEN: direct.resolve_platform / platform_can_take on the box's own answers; ToolRunner.platform_command
on the box's own reply.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_heard_"))

from proos import direct as D  # noqa: E402
from proos import assist as A  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# ── verbatim from the box ──
FAMILY_OFF = {"intent": {"name": "HassTurnOff"}, "slots": {"name": "family room"},
              "details": {"name": {"name": "name", "value": "Family Room", "text": "family room"}},
              "targets": {"media_player.family_room_family_room": {"matched": True}}, "match": True,
              "sentence_template": "<turn> off [<the>] {name}", "unmatched_slots": {}, "source": "builtin"}
OFFICE_VOL = {"intent": {"name": "HassSetVolume"}, "slots": {"name": "office", "volume_level": "30"},
              "details": {"name": {"name": "name", "value": "Office", "text": "office"},
                          "volume_level": {"name": "volume_level", "value": 30, "text": "30"}},
              "targets": {"media_player.office_office": {"matched": True}}, "match": True,
              "sentence_template": "<numeric_value_set> [<the>] {name} volume to {volume:volume_level}[([ ]%)| percent]",
              "unmatched_slots": {}, "source": "builtin"}
OFFICE_LIGHTS = {"intent": {"name": "HassTurnOn"}, "slots": {"area": "office", "domain": "light"},
                 "details": {"area": {"name": "area", "value": "Office", "text": "office"},
                             "domain": {"name": "domain", "value": "light", "text": ""}},
                 "targets": {}, "match": True, "sentence_template": "<turn> on [<all>] [<the>] {area} <light>",
                 "unmatched_slots": {}, "source": "builtin"}
TRIGGER = {"match": True, "source": "trigger", "sentence_template": "turn off [the] bedroom tv"}
TIME_REPLY = {"response": {"speech": {"plain": {"speech": "8:42 PM", "extra_data": None}}, "card": {}, "language": "en",
                           "response_type": "action_done", "speech_slots": {"time": "20:42:43.235525"},
                           "data": {"success": [], "failed": []}},
              "conversation_id": "01M4G0P8S2K8ZRK840HS55ZXJH", "continue_conversation": False}

ROOMS = [("family_room", "Family Room"), ("office", "Office"), ("bedroom", "Bedroom")]

r = D.resolve_platform(FAMILY_OFF, "turn off the family room", None, ROOMS, ())
check("1 · 'turn off the family room' (heard as the speaker's name) is the Family Room's own room off",
      (r or {}).get("tool"), "room_off")
check("1 · …for the Family Room", (r or {}).get("args"), {"area_id": "family_room"})
r = D.resolve_platform(OFFICE_VOL, "set the office volume to 30", None, ROOMS, ())
check("1 · 'set the office volume to 30' is the Office's room volume (where Pro committed it)",
      ((r or {}).get("tool"), (r or {}).get("args")), ("room_volume", {"area_id": "office", "action": "set", "level": 30}))
r = D.resolve_platform(OFFICE_LIGHTS, "turn on the office lights", None, ROOMS, ())
check("1 · the area slot still works as before ('turn on the office lights')", (r or {}).get("tool"), "area_control")
lamp = dict(FAMILY_OFF, slots={"name": "desk lamp"},
            details={"name": {"name": "name", "value": "Desk Lamp", "text": "desk lamp"}},
            targets={"light.desk_lamp": {"matched": True}})
check("1 · a name that is NOT a room is still a device (not ProOS's to map)",
      D.resolve_platform(lamp, "turn off the desk lamp", None, ROOMS, ()), None)
scene = dict(FAMILY_OFF, intent={"name": "HassTurnOn"}, targets={"scene.family_room": {"matched": True}})
check("1 · a SCENE that happens to share a room's name stays a scene, never a room",
      D.resolve_platform(scene, "turn on the family room", None, ROOMS, lambda: [("Family Room", "scene.family_room")]).get("tool"),
      "scene_apply")
check("1 · without ProOS's room list it stays declined (a name ProOS does not own)",
      D.resolve_platform(FAMILY_OFF, "turn off the family room", None, [], ()), None)
check("2 · the box's sentence-trigger answer goes to the platform's agent", D.platform_can_take(TRIGGER, "turn off the bedroom tv"), "trigger")


class _C:
    pass


runner = A.ToolRunner(_C(), lambda t, **f: TIME_REPLY, None, {"id": "u", "is_owner": True})
out = runner.platform_command("what time is it", "HassGetCurrentTime")
check("3 · the box's answer to 'what time is it' is spoken", (out or {}).get("say"), "8:42 PM")
check("3 · …and a question is NOT recorded as an act", runner.actions, [])
check("3 · …its trace says read", [(t["tool"], t["kind"]) for t in runner.trace], [("platform_command", "read")])
runner = A.ToolRunner(_C(), lambda t, **f: dict(TIME_REPLY, response=dict(TIME_REPLY["response"],
                      speech={"plain": {"speech": "Bedroom, TV Off."}})), None, {"id": "u", "is_owner": True})
runner.platform_command("turn off the bedroom tv", "trigger")
check("3 · an activity's sentence (a trigger) IS an act, recorded in the audit", [a["tool"] for a in runner.actions], ["platform_command"])

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
