"""MUSIC BY NAME FROM ANY VOICE DOOR — register 866 (14 Oct 2026, seen on the box 12:19: "play adele in the office" through the
platform's own assistant → "An unexpected error occurred", the platform's media intent asking a Sonos to search).
Run: python3 tests/voice_music_bench.py
DRIVEN: the automation Core writes (one wildcard sentence, the names other sentences own kept out, the wait for Core's
words), the room from the words or the device, the handler through a stand-in runner, and the reply event.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))

from proos import voicemusic as V  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# 1 · the names other sentences own, as this sentence's slot would hear them
t = V.taken_names([("Bedroom", "Netflix"), ("Office", "Bec’s Top 100")])
check("1 · an app's and a favourite's spoken forms with their room — in the / in / on the … tv", 
      ["netflix in the bedroom" in t, "netflix on the bedroom tv" in t, "bec's top 100 in the office" in t, "bec’s top 100 in office" in t], [True, True, True, True])
cfg = V.voice_music_config(t)
# RE-PINNED, register 879 (seen on the rig 14 Oct): the platform fills the wildcard after the FIRST alternative that fits, so
# "play" ahead of "play some" left "some adele" in the slot — the longest verbs now come first
check("2 · ONE wildcard sentence for the platform's assistant: play some / play me / listen to / put on / play {music} — longest first", cfg["triggers"][0]["command"], ["(play some|play me|listen to|put on|play) {music}"])
check("2 · the slot's verb leftovers are stripped: 'some adele' → 'adele', 'me some adele' → 'adele', 'adele' stays",
      [V.strip_leftovers(w) for w in ("some adele", "me some adele", "adele", "some")], ["adele", "adele", "adele", "some"])
check("2 · the condition keeps it off the names the apps and favourites sentences own", (cfg["conditions"][0]["value_template"], cfg["variables"]["taken"] == t),
      ("{{ (trigger.slots.music | lower | trim) not in taken }}", True))
acts = cfg["actions"]
check("2 · it fires the event with the words, the device that heard them and a reply id, WAITS for Core's words, then answers with them",
      (acts[1]["event"], acts[1]["event_data"]["kind"], acts[1]["event_data"]["music"], acts[2]["wait_for_trigger"][0]["event_type"], acts[2]["timeout"], acts[2]["continue_on_timeout"],
       "wait.trigger.event.data.say" in acts[3]["set_conversation_response"]),
      ("proos_voice", "music", "{{ trigger.slots.music }}", "proos_voice_reply", {"seconds": 12}, True, True))
check("2 · hash-protected like every ProOS sentence automation", bool(cfg["variables"].get("proos_hash")), True)

# 3 · the room
ROOMS = [("office", "Office"), ("bedroom", "Bedroom"), ("family_room", "Family Room")]
check("3 · the room from the words: 'adele in the office' → adele, office; 'jazz in family room' → family_room; no room → None",
      [V.split_room("adele in the office", ROOMS), V.split_room("some jazz in family room", ROOMS), V.split_room("Adele", ROOMS)],
      [("adele", "office"), ("some jazz", "family_room"), ("adele", None)])


class Client:
    def __init__(self):
        self.posted = []

    def device_registry(self):
        return [{"id": "sat1", "area_id": "bedroom"}]

    def _req(self, m, p, b=None):
        self.posted.append((m, p, b))
        return {}


check("3 · no room in the words: the device that heard them (a satellite in the bedroom); an unknown device → none",
      [V.room_of_device(Client(), "sat1"), V.room_of_device(Client(), "zz"), V.room_of_device(Client(), "None")], ["bedroom", None, None])


class Runner:
    def __init__(self, answer):
        self.answer, self.asked, self.played = answer, [], []

    def t_music_search_play(self, args):
        self.asked.append(args)
        return dict(self.answer)

    def _play_option(self, area, o):
        self.played.append((area, o["title"]))
        return {"ok": True, "say": "Office, %s." % o["title"]}


r = Runner({"ok": True, "say": "Office, Adele on Spotify.", "playing_on": "media_player.office_office", "picked": "Adele"})
out = V.handle(Client(), r, ROOMS, {"kind": "music", "music": "adele in the office", "device_id": "None", "cid": "c1"})
check("4 · 'play adele in the office' → the assistant's own music road for the office, the words without the room, Core's own say", (r.asked, out["say"], out["area"]),
      ([{"area_id": "office", "query": "adele"}], "Office, Adele on Spotify.", "office"))
out = V.handle(Client(), r, ROOMS, {"kind": "music", "music": "adele", "device_id": "sat1", "cid": "c2"})
check("4 · 'play adele' from the bedroom satellite → the bedroom", (r.asked[-1], out["area"]), ({"area_id": "bedroom", "query": "adele"}, "bedroom"))
out = V.handle(Client(), r, ROOMS, {"kind": "music", "music": "adele", "device_id": "None", "cid": "c3"})
check("4 · no room anywhere: 'Which room?' — nothing played", (out.get("say"), len(r.asked)), ("Which room?", 2))
r2 = Runner({"ok": True, "asked": True, "say": "I found a few…", "options": [{"kind": "artist", "title": "Adele"}, {"kind": "favourite", "title": "Adele Radio"}]})
out = V.handle(Client(), r2, ROOMS, {"kind": "music", "music": "adele in the office", "cid": "c4"})
check("4 · several kinds fit: a satellite can't take the answer, so the first in the rank plays and is said", (r2.played, out["say"]), ([("office", "Adele")], "Office, Adele."))
r3 = Runner({"error": "nothing found for zzz on Spotify or Sonos Radio"})
out = V.handle(Client(), r3, ROOMS, {"kind": "music", "music": "zzz in the office", "cid": "c5"})
check("4 · nothing found: said with the services, never 'just then'", out["say"], "I couldn't do that — nothing found for zzz on Spotify or Sonos Radio.")
c = Client()
check("5 · the reply is the platform's own event, carrying the id the automation waits on", (V.reply(c, "c1", "Office, Adele on Spotify."), c.posted[-1]),
      (True, ("POST", "/api/events/proos_voice_reply", {"cid": "c1", "say": "Office, Adele on Spotify."})))
check("5 · register 869: the id goes back AS IT CAME (a number stays a number — the platform matches event_data exactly) and the template makes a string",
      (V.reply(c, 1791945637149145, "x"), c.posted[-1][2]["cid"], cfg["actions"][0]["variables"]["cid"].startswith("{{ 'c' ~")), (True, 1791945637149145, True))
ROOT = os.path.join(HERE, "..")
srv = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
check("6 · Core writes the sentence at boot, handles kind music and replies; the module ships",
      ["_vmus.voice_music(_client)" in srv, 'data.get("kind") == "music"' in srv, "_vmus.reply(_client" in srv,
       "proos/voicemusic.py" in open(os.path.join(ROOT, "zipfiles.txt")).read()], [True, True, True, True])
# register 868 (seen on the box 13:21: every voice event died with UnboundLocalError — the music branch re-bound `data` inside
# the thread's function): the event handler's inner function declares it nonlocal; the reply id template is one the
# platform's sandbox allows (no range()).
check("6 · the voice event's thread may re-bind the event (nonlocal); the reply id needs no range()",
      ["nonlocal data" in srv, "range(" not in cfg["actions"][0]["variables"]["cid"]], [True, True])

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
