"""APPS AS INSTANT SENTENCES — "open netflix in the bedroom" — register 853 (the Assist plan, build 2; Dave 14 Oct 08:34 "go on 1-8").
Run: python3 tests/voice_apps_bench.py

DRIVEN: the real voiceapps module with the platform stood in — a project record shaped like Dave's rooms, each device's own
published app list, the platform's automation store, and the proos_voice event the written automation fires. Seen working is
Dave saying "open netflix in the bedroom" and the time read from Core's log — a MANUAL GATE.
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_va_"))

from proos import voiceapps as V  # noqa: E402
from proos import project as P  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


check("1 · an app's spoken names: Disney+ is 'disney+' and 'disney plus'; Netflix is netflix", [V.app_names("Disney+"), V.app_names("Netflix")],
      [["disney+", "disney plus"], ["netflix"]])
sent = V.app_sentences("Bedroom", "Netflix")
# RE-PINNED, register 863: "turn on", "play", "watch", "switch to", "go to" are ways people say it too (seen on the box 14 Oct:
# "turn on Netflix" missed the sentence; "play Netflix" went to the platform's music sentence and the radio)
check("1 · the sentences a person says: open/launch/start/put on/turn on/play/watch … in the bedroom, … on the bedroom tv, the bedroom netflix",
      ["(open|launch|start|put on|turn on|play|watch|switch to|go to) netflix in [the] bedroom" in sent,
       "(open|launch|start|put on|turn on|play|watch|switch to|go to) netflix on [the] bedroom tv" in sent,
       "[the] bedroom netflix" in sent], [True, True, True])
TV = {"entity_id": "media_player.bedroom_tv", "name": "Bedroom TV", "is_display": True, "apps": ["Netflix", "YouTube"]}
ATV = {"entity_id": "media_player.bedroom_apple_tv", "name": "Apple TV", "is_display": False, "apps": ["Netflix", "Disney+", "Apple TV"]}
check("2 · which device: the display when it carries the app, else the first source that does",
      [V.choose_device([TV, ATV], "Netflix")["entity_id"], V.choose_device([TV, ATV], "Disney+")["entity_id"], V.choose_device([TV, ATV], "Stan")],
      ["media_player.bedroom_tv", "media_player.bedroom_apple_tv", None])
check("2 · said at once, the room first; the device named only when it isn't the display",
      [V.app_said("Bedroom", "Netflix", "Bedroom TV", True), V.app_said("Bedroom", "Disney+", "Apple TV", False)],
      ["Bedroom, Netflix.", "Bedroom, Disney+ on the Apple TV."])
# RE-PINNED, register 867 (Dave 14 Oct 12:32: "we confirmed ages ago that the app lists were not reliable from the devices so
# we built the app shortcuts"): the sentences are written from the room's APP SHORTCUTS (Pro), never a device's own list.
SHORTCUTS = [{"app": "netflix", "name": "Netflix", "target": "media_player.bedroom_tv", "method": "select_source", "token": "Netflix"},
             {"app": "disney-plus", "name": "Disney+", "target": "media_player.bedroom_apple_tv", "method": "select_source", "token": "Disney+"},
             {"app": "youtube", "name": "YouTube", "target": "media_player.bedroom_tv", "method": "select_source", "token": "YouTube"},
             {"app": "apple-tv", "name": "Apple TV", "target": "media_player.bedroom_apple_tv", "method": "select_source", "token": "Apple TV"}]
NAMES = {"media_player.bedroom_tv": "Bedroom TV", "media_player.bedroom_apple_tv": "Apple TV"}
rows = V.shortcut_rows("bedroom", "Bedroom", SHORTCUTS, "media_player.bedroom_tv", NAMES)
check("2 · the rows are the shortcuts: app, its device, whether that device is the room's display",
      [(r["app"], r["device"], r["is_display"]) for r in rows],
      [("Netflix", "media_player.bedroom_tv", True), ("Disney+", "media_player.bedroom_apple_tv", False), ("YouTube", "media_player.bedroom_tv", True), ("Apple TV", "media_player.bedroom_apple_tv", False)])
cfg = V.voice_apps_config([("bedroom", "Bedroom", rows), ("study", "Study", [])])
trig = {t["id"]: t for t in cfg["triggers"]}
check("3 · one trigger per (room, shortcut), a room with no shortcuts writes none",
      sorted(trig), ["bedroom|Apple TV", "bedroom|Disney+", "bedroom|Netflix", "bedroom|YouTube"])
check("3 · the action is the platform's own event to Core plus the reply set at once (the platform's own mechanism, 733)",
      [cfg["actions"][0]["event"], cfg["actions"][0]["event_data"]["kind"], "set_conversation_response" in cfg["actions"][1]], ["proos_voice", "app", True])
check("3 · the event names the room, the app, the shortcut's device and the shortcut itself", cfg["variables"]["said"]["bedroom|Disney+"],
      {"say": "Bedroom, Disney+ on the Apple TV.", "area": "bedroom", "app": "Disney+", "device": "media_player.bedroom_apple_tv", "room": "Bedroom",
       "shortcut": {"app": "disney-plus", "target": "media_player.bedroom_apple_tv"}})
check("3 · the automation carries ProOS's hash, so an installer's edit is recognised and left alone", bool(cfg["variables"]["proos_hash"]), True)

# ── the writer, through project.voice_write (one writer for every sentence automation) ──
STORE = {}
SENT = []


class Client:
    def area_registry(self):
        return [{"area_id": "bedroom", "name": "Bedroom"}]

    def entity_registry(self):
        return [{"entity_id": k, "name": v} for k, v in NAMES.items()]

    def _req(self, method, path, body=None):
        SENT.append((method, path))
        if method == "GET":
            if path in STORE:
                return STORE[path]
            raise RuntimeError("HTTP 404")
        if method == "POST":
            STORE[path] = json.loads(json.dumps(body))
        if method == "DELETE":
            STORE.pop(path, None)
        return {}


class Proj:
    @staticmethod
    def load():
        return {"areas": {"bedroom": {"area_id": "bedroom", "name": "Bedroom", "display": "media_player.bedroom_tv", "committed": True}}}


from proos import shortcuts as SC  # noqa: E402
import tempfile as _tf  # noqa: E402
os.environ["PROOS_DATA_DIR"] = _tf.mkdtemp(prefix="proos_vapps_")
SC.set_room("bedroom", SHORTCUTS)
r = V.voice_apps(Client(), Proj.load())
check("4 · written once, with the apps named", [r["action"], r["apps"], r["sentences"] > 0], ["written", ["Apple TV", "Disney+", "Netflix", "YouTube"], True])
r = V.voice_apps(Client(), Proj.load())
check("4 · unchanged the second time — nothing rewritten", r["action"], "unchanged")
STORE["/api/config/automation/config/proos_voice_apps"]["triggers"][0]["command"].append("my own words")
r = V.voice_apps(Client(), Proj.load())
check("4 · an installer's edit is kept — ProOS leaves it alone", r["action"], "kept_edited")
STORE.clear()
SC.set_room("bedroom", [])
r = V.voice_apps(Client(), Proj.load())
check("4 · no shortcuts anywhere: nothing written, nothing to remove", r["action"], "none")
SC.set_room("bedroom", SHORTCUTS)

# ── the event's act ──
CALLS = []
res = V.handle(None, None, {"kind": "app", "area": "bedroom", "app": "Netflix", "device": "media_player.bedroom_tv", "room": "Bedroom"},
               launch=lambda c, p, area, sc: (CALLS.append((area, sc["app"], sc["target"])) or {"ok": True, "confirmed": True}))
check("5 · the event runs the SHORTCUT's launch — the same the app tiles use — on the shortcut's device",
      [CALLS, res["ok"], res.get("launched"), res.get("device")], [[("bedroom", "netflix", "media_player.bedroom_tv")], True, "Netflix", "media_player.bedroom_tv"])
res = V.handle(None, None, {"kind": "app", "area": "bedroom", "app": "Stan", "device": None, "room": "Bedroom"}, launch=lambda *a: {"ok": True})
check("5 · an app with no shortcut in the room is NOT launched on a guess — said as not set up", res.get("error"), "Stan isn't set up in this room — add it under Apps in Pro")
check("5 · an event that isn't an app is ignored; one naming no room or app is refused in words",
      [V.handle(None, None, {"kind": "x"}).get("ignored"), "named no room" in V.handle(None, None, {"kind": "app"}).get("error", "")], [True, True])
src = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
hs = open(os.path.join(ROOT, "proos", "ha_stream.py"), encoding="utf-8").read()
check("6 · Core hears proos_voice on its own stream, writes the sentences at start and on every commit, and the module ships",
      ['"event_type": "proos_voice"' in hs, "_ha_stream.on_voice = _voice_event" in src, src.count("_vapps.voice_apps(_client") == 2,
       "proos/voiceapps.py" in open(os.path.join(ROOT, "zipfiles.txt")).read()], [True, True, True, True])
check("6 · the activities' writer and the apps' writer are ONE writer (project.voice_write)",
      "voice_write(client, VOICE_ACTIVITIES_ID, want)" in open(os.path.join(ROOT, "proos", "project.py"), encoding="utf-8").read(), True)
print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
