"""THE PLATFORM'S VOICE AGENT IS TOLD EXACTLY WHAT IS COMMISSIONED — register 730.
Run: python3 tests/voice_agent_told_what_is_commissioned_bench.py

Dave, 9 Oct 2026 (stage A of the complete design): "everything the installer commissions in Pro
automatically becomes an instant voice command, like Josh"; for the Home area, "only weather and
scenes". Read on his box: the voice agent was told 77 things — the Office's speaker five times (Sonos
and HomePod each twice through ProOS Music, plus a camera speaker), the MacBooks, the alarm's siren,
strobe and garage-door switches.

DRIVEN: project.expose_assist over a registry shaped like his box (real entity ids, platforms, areas
and categories), with the platform's websocket stubbed to record what would be written.
READ: Core runs it at every start; commissioning (mirror) still runs it.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_voice_"))

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


from proos import project  # noqa: E402

AREAS = [{"area_id": "services", "name": "Home"}, {"area_id": "office", "name": "Office"},
         {"area_id": "family_room", "name": "Family Room"}, {"area_id": "study", "name": "Study"}]
DEVICES = [{"id": "d_sonos_office", "area_id": "office"}, {"id": "d_homepod_office", "area_id": "office"},
           {"id": "d_cam_office", "area_id": "services"}, {"id": "d_elk", "area_id": "services"},
           {"id": "d_sonos_family", "area_id": "family_room"}, {"id": "d_frame", "area_id": "family_room"},
           {"id": "d_study_sonos", "area_id": "study"}]


def E(eid, platform, device=None, area=None, exposed=True, **kw):
    row = {"entity_id": eid, "platform": platform, "device_id": device, "area_id": area,
           "options": {"conversation": {"should_expose": exposed}}}
    row.update(kw)
    return row


ENTITIES = [
    E("media_player.office_office", "sonos", "d_sonos_office"),                    # committed speaker (record)
    E("media_player.office_2_office_2", "apple_tv", "d_homepod_office"),           # HomePod in the record
    E("media_player.office", "music_assistant", "d_sonos_office", area="office"),  # ProOS Music twin
    E("media_player.office_2", "music_assistant", "d_homepod_office"),             # twin, no area of its own
    E("media_player.office_speaker", "unifiprotect", "d_cam_office"),              # camera speaker, Home area
    E("media_player.daves_macbook_pro", "music_assistant", None),                  # laptop, no area
    E("switch.office_office_2", "sonos", "d_sonos_office", exposed=False, entity_category="config"),  # crossfade
    E("switch.office_office_5", "sonos", "d_sonos_office", entity_category="config"),  # exposed setting
    E("switch.elkm1_siren", "elkm1", "d_elk"),
    E("switch.elkm1_main_garage_door", "elkm1", "d_elk"),
    E("alarm_control_panel.elkm1_main_house", "elkm1", "d_elk"),
    E("scene.elkm1_main_garage_door", "elkm1", "d_elk"),
    E("scene.house_on", "homeassistant", None),
    E("weather.forecast_home", "met", None, area="services", exposed=False),
    E("todo.shopping_list", "shopping_list", None),
    E("light.floodlight_backyard", "unifiprotect", None),                          # no room
    E("light.office_lamp", "hue", None, area="office", exposed=False),             # a light in a room
    E("sensor.office_temperature", "unifiprotect", None, area="office", device_class="temperature"),
    E("sensor.office_storage_used", "unifiprotect", "d_cam_office", area="office"),
    E("binary_sensor.office_motion", "unifiprotect", "d_cam_office", original_device_class="motion"),  # Home area
    E("media_player.family_room_family_room", "sonos", "d_sonos_family"),
    E("media_player.family_room_tv", "samsungtv_smart", "d_frame"),
    E("media_player.family_room", "music_assistant", "d_sonos_family"),
    E("media_player.study_study", "sonos", "d_study_sonos", exposed=False),        # uncommitted room's record
    E("light.study_old", "hue", None, area="study", disabled_by="user"),
    E("lock.front_door", "unifi_access", None, area="office"),
]
PROJECT = {"areas": {
    "office": {"committed": False, "audio": ["media_player.office_office", "media_player.office_2_office_2"]},
    "family_room": {"committed": True, "display": "media_player.family_room_tv",
                    "audio": ["media_player.family_room_family_room"]},
    "study": {"committed": False, "audio": ["media_player.study_study"]},
}}

WRITES = []
project.ws_command = lambda base, tok, cmd, **kw: WRITES.append((cmd, kw))


class Client:
    base_url, _token = "http://ha", "t"

    def entity_registry(self):
        return ENTITIES

    def device_registry(self):
        return DEVICES

    def area_registry(self):
        return AREAS


out = project.expose_assist(Client(), PROJECT)
exp, hid = set(out["exposed"]), set(out["hidden"])
told = {e["entity_id"] for e in ENTITIES
        if ((e["options"]["conversation"]["should_expose"] and e["entity_id"] not in hid)
            or e["entity_id"] in exp)}

check("ran", out.get("ok"), True)
# 3 · speakers and displays: the record, not the platform's guesses
check("3 · the Office's Sonos (in the record) stays told", "media_player.office_office" in told)
check("3 · the Office's HomePod (in the record, room not yet committed) stays told", "media_player.office_2_office_2" in told)
check("3 · ProOS Music's twin of the Office Sonos is hidden", "media_player.office" in hid)
check("3 · the HomePod's twin is hidden", "media_player.office_2" in hid)
check("3 · the laptop is hidden", "media_player.daves_macbook_pro" in hid)
check("3 · the Family Room's committed TV and speaker stay told",
      {"media_player.family_room_tv", "media_player.family_room_family_room"} <= told)
check("3 · an uncommitted room's recorded speaker is told (an assigned room is controllable)",
      "media_player.study_study" in exp)
# so: the Office has exactly the speakers Pro says
check("   …the Office now answers with exactly the two speakers in its record",
      sorted(e for e in told if e.startswith("media_player.office")),
      ["media_player.office_2_office_2", "media_player.office_office"])
# 1 · only rooms
check("1 · the camera speaker in the Home area is hidden", "media_player.office_speaker" in hid)
check("1 · a light in no room is hidden", "light.floodlight_backyard" in hid)
check("1 · a camera's motion sensor in the Home area is hidden", "binary_sensor.office_motion" in hid)
check("1 · a light in a room is told", "light.office_lamp" in exp)
# 2 · settings never
check("2 · an exposed settings switch is hidden", "switch.office_office_5" in hid)
check("2 · an already-hidden settings switch is not written again", "switch.office_office_2" not in (exp | hid))
# 4 · security never to the voice agent
check("4 · the alarm's siren is hidden", "switch.elkm1_siren" in hid)
check("4 · the garage-door switch is hidden", "switch.elkm1_main_garage_door" in hid)
check("4 · the alarm panel is hidden", "alarm_control_panel.elkm1_main_house" in hid)
check("4 · a security integration's scene (garage door) is hidden", "scene.elkm1_main_garage_door" in hid)
check("4 · a lock is hidden even in a room", "lock.front_door" in hid)
# 5 · house-wide and readings
check("5 · a house scene stays told", "scene.house_on" in told)
check("5 · the weather is told (from the Home area, as ruled)", "weather.forecast_home" in exp)
check("5 · the shopping list stays told", "todo.shopping_list" in told)
check("5 · a room's temperature is told", "sensor.office_temperature" in told)
check("5 · a room's storage reading is hidden", "sensor.office_storage_used" in hid)
check("   a disabled entity is hidden", "light.study_old" in hid)
# writes
cmds = [w for w in WRITES if w[0] == "homeassistant/expose_entity"]
check("only differences are written: one call to tell, one to hide",
      [(c[1]["should_expose"], sorted(c[1]["entity_ids"])) for c in cmds],
      [(True, sorted(exp)), (False, sorted(hid))])
check("   …to the platform's own voice agent only", {tuple(c[1]["assistants"]) for c in cmds}, {("conversation",)})
WRITES.clear()
ENT2 = [dict(e) for e in ENTITIES]
for e in ENT2:
    e["options"] = {"conversation": {"should_expose": e["entity_id"] in told - hid or e["entity_id"] in exp}}
Client.entity_registry = lambda self: ENT2
again = project.expose_assist(Client(), PROJECT)
check("a second run on the corrected box writes nothing", (again["exposed"], again["hidden"], WRITES), ([], [], []))

# READ
srv = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
check("Core tells the voice agent at every start", "_vx = project.expose_assist(_client, project.load())" in srv)
check("   …and puts what changed in the Master Log", '"voice_exposure"' in srv)
check("commissioning (mirror) still tells it", 'out["assist_exposure"] = expose_assist(client, project)'
      in open(os.path.join(ROOT, "proos", "project.py"), encoding="utf-8").read())

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
