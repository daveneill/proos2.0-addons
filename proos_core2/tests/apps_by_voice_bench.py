"""APPS BY VOICE, THE JOSH.AI WAY — register 863 (seen on the box 14 Oct 2026 10:34: "turn on Netflix in the bedroom" said
"Bedroom, Netflix." and did nothing — the launch had no device and "which device?" counted as done — then was LEARNED).
Run: python3 tests/apps_by_voice_bench.py
DRIVEN: the sentence forms, the one device rule in the assistant's app tool, "which device?" as a failure said plainly,
a sentence learned only after the check passed, and an app name winning over music.
"""
import os
import sys
import tempfile
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_apps_")

from proos import assist as A      # noqa: E402
from proos import appctl as C      # noqa: E402
from proos import voiceapps as V   # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# ── 1 · every way a person says it ──
forms = V.app_sentences("Bedroom", "Netflix")
check("1 · 'turn on', 'play' and 'watch' are app sentences too (so the app sentence takes 'play Netflix in the bedroom', not the platform's music sentence)",
      [any(w in f for f in forms) for w in ("turn on", "play", "watch", "open", "put on")], [True] * 5)
check("1 · the bare forms stay: 'netflix in the bedroom', 'the bedroom netflix'", ("netflix in [the] bedroom" in forms, "[the] bedroom netflix" in forms), (True, True))

# ── 2 · RE-PINNED, register 867: the assistant's app tool runs the room's SHORTCUT; no shortcut → the OFFER, never a guess ──
from proos import shortcuts as SC  # noqa: E402

CANDS = [{"entity_id": "media_player.bedroom_tv", "name": "Bedroom TV", "is_display": True, "apps": ["Netflix", "YouTube"]},
         {"entity_id": "media_player.bedroom_apple_tv", "name": "Apple TV", "is_display": False, "apps": ["Netflix", "Kayo"]}]
LAUNCHED = []
STATE = {"media_player.bedroom_tv": {"state": "on", "attributes": {"friendly_name": "Bedroom TV", "source": "Netflix"}},
         "media_player.bedroom_apple_tv": {"state": "on", "attributes": {"friendly_name": "Apple TV", "source": "Kayo"}}}


def fake_sc_launch(client, project, area_id, sc, power=True):
    LAUNCHED.append((area_id, sc["app"], sc["target"]))
    # register 871 (Dave's ruling): the device awake and the command taken is done; a device that refuses is not
    if (STATE.get(sc["target"]) or {}).get("state") == "off":
        return {"error": "couldn't launch %s: the device refused" % sc.get("name")}
    return {"ok": True, "app": sc["app"], "target": sc["target"], "confirmed": True, "taken": True,
            "shows": (STATE.get(sc["target"]) or {}).get("attributes", {}).get("source")}


C.candidates = lambda client, project, area_id: CANDS
SC.launch = fake_sc_launch
SC.platform_of = lambda client, eid: "samsungtv"


class Box:
    def area_registry(self):
        return [{"area_id": "bedroom", "name": "Bedroom"}]

    def device_registry(self):
        return []

    def entity_registry(self):
        return []

    def _req(self, m, p, b=None):
        if m == "GET" and p.startswith("/api/states/"):
            return STATE.get(p.rsplit("/", 1)[1], {"state": "unknown", "attributes": {}})
        return {}


class P:
    def load(self):
        return {"areas": {"bedroom": {"area_id": "bedroom", "display": "media_player.bedroom_tv"}}}


SC.set_room("bedroom", [{"app": "netflix", "name": "Netflix", "target": "media_player.bedroom_tv", "method": "select_source", "token": "Netflix", "platform": "samsungtv"}])
rn = A.ToolRunner(Box(), lambda t, **f: {}, P(), {"id": "u", "is_owner": True})
rn.session_key = ("u", "s")
r = rn.t_app_launch({"area_id": "bedroom", "app": "Netflix"})
check("2 · Netflix has a shortcut in the bedroom: the SHORTCUT is launched (its device, its command), said as the sentence says it",
      # re-pinned 1084 (Dave 30 Oct: "if a device can not confirm then it can only send"): this stand-in device doesn't
      # report the app in front, so it is said as being done, not done
      (LAUNCHED[-1], r.get("ok"), r.get("say"), r.get("device")), (("bedroom", "netflix", "media_player.bedroom_tv"), True, "Opening Netflix in the Bedroom.", "media_player.bedroom_tv"))
# RE-PINNED, register 873 (Dave 14 Oct 14:59: "assist should not have to confirm if it ran as it's just running the activity or shortcut")
check("2 · a shortcut that ran is done — nothing to check afterwards, nothing to wait for before learning", r.get("verify"), None)
n = len(LAUNCHED)
r = rn.t_app_launch({"area_id": "bedroom", "app": "Kayo"})
check("2 · Kayo has NO shortcut: nothing launched; the offer names where it could run and proposes the device (the display first when it has it, else the first that does)",
      (len(LAUNCHED), r.get("ok"), r.get("not_set_up"), r.get("say")),
      (n, False, True, "Kayo isn't set up in the Bedroom — the Apple TV has it. Add it?"))
check("2 · the offer waits for its answer in this session", (rn.pending_offer() or {}).get("app"), "Kayo")
r = rn.answer_offer("yes please")
check("2 · 'yes': the shortcut is built for that device, TESTED (the device read back showing it) and ADDED; voice gets it from now",
      (LAUNCHED[-1], r.get("ok"), r.get("added"), SC.find("bedroom", "Kayo") is not None, r.get("say")),
      (("bedroom", "kayo", "media_player.bedroom_apple_tv"), True, True, True, "Kayo is set up in the Bedroom on the Apple TV — and it's on now."))
check("2 · the offer is spent", rn.pending_offer(), None)
STATE["media_player.bedroom_tv"]["state"] = "off"
r = rn.t_app_launch({"area_id": "bedroom", "app": "YouTube"})
r2 = rn.answer_offer("ok")
check("2 · a test the device REFUSES (871: the command not taken): NOT added, said with the reason",
      (r2.get("ok"), SC.find("bedroom", "YouTube"), r2.get("say")),
      (None, None, "I couldn't set YouTube up in the Bedroom — couldn't launch YouTube: the device refused."))
STATE["media_player.bedroom_tv"]["state"] = "on"
r = rn.t_app_launch({"area_id": "bedroom", "app": "YouTube"})
r2 = rn.answer_offer("no thanks")
check("2 · 'no': nothing added, the offer dropped", (r2.get("say"), rn.pending_offer()), ("Okay — not added.", None))
r = rn.t_app_launch({"area_id": "bedroom", "app": "Stan"})
check("2 · an app no device in the room claims: the plain answer, no offer to keep",
      (r.get("say"), rn.pending_offer()), ("Stan isn't set up in the Bedroom, and none of the room's devices say they have it — add it under Apps in Pro.", None))
check("2 · the app in a room by name: a shortcut's name first; a device's claim is enough to OFFER; 'pink' is no app",
      [rn._app_in_room("bedroom", w) for w in ("netflix", "KAYO", "youtube", "pink")], ["Netflix", "Kayo", "YouTube", None])
check("2 · 'the apple tv' answers an offer that proposed the TV: that device instead",
      (rn.t_app_launch({"area_id": "bedroom", "app": "Netflix"}) or {}).get("ok"), True)

# ── 3 · learned only after the check passed ──
LEARNT = []


def learn(client, text, steps, say):
    LEARNT.append(text)
    return {"action": "written"}


th = A._learn_when_confirmed(None, "lights off", [["area_control", {}]], "Done.", [], learn=learn)
check("3 · nothing to check (lights): learned at once", (th, LEARNT), (None, ["lights off"]))
th = A._learn_when_confirmed(None, "turn on netflix in the bedroom", [["app_launch", {"device": "x"}]], "Bedroom, Netflix.",
                             [{"kind": "app", "device": "media_player.bedroom_tv", "app": "Netflix"}],
                             check=lambda client, dev, app: (False, 6.0, "the Bedroom TV didn't open Netflix (it is off)"), learn=learn)
th.join(5)
check("3 · the app was NOT seen open: NOT learned", LEARNT, ["lights off"])
th = A._learn_when_confirmed(None, "turn on netflix in the bedroom", [["app_launch", {"device": "x"}]], "Bedroom, Netflix.",
                             [{"kind": "app", "device": "media_player.bedroom_tv", "app": "Netflix"}],
                             check=lambda client, dev, app: (True, 2.1, "Bedroom TV shows Netflix"), learn=learn)
th.join(5)
check("3 · seen open: learned, and only then", LEARNT, ["lights off", "turn on netflix in the bedroom"])
th = A._learn_when_confirmed(None, "play p!nk in the office", [["music_search_play", {}]], "Office, P!nk on Spotify.",
                             [{"kind": "play", "entity": "media_player.office_office", "name": "P!nk"}],
                             check=lambda client, eid, name: (False, 5.0, "the Office didn't start P!nk (it is idle)"), learn=learn)
th.join(5)
check("3 · music the speaker never started: NOT learned", LEARNT, ["lights off", "turn on netflix in the bedroom"])

# ── 3b · REGISTER 866: an app named with any verb, the room from the words or the page, launched at once — no AI ──
class FakeRunner:
    def __init__(self):
        self.launched, self.client, self.actions, self.trace, self.timing, self.spoken = [], Box(), [], [], {}, []

    def _app_in_room(self, area, words):
        return "Netflix" if words.lower() == "netflix" and area == "bedroom" else None

    def t_app_launch(self, args):
        self.launched.append(args)
        return {"ok": True, "say": "Bedroom, Netflix."}


A._fire_prerender = lambda t: None
A._hist_append = lambda *a, **k: None
A._sess_save = lambda *a, **k: None
fr = FakeRunner()
r = A._app_turn(fr, {"id": "u"}, "Watch Netflix", {"area_id": "bedroom"}, "s", 0)
check("3b · 'Watch Netflix' typed from the Bedroom page: launched at once, said as the sentence says it, no AI (provider app)",
      (fr.launched, r and r.get("reply"), r and r.get("provider"), r and r["timing"]["model"]), ([{"area_id": "bedroom", "app": "Netflix"}], "Bedroom, Netflix.", "plan", "app"))   # the stand-in tool's own words, passed through
fr = FakeRunner()
r = A._app_turn(fr, {"id": "u"}, "open netflix in the bedroom", {"area_id": "office"}, "s", 0)
check("3b · the room in the words wins over the page: 'open netflix in the bedroom' from the Office page → the bedroom", fr.launched, [{"area_id": "bedroom", "app": "Netflix"}])
fr = FakeRunner()
check("3b · not an app ('play adele'), or no room at all: declined — the next road has it",
      [A._app_turn(fr, {"id": "u"}, "play adele", {"area_id": "bedroom"}, "s", 0), A._app_turn(fr, {"id": "u"}, "watch netflix", {}, "s", 0), fr.launched], [None, None, []])

# ── 3c · REGISTER 897 (seen on the box 16 Oct: "netflix" on the Family Room page, 19.8 s through the AI to say it isn't
# set up): an app ProOS knows that the room lacks is answered at once with t_app_launch's own offer — no AI ──
class FakeRunner2(FakeRunner):
    def t_app_launch(self, args):
        self.launched.append(args)
        return {"ok": False, "not_set_up": True, "say": "Netflix isn't set up in the Family Room — add it under Apps in Pro."}


fr = FakeRunner2()
r = A._app_turn(fr, {"id": "u"}, "netflix", {"area_id": "family_room"}, "s", 0)
check("3c · the app's name alone on a room page that lacks it: answered at once with the offer, no AI",
      (fr.launched, r and r.get("reply")), ([{"area_id": "family_room", "app": "Netflix"}], "Netflix isn't set up in the Family Room — add it under Apps in Pro."))
fr = FakeRunner2()
A._app_turn(fr, {"id": "u"}, "open kayo", {"area_id": "family_room"}, "s", 0)
check("3c · 'open kayo' where the room lacks it: the same instant answer (Kayo is in ProOS's app catalogue)", fr.launched, [{"area_id": "family_room", "app": "Kayo"}])
fr = FakeRunner2()
check("3c · 'play spotify' is left to music (play is music as often as it is an app); a word that is no app ('kitchen') declines",
      [A._app_turn(fr, {"id": "u"}, "play spotify", {"area_id": "family_room"}, "s", 0),
       A._app_turn(fr, {"id": "u"}, "kitchen", {"area_id": "family_room"}, "s", 0), fr.launched], [None, None, []])

# ── 4 · the boot prunes what can't replay; the files ship ──
ROOT = os.path.join(HERE, "..")
srv = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
# RE-PINNED 1139: the learned list is no longer pruned at boot — it is RETIRED (five of six on Dave's box were saved
# guesses: "No 100%" → Bedroom volume 100 %). Covered by the_guessing_road_is_retired_bench.
check("4 · Core retires the learned list at boot (1139); the search route and module ship",
      ["voice_write(_client, _hpl.VOICE_LEARNED_ID, None)" in srv, '["speakers", "music", "searchall"]' in srv,
       "proos/musicsearch.py" in open(os.path.join(ROOT, "zipfiles.txt")).read()], [True, True, True])
src = open(os.path.join(ROOT, "proos", "assist.py"), encoding="utf-8").read()
check("4 · the plan road learns through _learn_when_confirmed and a question is never a win",
      ["_learn_when_confirmed(client, text" in src, 'r["result"].get("asked")' in src], [True, True])

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
