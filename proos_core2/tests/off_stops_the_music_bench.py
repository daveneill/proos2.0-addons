"""Off stops the room's music too — run: python3 tests/off_stops_the_music_bench.py

Register 1076 (Dave 29 Oct 21:01, asked "What should Off do in a room that has music on its speaker?" — answered "Off
stops the music too"). Measured that evening in the Bedroom with the recorder running: Watch Apple TV (20:54:37) moved the
Sonos onto its TV input; TV Off (20:55:22) turned the screen off and the Sonos went straight back to "Bass Persuades". Core
held the room Off for its five-minute off window (to 21:00:37) while the music played — no media card, the Activities
widget saying "Off" over the song.

DRIVES the real generator (build_room_scripts) with a stand-in platform, then RENDERS each new step's template with Jinja
against the speaker states that matter (the platform's own template language is Jinja; is_state/state_attr stand in):
 1. TV Off, after the screen is off, waits for the room's speaker to leave its TV input, then stops it
 2. …only when it is playing its own music — never while on the TV input (a Watch pressed meanwhile is that sound)
 3. …never when it is grouped with another room's speaker (that would stop the other room)
 4. …every room speaker, never the display, a source, or an AV receiver (the receiver is already powered off)
 5. a room with no speaker of its own is unchanged
Fails on 1.0.1200: TV Off had no speaker step at all.
"""
import json
import os
import sys
import types

import jinja2

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from proos.generator import build_room_scripts                # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


TV, SON, POD, ATV, AVR = ("media_player.bedroom_tv", "media_player.bedroom_bedroom", "media_player.bedroom_homepod",
                          "media_player.bedroom_apple_tv", "media_player.living_avr")
SOURCE_LISTS = {SON: ["Line-in", "TV"], POD: [], AVR: ["TV", "HEOS Music"]}


class FakeClient:
    def render_template(self, tmpl, *_a, **_k):
        for e, sl in SOURCE_LISTS.items():
            if ("'%s','source_list'" % e) in tmpl:
                return json.dumps(sl)
        return "[]"

    def _req(self, *_a, **_k):
        return {}


def dev(entity, integration, dc=None):
    return types.SimpleNamespace(entity=entity, integration=integration, device_class=dc, name=entity)


LBL = {TV: "TV", SON: "Bedroom", POD: "HomePod", ATV: "Apple TV", AVR: "Marantz"}


def room(audio_devs, comm_audio=None):
    c = types.SimpleNamespace(area="Bedroom", area_id="bedroom", display=dev(TV, "samsungtv_smart", "tv"),
                              sources=[dev(ATV, "apple_tv")], audio=audio_devs, display_is_source=True,
                              display_input="TV", label_for=lambda d: LBL.get(d.entity, d.entity))
    comm = {"routes": {ATV: {"input": "HDMI 2"}}, "off_state": "full"}
    if comm_audio:
        comm["audio"] = comm_audio
    return build_room_scripts(FakeClient(), c, comm)["proos_bedroom_tv_off"]


# Jinja with the two platform helpers the steps use, over a given set of states
def render(tmpl, states):
    env = jinja2.Environment()
    env.globals["is_state"] = lambda e, v: (states.get(e) or {}).get("state") == v
    env.globals["state_attr"] = lambda e, k: ((states.get(e) or {}).get("attributes") or {}).get(k)
    return env.from_string(tmpl).render().strip()


def sonos(state, source=None, group=None):
    a = {}
    if source:
        a["source"] = source
    if group is not None:
        a["group_members"] = group
    return {SON: {"state": state, "attributes": a}}


# 1. the Bedroom: Sonos as the TV-audio speaker (auto-detected by its TV input)
off = room([dev(SON, "sonos", "speaker")])
seq = off["sequence"]
aliases = [s.get("alias") for s in seq]
i_tv = aliases.index("Turn off the TV")
check("the screen still goes off first, then the speaker steps", aliases[i_tv + 1:],
      ["Let Bedroom leave the TV input", "Stop Bedroom (Off stops the room's music)"])
wait, stop = seq[i_tv + 1], seq[i_tv + 2]
check("it waits for the speaker to leave its TV input, at most 15 s, and carries on either way",
      (wait["timeout"], wait["continue_on_timeout"]), ({"seconds": 15}, True))
check("…the wait ends when the speaker resumes its own music", render(wait["wait_template"], sonos("playing")), "True")
check("…and holds while it is still on the TV input", render(wait["wait_template"], sonos("playing", "TV")), "False")
cond = stop["if"][0]["value_template"]
check("the Sonos back on its own song after Off (20:55 Bedroom): STOPPED", render(cond, sonos("playing")), "True")
check("the step it runs is a stop of that speaker",
      (stop["then"][0]["action"], stop["then"][0]["target"]), ("media_player.media_stop", {"entity_id": SON}))
check("still on the TV input (a Watch was pressed meanwhile): NOT stopped", render(cond, sonos("playing", "TV")), "False")
check("already resting: nothing sent", render(cond, sonos("idle")), "False")
check("grouped with another room's speaker: NOT stopped (it would stop that room too)",
      render(cond, sonos("playing", group=[SON, "media_player.office_office"])), "False")
check("a group of just itself counts as on its own", render(cond, sonos("playing", group=[SON])), "True")
check("the description says it stops the music", off["description"], "Sleeps the sources, turns the screen off and stops the room's music.")

# 2. a room speaker of any brand beside it is stopped too; the display and the source never are
off2 = room([dev(SON, "sonos", "speaker"), dev(POD, "apple_tv", "speaker")])
stopped = [s["then"][0]["target"]["entity_id"] for s in off2["sequence"] if s.get("then")]
check("every room speaker is stopped — the Sonos and a HomePod", stopped, [SON, POD])
check("never the display or a source", not ({TV, ATV} & set(stopped)))

# 3. an AV receiver room: the receiver is powered off by its own step, never 'stopped'
off3 = room([dev(AVR, "denonavr", "receiver")], {"mode": "avr", "entity": AVR, "inputs": {}, "broadcast": None, "power": True})
check("AV receiver room: powered off as before, no stop step for it",
      ([s.get("alias") for s in off3["sequence"]].count("Power off AV receiver"), any(s.get("then") for s in off3["sequence"])), (1, False))

# 4. a room on the TV's own speakers: unchanged
off4 = room([])
check("no speaker in the room: TV Off unchanged", [s.get("alias") for s in off4["sequence"]], ["Sleep Apple TV", "Settle", "Turn off the TV"])
check("…and its description too", off4["description"], "Sleeps the sources and turns the screen off.")

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
