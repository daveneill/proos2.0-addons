"""
App-launch power bench — run: python3 tests/applaunch_bench.py
Device on BEFORE the app command (Dave, 3 Aug), as ONE Core mechanism —
the settle waits are the ones the dashboard widget proved live.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos.appctl import launch_power_plan                     # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


check("already watching the target -> nothing to do",
      launch_power_plan("on", "watch_shield_2", "watch_shield_2"), (None, 0))
check("display cold -> fire + long settle (box waking drops commands)",
      launch_power_plan("off", "off", "watch_shield_2"), ("fire", 1.8))
check("standby counts as cold",
      launch_power_plan("standby", None, "watch_shield_2"), ("fire", 1.8))
check("display lit on a DIFFERENT source -> fire + short settle",
      launch_power_plan("on", "watch_apple_tv", "watch_shield_2"),
      ("fire", 0.7))
check("verdict unknown, display lit -> fire short (never assume)",
      launch_power_plan("on", None, "watch_shield_2"), ("fire", 0.7))

# REGISTER 865 (seen on the box 14 Oct 11:45): "Play Netflix" with the TV off and no committed watch activity for it came
# back "the display is off — run the room's watch activity first". The person asked for the app; the TV coming on is
# part of that. DRIVEN: launch with the display off → the platform's own turn_on on the display, a bounded wait for it
# to read on, then the app.
from proos import appctl as C  # noqa: E402
from proos import readback as RB  # noqa: E402

CALLS = []
STATE = {"media_player.office_tv": {"state": "off", "attributes": {"source_list": ["Netflix", "YouTube", "HDMI 1"], "source": None}}}


class Client:
    def _req(self, m, path, body=None):
        CALLS.append((m, path, body))
        if m == "GET" and path.startswith("/api/states/"):
            return STATE.get(path.rsplit("/", 1)[1], {"state": "unknown", "attributes": {}})
        if m == "POST" and path.endswith("select_source"):
            STATE["media_player.office_tv"]["attributes"]["source"] = body.get("source")
        return {}

    def call_service(self, domain, service, entity_id, data=None):
        CALLS.append(("svc", domain + "." + service, entity_id))
        if service == "turn_on":
            STATE[entity_id]["state"] = "on"

    def entity_registry(self):
        return [{"entity_id": "media_player.office_tv", "platform": "samsungtv"}]


class Project:
    def load(self):
        return {"areas": {"office": {"area_id": "office", "display": "media_player.office_tv", "sources": {}}}}

    def activities_status(self, client, project, area):
        return {"activities": []}          # nothing committed for this room


RB.confirm = lambda client, eid, want, wait=None, attrs=(): {"confirmed": True, "state": client._req("GET", "/api/states/" + eid)}
C.DISPLAY_ON_WAIT_S = 0.01
r = C.launch(Client(), Project(), "office", "Netflix")
check("865 · display off, no watch activity: the display is turned on by the platform's own turn_on, then the app is selected — launched",
      ([c for c in CALLS if c[0] == "svc"], r.get("ok"), r.get("launched")), ([("svc", "media_player.turn_on", "media_player.office_tv")], True, "Netflix"))


class Dead(Client):
    def call_service(self, domain, service, entity_id, data=None):
        CALLS.append(("svc", domain + "." + service, entity_id))      # the TV never comes on


STATE["media_player.office_tv"]["state"] = "off"
CALLS[:] = []
r = C.launch(Dead(), Project(), "office", "Netflix")
check("865 · the display never reads on: said as that, in plain words, nothing launched",
      (r.get("error"), any(c[1].endswith("select_source") for c in CALLS if c[0] == "POST")), ("the display didn't turn on (it says off)", False))

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
