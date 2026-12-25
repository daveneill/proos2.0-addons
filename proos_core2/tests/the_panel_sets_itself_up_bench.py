"""THE WALL PANEL SETS ITSELF UP — register 940.
Run: python3 tests/the_panel_sets_itself_up_bench.py

Dave, 18 Oct 2026: the G-Flip image must "install and configure everything as if the mic and touchscreen are fully
working … nothing from home assistant can be seen"; "I have needed to sign in evertime you rebooted so that needs to be
sorted". Everything done by hand on the master on 17–18 Oct is converged by Core on a box whose `panel` option is on.

DRIVEN: the real panelsetup.run against a stand-in Supervisor and platform that start EMPTY (a freshly flashed box),
pass after pass, until the box stands as the master does; then a pass on the right box writes nothing.
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
_DATA = tempfile.mkdtemp(prefix="proos_panel_")
os.environ["PROOS_DATA_DIR"] = _DATA
from proos import panelsetup as P                                # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


class Box:
    """A freshly flashed box: no extra stores, no add-ons, no integrations, no pipeline of ours, the door not loaded."""
    def __init__(self):
        self.repos = [{"slug": "core", "source": "core"}, {"slug": "b333b432", "source": "https://github.com/daveneill/proos-addons"}]
        self.addons = {}
        self.audio = {"input": [{"index": 2, "default": True, "volume": 0.25}]}
        self.flows = []
        self.entries = {"esphome": []}
        self.pipes = [{"id": "p0", "name": "Home Assistant", "language": "en", "conversation_engine": "conversation.home_assistant",
                       "stt_engine": None, "tts_engine": None, "wake_word_entity": None, "wake_word_id": None, "prefer_local_intents": False}]
        self.preferred = "p0"
        self.users = []
        self.entities = []
        self.door = "restart"
        self.writes = []
        self.restarts = 0

    # ── the Supervisor
    def sup(self, method, path, payload=None, timeout=None):
        if method != "GET":
            self.writes.append((method, path))
        if path == "/store/repositories":
            if method == "POST":
                url = payload["repository"]
                self.repos.append({"slug": {"https://github.com/puterboy/HAOS-kiosk": "4c8b21d0",
                                            "https://github.com/OHF-Voice/apps": "c363c99b"}[url], "source": url})
                if "OHF" in url:
                    pass
            return list(self.repos)
        if path.startswith("/store/addons/") and path.endswith("/install"):
            slug = path.split("/")[3]
            defaults = {"c363c99b_assist_satellite": {"name": "", "wake_word": "okay_nabu", "mic_auto_gain": 0, "mic_noise_suppression": 0, "port": 6053},
                        "4c8b21d0_haoskiosk": {"ha_url": "http://localhost:8123", "ha_dashboard": "", "zoom_level": 100, "onscreen_keyboard": True,
                                               "ha_sidebar": "full", "dark_mode": True, "screen_timeout": 600, "ha_username": "", "ha_password": ""},
                        "core_whisper": {"language": "en", "model": "auto"}, "core_piper": {"voice": "en_US-lessac-medium"},
                        "core_matter_server": {}}
            self.addons[slug] = {"version": "1", "options": dict(defaults.get(slug, {})), "boot": "manual", "state": "stopped"}
            if slug == "core_whisper" or slug == "core_piper":
                self.flows.append({"flow_id": "f-" + slug, "handler": "wyoming", "context": {"source": "hassio"}})
            return {}
        if path.startswith("/addons/"):
            slug = path.split("/")[2]
            a = self.addons.get(slug)
            if path.endswith("/info"):
                if not a:
                    raise RuntimeError("supervisor %s: not installed" % path)
                return json.loads(json.dumps(a))
            if path.endswith("/options"):
                if "options" in payload:
                    a["options"] = dict(payload["options"])
                if "boot" in payload:
                    a["boot"] = payload["boot"]
                return {}
            if path.endswith("/start"):
                a["state"] = "started"
                if slug.endswith("_assist_satellite"):
                    # register 980: the panel's mic is found by its DEVICE (the add-on's name) — the stand-in now carries
                    # the device and its id, as the platform's registry does
                    self.entities = [{"entity_id": "assist_satellite.proos_panel_assist_satellite", "platform": "esphome",
                                      "device_id": "dev-panel"}]
                return {}
            if path.endswith("/stop"):
                a["state"] = "stopped"
                return {}
        if path == "/audio/info":
            return {"audio": json.loads(json.dumps(self.audio))}
        if path == "/audio/volume/input":
            self.audio["input"][0]["volume"] = payload["volume"]
            return {}
        raise RuntimeError("unexpected supervisor call %s %s" % (method, path))

    # ── the platform's websocket
    def ws(self, t, **f):
        if t == "config_entries/flow/progress":
            return list(self.flows)
        if t == "config_entries/get":
            return list(self.entries.get(f.get("domain"), []))
        if t == "assist_pipeline/pipeline/list":
            return {"pipelines": json.loads(json.dumps(self.pipes)), "preferred_pipeline": self.preferred}
        if t == "assist_pipeline/pipeline/create":
            self.writes.append(("ws", t))
            p = dict(f, id="p-proos"); self.pipes.append(p); return p
        if t == "assist_pipeline/pipeline/update":
            self.writes.append(("ws", t))
            for p in self.pipes:
                if p["id"] == f["pipeline_id"]:
                    p.update({k: v for k, v in f.items() if k != "pipeline_id"})
            return {}
        if t == "assist_pipeline/pipeline/set_preferred":
            self.writes.append(("ws", t)); self.preferred = f["pipeline_id"]; return {}
        if t == "config/auth/list":
            return list(self.users)
        if t == "config/auth/create":
            self.writes.append(("ws", t))
            u = {"id": "u-panel", "name": f["name"], "group_ids": f["group_ids"], "local_only": f.get("local_only")}
            self.users.append(u); return {"user": u}
        if t == "config/auth_provider/homeassistant/create":
            self.writes.append(("ws", t))
            for u in self.users:
                if u["id"] == f["user_id"]:
                    u["username"] = f["username"]; self.pw = f["password"]
            return {}
        if t == "config/entity_registry/list":
            return list(self.entities)
        if t == "config/device_registry/list":
            return [{"id": "dev-panel", "name": "ProOS Panel"}] if self.entities else []
        raise RuntimeError("unexpected ws %s" % t)

    # ── the platform's REST
    def req(self, method, path, payload=None):
        if method != "GET":
            self.writes.append((method, path))
        if path.startswith("/api/config/config_entries/flow/") and method == "POST":
            fid = path.rsplit("/", 1)[1]
            f = next((x for x in self.flows if x["flow_id"] == fid), None)
            if f:
                self.flows.remove(f)
                return {"type": "create_entry"}
            if fid == "esp-1":
                self.entries["esphome"] = [{"title": "ProOS Panel"}]
                return {"type": "create_entry"}
        if path == "/api/config/config_entries/flow" and payload.get("handler") == "esphome":
            return {"type": "form", "flow_id": "esp-1"}
        raise RuntimeError("unexpected req %s %s" % (method, path))

    def door_state(self):
        return {"state": self.door, "build": "4"}

    def restart_core(self):
        self.restarts += 1
        self.door = "open"
        return {"asked": True}


box = Box()
s1 = P.run(box.sup, box.ws, box.req, door_state=box.door_state, restart_core=box.restart_core)
check("a fresh box: the kiosk's and the microphone's stores are added", {"4c8b21d0", "c363c99b"} <= {r["slug"] for r in box.repos})
check("  …the add-ons are installed, started, on boot: speech-to-text, the voice, Matter, the room microphone",
      all(box.addons.get(s, {}).get("state") == "started" and box.addons[s]["boot"] == "auto"
          for s in ("core_whisper", "core_piper", "core_matter_server", "c363c99b_assist_satellite")))
sat = box.addons["c363c99b_assist_satellite"]["options"]
check("  …the microphone as the master runs it: ProOS Panel, Hey Jarvis, its own gain and noise suppression",
      (sat["name"], sat["wake_word"], sat["mic_auto_gain"], sat["mic_noise_suppression"]) == ("ProOS Panel", "hey_jarvis", 31, 2))
check("  …the local voice is the Northern English one Dave chose", box.addons["core_piper"]["options"]["voice"] == "en_GB-northern_english_male-medium")
check("  …the microphone input at 50 % (measured, register 936c)", box.audio["input"][0]["volume"] == 0.5)
check("  …the platform's discovered Whisper and Piper confirmed with no click", box.flows == [])
check("  …the panel's microphone added to the platform", box.entries["esphome"] == [{"title": "ProOS Panel"}])
check("the door's assistant not yet loaded → the platform is asked to restart, once", box.restarts == 1 and s1.get("done") is False)

s2 = P.run(box.sup, box.ws, box.req, door_state=box.door_state, restart_core=box.restart_core)
mine = next(p for p in box.pipes if p["name"] == "ProOS")
check("the next pass: the pipeline Whisper → ProOS Assist → Piper (Northern English), and it is the preferred one",
      (mine["stt_engine"], mine["conversation_engine"], mine["tts_engine"], mine["tts_voice"], box.preferred)
      == ("stt.faster_whisper", "conversation.proos_assist", "tts.piper", "en_GB-northern_english_male-medium", mine["id"]))
pu = next(u for u in box.users if u.get("username") == "proos-panel")
check("  …a login for the screen, made by the box: not an administrator, local only", pu["group_ids"] == ["system-users"] and pu["local_only"] is True)
k = box.addons["4c8b21d0_haoskiosk"]["options"]
check("  …the kiosk signed in with it — so a restart never asks anyone to sign in",
      k["ha_username"] == "proos-panel" and k["ha_password"] == box.pw and len(box.pw) >= 24)
check("  …the dashboard as a panel, on its own microphone, at 2.4×, ProOS's keyboard (the kiosk's off), no sidebar, on the box's own address",
      (k["ha_dashboard"], k["zoom_level"], k["onscreen_keyboard"], k["ha_sidebar"], k["ha_url"])
      == ("local/dashboard.html?panel=1&sat=assist_satellite.proos_panel_assist_satellite", 240, False, "none", "http://127.0.0.1"))
check("  …and the box stands as the master does: done", s2.get("done") is True and box.restarts == 1)
st = json.dumps(P.status())
check("the password is never in what Core reports", box.pw not in st and box.pw not in json.dumps(s2))
check("  …it is kept only in Core's own store, readable by Core alone", oct(os.stat(P.LOGIN_PATH).st_mode & 0o777) == "0o600")

box.writes.clear()
s3 = P.run(box.sup, box.ws, box.req, door_state=box.door_state, restart_core=box.restart_core)
check("a pass on a right box writes nothing (converge, don't clobber) — got %r" % box.writes, box.writes == [] and s3.get("done") is True)
box.addons["4c8b21d0_haoskiosk"]["options"]["zoom_level"] = 100
box.writes.clear()
P.run(box.sup, box.ws, box.req, door_state=box.door_state, restart_core=box.restart_core)
check("something put back by hand is put right — and the kiosk restarted by stop then start (it crashes on its own restart)",
      box.addons["4c8b21d0_haoskiosk"]["options"]["zoom_level"] == 240
      and ("POST", "/addons/4c8b21d0_haoskiosk/stop") in box.writes and ("POST", "/addons/4c8b21d0_haoskiosk/start") in box.writes
      and not any(w[1].endswith("/restart") for w in box.writes))
box.door = "restart"
P.run(box.sup, box.ws, box.req, door_state=box.door_state, restart_core=box.restart_core)
check("the platform is never asked twice for the same door build", box.restarts == 1)

SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("READ: Core runs it only on a box whose panel option is on", 'if bool(_opt("panel", False)):' in SRV and "_panelsetup.run(" in SRV)
CFG = open(os.path.join(HERE, "..", "config.yaml"), encoding="utf-8").read()
check("READ: the option ships OFF on every box (the image turns it on)", "\n  panel: false\n" in CFG and "\n  panel: bool?\n" in CFG)

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
