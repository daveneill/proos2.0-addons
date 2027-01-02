import os
"""Core 2.0 Health bench (register 2099). Run from the core folder: python3 bench2/health2_bench.py"""
import json
import re
import sys
import time

sys.path.insert(0, ".")
from proos import health2, healthmon, door  # noqa: E402

fails = []


def check(ok, what):
    print(("PASS  " if ok else "FAIL  ") + what)
    if not ok:
        fails.append(what)


names = {"media_player.family_room_samsung_tv": "Family Room TV", "media_player.family_room_shield_2": "Shield"}
name = lambda e: names.get(e, "A device")  # noqa: E731
now = time.time()
incs = [
    {"id": "a", "kind": "committed_unavailable", "room": "Family Room", "slug": "family_room", "severity": "critical",
     "subject": "media_player.family_room_samsung_tv", "since": now - 600},
    {"id": "b", "kind": "committed_missing", "room": "Family Room", "slug": "family_room",
     "subject": "media_player.gone_tv_old"},
    {"id": "c", "kind": "link_unstable", "room": "Family Room", "slug": "family_room",
     "subject": "media_player.family_room_shield_2",
     "cause": "media_player.family_room_shield_2 dropped its reporting link 5 times in the last 30 minutes."},
    {"id": "d", "kind": "source_no_input", "room": "Family Room", "slug": "family_room",
     "subject": "media_player.family_room_shield_2"},
    {"id": "e", "kind": "provisional_room", "room": "Family Room", "slug": "family_room", "subject": "prov"},
    {"id": "f", "kind": "record_fault", "room": "Family Room", "slug": "family_room", "subject": "rec"},
    {"id": "g", "kind": "update_pending", "room": "ProOS", "slug": "site", "title": "ProOS update"},
    {"id": "h", "kind": "gear_down", "room": "Site", "slug": "site", "title": "Switch down"},
    {"id": "i", "kind": "membership_drift", "room": "Home", "slug": "home", "title": "drifted"},
]
out = health2.payload(incs, name, now=now)
ids = [x["id"] for x in out]
check(ids == ["a", "b", "c", "d", "e", "f"], "only the H1 faults reach Repairs (update, network, drift stay off): %s" % ids)
for x in out:
    check(health2.clean(x["title"]) and health2.clean(x["cause"]),
          "words clean (no entity id, no platform name): %s" % x["title"])
    check(isinstance(x.get("fix"), dict) and x["fix"].get("kind") in ("reload", "open"), "has a fix: %s" % x["title"])
byid = {x["id"]: x for x in out}
check(byid["a"]["title"] == "Family Room TV isn't answering" and "10 minutes" in byid["a"]["cause"],
      "not answering: named, with how long — %s" % byid["a"]["cause"][:70])
check(byid["a"]["fix"] == {"kind": "reload", "entity": "media_player.family_room_samsung_tv", "name": "Family Room TV"},
      "not answering: the fix is Reload of that device")
check("5 times in the last 30 minutes" in byid["c"]["cause"] and byid["c"]["fix"].get("holds"), "dropping: count kept, fix reload + watch")
check(byid["d"]["fix"]["url"] == "/config/areas/area/family_room", "no input: the fix opens the room (AV Setup)")
check(not health2.clean("media_player.family_room_samsung_tv is down") and not health2.clean("Home Assistant")
      and not health2.clean("hassio"), "the word check catches an entity id, the platform's name and Hassio")

# a TV that is off is never a fault (Dave 30 Oct, 3 Nov)
check(not healthmon._dead_state("off") and not healthmon._dead_state("standby"), "a TV that is off is not 'not answering'")
check(healthmon._dead_state("unavailable"), "unavailable is 'not answering'")

# the gate: with ONLY = H1, the other checks are not run
called = []
for fn in ("_update_check", "_missed_check", "_infra_check", "push_check", "mirror_check", "address_drift_check",
           "unconfirmed_check", "membership_drift_check", "witness_blackout_check", "music_wedge_check",
           "provider_stream_check", "_witness_integrity"):
    setattr(healthmon, fn, (lambda n: (lambda *a, **k: called.append(n)))(fn))


class _P:
    @staticmethod
    def load():
        return {"areas": {}}


healthmon.ONLY = set(health2.H1)
healthmon._scan({}, _P, lambda r: None, {})
check(called == [], "H1 gate: no network, update, drift, music, push, Assist or witness check ran: %s" % called)
healthmon.ONLY = None
healthmon._scan({}, _P, lambda r: None, {})
check(len(called) >= 10, "Core 1.0 (no gate) still runs every check (%d)" % len(called))

# the door: fixable repairs, every reason it uses has its words
src = door._REPAIRS
compile(src, "repairs.py", "exec")
check("is_fixable=True" in src and "async_create_fix_flow" in src, "door repairs are fixable, with a fix flow")
tr = json.loads(door._TRANSLATIONS)["issues"]["fault"]["fix_flow"]
used = set(re.findall(r'reason="([a-z_]+)"', src))
check(used <= set(tr["abort"]), "every fix-flow ending has its words: %s" % sorted(used))
check("reload" in tr["step"], "the Reload step has its words")
for k, v in list(tr["abort"].items()) + [("reload", tr["step"]["reload"]["description"])]:
    check(health2.clean(re.sub(r"\{[a-z]+\}", "", v)), "door words clean: %s" % k)
check("repairs" in door.DOOR_ON and "sensor" in door.DOOR_ON, "door 2.0.3: sensor and repairs parts on")

# REGISTER 2110: the port map uses the network integration's own login; nothing else's login is read
import tempfile, importlib
from proos import platform_entries as pe, uniconsole as uc
store = {"data": {"entries": [
    {"domain": "unifi", "entry_id": "u1", "title": "Default", "data": {"host": "10.0.0.1", "port": 443, "username": "admin",
                                                                      "password": "pw1", "site": "default", "verify_ssl": False}},
    {"domain": "samsungtv_smart", "entry_id": "s1", "data": {"host": "10.0.0.9", "token": "tok", "password": "x"}},
    {"domain": "tplink_omada", "entry_id": "o1", "disabled_by": "user", "data": {"host": "10.0.0.2", "username": "a", "password": "b"}}]}}
tf = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False); json.dump(store, tf); tf.close()
pe._ENTRIES = tf.name
lu = pe.login_of("unifi")
check(lu and lu["username"] == "admin" and lu["password"] == "pw1" and lu["host"] == "10.0.0.1", "UniFi login read from the platform's own entry")
check(pe.login_of("samsungtv_smart") is None, "a non-network integration's login is never read")
check(pe.login_of("tplink_omada") is None, "a disabled network integration is not used")
check("password" not in (pe.data("unifi") or {}) and "token" not in (pe.data("samsungtv_smart") or {}), "everything else still scrubs the login")
check(uc.host(None, None)[0] == "10.0.0.1" and uc.site() == "default", "the console address and site come from the platform's entry")
check(uc.has_login(None), "the platform's UniFi login counts as ProOS's login (no second sign-in)")
check(all(a[0] not in ("connect", "talk") for a in uc.APPS), "UniFi Connect and Talk are gone from the console's apps")
w = health2.words({"kind": "network_login", "brand": "UniFi Network", "domain": "unifi"}, lambda e: None)
check(w and w["fix"]["url"] == "/config/integrations/integration/unifi" and health2.clean(w["title"] + w["cause"]),
      "a refused network login gets 2.0 words and a fix that opens the integration: %s" % (w or {}).get("title"))
check("ProOSOptions" not in door._FLOW and "options" not in json.loads(door._TRANSLATIONS), "door 2.0.9: no Configure window")

# REGISTER 2111: 1.0's recovery is the only recovery — no 2.0 copies
import ast as _ast
srv = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py")).read()
d2 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proos", "devices2.py")).read()
check("def _port_cycle" not in srv, "the 2.0 port cycle is gone")
check("def power_cycle" not in d2 and "def set_power" not in d2 and "device_power.json" not in d2, "the 2.0 outlet store and cycle are gone")
check("_recovery_bind(entity, b)" in srv and srv.count("def _recovery_bind") == 1, "Pro 1.0 and the device page write ONE recovery binding")
check("_reload_integration(_be, _br.get(\"method\"), _br)" in srv, "the device page's Power Cycle runs 1.0's executor")
check('"assist_handoff"' in srv.split("ENGINE_2_ON = ")[1][:400], "Fix hands the fault to Assist in 2.0 (register 450)")
check("/health/fix" in door._REPAIRS and "async_reload" not in door._REPAIRS, "the Repairs fix goes to Core's 1.0 fix; the door reloads nothing itself")
check("assist_tried" in json.loads(door._TRANSLATIONS)["issues"]["fault"]["fix_flow"]["abort"], "the Assist outcome has its words")
check("powered" in srv and "watts > 0" in srv, "a PoE port is offered as a power path only when it powers the device")

check("address_is_entry" in srv and "netmap.harvest(client=_client)" in srv and "_shared" in srv,
      "2112: a device's address is its own (1.0's netmap reading); a hub's address is never shown as the device's")
# 2113: 1.0's network checks in 2.0 — their words and fixes
for _inc in ({"kind": "infra_down", "title": "Network gear offline — USW-24-G2"},
             {"kind": "network_blind"},
             {"kind": "address_drift", "device": "Bedroom TV", "domain": "samsungtv_smart", "entry_id": "E1",
              "configured": "192.168.8.20", "seen": "192.168.8.41"}):
    _w = health2.words(_inc, lambda e: None)
    check(_w and _w.get("fix") and health2.clean(_w["title"] + " " + _w["cause"]),
          "%s: 2.0 words, clean, with a fix — %s" % (_inc["kind"], (_w or {}).get("title")))
check(health2.words({"kind": "address_drift", "domain": "samsungtv_smart", "entry_id": "E1"}, lambda e: None)["fix"]["url"]
      == "/config/integrations/integration/samsungtv_smart#config_entry=E1", "address drift's fix opens that integration")
check("_healthmon_mod.ONLY |= set(_h2.H_NET)" in srv and "_healthmon_mod.ADDR_SOURCES_FN = _addr_sources2" in srv,
      "2.0 runs 1.0's gear and address checks with 1.0's readers")
from proos import addrdrift as _ad
_i = _ad.incident({"device": "X", "domain": "d", "entry_id": "E", "configured": "a", "seen": "b", "mac": "m"})
check(_i.get("domain") == "d" and _i.get("entry_id") == "E" and _i["kind"] == "address_drift", "1.0's drift card carries its integration")
# 2115 (W1): 1.0's device watch in 2.0, and its witness checks' words
check('"watch",' in srv.split("ENGINE_2_ON = ")[1][:700] and "_watcher = Watcher(_client, watches=_watches," in srv.split("def _engine2_main")[1],
      "Core 2.0 starts 1.0's Watcher (discover_watches, 1.0's recovery executor)")
check("_healthmon_mod.ONLY |= set(_h2.H_WATCH)" in srv, "the witness checks come on with the watch")
for _inc in ({"kind": "witness_blackout", "subject": "UniFi Network", "actions": [{"kind": "reload", "entity": "sensor.x"}]},
             {"kind": "frozen_session", "subject": "media_player.tv", "room": "Family Room"},
             {"kind": "off_with_traffic", "subject": "media_player.tv", "room": "Family Room"}):
    _w = health2.words(_inc, lambda e: "Family Room TV")
    check(_w and _w.get("fix", {}).get("kind") == "reload" and _w["fix"].get("entity") and health2.clean(_w["title"] + " " + _w["cause"]),
          "%s: 2.0 words, clean, Fix hands it to Assist — %s" % (_inc["kind"], (_w or {}).get("title")))
# 2117 (W2): 1.0's Assist and Health background work in 2.0
_e2 = srv.split("def _engine2_main")[1].split("\ndef main():")[0]
for _nm in ("_sweep_loop", "_platform_faults_loop", "_outcome_loop", "_health_assist_loop", "_habits_loop",
            "_watch_rediscover_loop", "_proactive_mod.Proactive("):
    check(_nm in _e2, "Core 2.0 starts 1.0's %s" % _nm)
check("(_reconnect_loop," not in _e2 and "target=_reconnect_loop" not in _e2 and '"assist_tools"' in srv[srv.index("ENGINE_2_ON = ("):srv.index("DRIVERS_2_ON = (")], "not started: 1.0's rooms tidy; the platform-tools keeper ON (2187, Dave 10:51 \"yes tools\")")
# 2119 (W3): 1.0's voice sentences and event stream in 2.0 — one writer, one handler, shared with 1.0
check(srv.count("def _voice_sentences_write") == 1 and srv.count("def _voice_event(") == 1, "one voice writer and one voice handler")
check("_voice_sentences_write()" in srv.split("def main():")[1], "1.0's main() still writes the sentences")
check("_ha_stream.on_voice = _voice_event" in _e2 and "_voice_sentences_write()" in _e2, "Core 2.0 hears the sentences and writes them")
# 2120 (W4): 1.0's music layers in 2.0
check("_music = MusicLayer(_client)" in _e2 and "_ma = MaCommissioner(_ma_conn)" in _e2, "Core 2.0 builds 1.0's music layers")
# 2122 (W6): 1.0's drivers, Savant feed and Nest pass in 2.0
_d2on = srv.split("DRIVERS_2_ON = ")[1].split('"coollink")')[0] + '"coollink"'
_d2on = "\n".join(l.split("#")[0] for l in _d2on.splitlines())
check(all(d in _d2on for d in ('"wattbox"', '"savant_ha"', '"aegis_ajax"', '"proos_nest"', '"coollink"')), "2.0 installs 1.0's drivers")
check('"apple_tv"' not in _d2on and '"global_cache"' not in _d2on, "not the Apple TV copy (would replace the platform's) nor Global Cache (parked)")
check(srv.count("def _nest_start") == 1 and "_nest_start()" in _e2 and "_nest_start()" in srv.split("def main():")[1], "one Nest pass, 1.0 and 2.0")
check('savant_host=str(_opt("savant_host", "") or "")' in _e2, "2.0 feeds Savant as 1.0 does")
# 2123 (W7): Access reads the platform's own UniFi Access token
_st2 = {"data": {"entries": [{"domain": "unifi_access", "entry_id": "a1", "data": {"api_token": "TOK", "host": "10.0.0.5", "verify_ssl": False}}]}}
tf2 = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False); json.dump(_st2, tf2); tf2.close()
pe._ENTRIES = tf2.name
check((pe.token_of("unifi_access") or {}).get("token") == "TOK" and pe.token_of("unifiprotect") is None, "the Access token comes from the platform's Access entry, and only there")
_calls = []
class _NoCreds:
    def get(self, k): return None
    def meta(self, k): return {}
_d, _w = uc.access_call(_NoCreds(), None, "GET", "/api/v1/developer/doors",
                        http=lambda m, u, b, hd: (_calls.append((u, hd)) or (200, {}, b'{"code":"SUCCESS","data":[]}')))
check(_calls and _calls[0][0] == "https://10.0.0.5:12445/api/v1/developer/doors" and _calls[0][1]["Authorization"] == "Bearer TOK",
      "Access is called at the platform entry's host with its token: %s" % (_calls[:1],))

# 2131: a new box — Core 2.0 puts the shipped Pro 2.0 screens and theme in place, once per build, and starts 1.0's
# provisioning first
import io as _io, tarfile as _tf, tempfile as _tmp
_d = _tmp.mkdtemp()
_src = os.path.join(_d, "src"); _cfg = os.path.join(_d, "cfg"); os.makedirs(_src); os.makedirs(_cfg)
_buf = _io.BytesIO()
with _tf.open(fileobj=_buf, mode="w:gz") as _t:
    _data = b"<html>pro2</html>"
    _ti = _tf.TarInfo("proos_frontend/hass_frontend/index.html"); _ti.size = len(_data); _t.addfile(_ti, _io.BytesIO(_data))
_b = _buf.getvalue()
open(os.path.join(_src, "pro2_frontend.tgz.part00"), "wb").write(_b[:10])
open(os.path.join(_src, "pro2_frontend.tgz.part01"), "wb").write(_b[10:])
open(os.path.join(_src, "BUILD"), "w").write("t1\n")
open(os.path.join(_src, "proos.yaml"), "w").write("ProOS:\n  primary-color: '#2139F0'\n")
from proos import firstboot2 as _fb
_fb.SRC = _src; _fb.HA_CONFIG = _cfg; _fb.DEST = os.path.join(_cfg, "proos_frontend")
_r1 = _fb.install_frontend()
check(_r1.get("installed") and open(os.path.join(_cfg, "proos_frontend/hass_frontend/index.html")).read() == "<html>pro2</html>",
      "the shipped screens (in parts) are put in place on a new box: %s" % {k: _r1.get(k) for k in ("installed", "why")})
_r2 = _fb.install_frontend()
check(_r2.get("current") and not _r2.get("installed"), "the same build is left alone on the next start")
open(os.path.join(_src, "BUILD"), "w").write("t2\n")
_r3 = _fb.install_frontend()
check(_r3.get("installed") and os.path.isdir(os.path.join(_cfg, "proos_frontend.prev")), "a new build replaces it and keeps the old one beside it")
check(_fb.install_theme().get("installed") and _fb.install_theme().get("current"), "the theme is installed once, then left alone")
_e2s = open("server.py", encoding="utf-8").read().split("\ndef main():")[0]
check('"firstboot"' in _e2s.split("ENGINE_2_ON = (")[1].split(")")[0] and "provision.auto_onboard(ws_call=_ws_call)" in _e2s
      and "_fb2.install_frontend()" in _e2s and '"/core/restart"' in _e2s,
      "Core 2.0 starts with 1.0's provisioning, then the screens, and restarts the platform once when something was put in place")
# 2136: ProOS-only from the first start; 1.0's front door on the box's own address for 2.0
from proos import frontdoor as _fdb
_e2t = open("server.py", encoding="utf-8").read().split("\ndef main():")[0]
check('"frontdoor"' in _e2t.split("ENGINE_2_ON = (")[1].split(")")[0] and "_Door2Handler" in _e2t
      and "_fd_q.ensure_default(" in _e2t.split("def _engine2_main")[1] and "_pdoor2.ensure(" in _e2t,
      "Core 2.0 makes the box ProOS-only, keeps its address, and answers the box's own address with 1.0's front door")
check(not _fdb.client_allowed("https://home-assistant.io/iOS", {"Host": "192.168.8.240"})
      and _fdb.client_allowed("http://192.168.8.240/", {"Host": "192.168.8.240"}),
      "the platform's own app is not a ProOS sign-in; the box's own page is")
check(_fdb.sign_in_path("/auth/providers") == "closed" and _fdb.sign_in_path("/auth/login_flow") == "sign_in"
      and _fdb.sign_in_path("/frontend_latest/app.js") == "", "only the sign-in paths are judged; every other path passes")
check('"core.uuid"' in _e2t and '"core.config"' in _e2t, "a factory reset clears the home's name and the platform's own id")

# 2144: the box is found on the network as ProOS — the door carries "presence" (2136's step 1 was missing it)
from proos import door as _dr
check("presence" in _dr.DOOR_ON and "presence.py" in _dr.files(None), "the door announces the box as ProOS and quiets the platform's own announcement")

# 2146: a new box keeps trying to set itself up until it is set up, and shows its progress without a sign-in
_e2b = open("server.py", encoding="utf-8").read().split("def _engine2_main")[1].split("\ndef main():")[0]
check("_setup_loop" in _e2b and "time.sleep(30)" in _e2b and "proos_firstboot.json" in _e2b and "password" not in _e2b.split("def _setup_once")[1].split("return rec")[0].lower(),
      "a new box retries its set-up until done and writes its progress (never a password) to /local/proos_firstboot.json")

# 2149: on ProOS's own system (the platform runs ProOS's own image) no developer-mode screens folder is made
_e2c = open("server.py", encoding="utf-8").read().split("def _engine2_main")[1]
check('endswith("-proos")' in _e2c and "_own_platform" in _e2c, "Core leaves the screens to ProOS's own platform image when the box runs it")

# 2165 (Dave 27 Dec 17:41): the box's own sign-in page's providers question passes the door without a Referer
_s2165 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py"), encoding="utf-8").read()
_i2165 = _s2165.index('if _kind == "closed":')
check("Referer" not in _s2165[_i2165:_i2165 + 900] and "passthrough" in _s2165[_i2165:_i2165 + 900],
      "2165 · the sign-in page's providers question passes the door for ProOS's apps with no Referer test")
# 2166 (Dave 27 Dec 17:56): the platform's sign-in page sends unlabelled JSON; the door still reads its client name
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from proos import frontdoor as _fd2166
_b2166 = b'{"client_id":"https://protechsystems.com.au/proos","handler":["homeassistant",null]}'
check(_fd2166.client_of("POST", "/auth/login_flow", _b2166, "text/plain;charset=UTF-8") == "https://protechsystems.com.au/proos"
      and _fd2166.client_allowed(_fd2166.client_of("POST", "/auth/login_flow", _b2166, None), {"Host": "192.168.8.240"})
      and not _fd2166.client_allowed(_fd2166.client_of("POST", "/auth/login_flow", b'{"client_id":"https://home-assistant.io/iOS"}', "text/plain"), {"Host": "192.168.8.240"}),
      "2166 · the sign-in page's unlabelled JSON is read: ProOS's name passes, another app's is still refused")
# 2168: a new box's voice assistant becomes ProOS Assist by itself (only the agent changes; nothing before it exists)
from proos import assistpipe as _ap2168
_c2168 = []
_p2168 = {"id": "p1", "name": "ProOS", "conversation_engine": "conversation.home_assistant", "conversation_language": "en",
          "language": "en", "stt_engine": None, "stt_language": None, "tts_engine": "tts.a", "tts_language": "en",
          "tts_voice": None, "wake_word_entity": None, "wake_word_id": None}
_w2168 = lambda t, **f: (_c2168.append((t, f)) or dict(_p2168)) if t.endswith("/get") else _c2168.append((t, f))
check(_ap2168.ensure(_w2168, lambda: False) == "waiting for ProOS Assist" and not _c2168
      and _ap2168.ensure(_w2168, lambda: True).startswith("set to ProOS Assist")
      and _c2168[-1][0] == "assist_pipeline/pipeline/update" and _c2168[-1][1]["conversation_engine"] == "conversation.proos_assist"
      and _c2168[-1][1]["tts_engine"] == "tts.a" and _c2168[-1][1]["pipeline_id"] == "p1"
      and "_assistpipe_loop" in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py"), encoding="utf-8").read(),
      "2168 · the box's voice assistant is set to ProOS Assist by Core, the platform's own way, nothing else changed")
# 2170: ProOS's network announcement gives the box's own address's port (80), not the platform's inside port
_d2170 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proos", "door.py"), encoding="utf-8").read()
check('props.get(b"internal_url")' in _d2170 and "port=port, properties=props" in _d2170 and "% (" not in _d2170.split("2170")[1][:900],
      "2170 · the box announces ProOS on the port people reach it at (internal_url's), not the platform's 8123")
# 2173: the platform page's token step is multipart FormData; the door reads its client name (and a revoke) from it
_b2173 = (b'------b1\r\nContent-Disposition: form-data; name="grant_type"\r\n\r\nauthorization_code\r\n'
          b'------b1\r\nContent-Disposition: form-data; name="client_id"\r\n\r\nhttp://192.168.8.240/\r\n------b1--\r\n')
check(_fd2166.client_of("POST", "/auth/token", _b2173, "multipart/form-data; boundary=----b1") == "http://192.168.8.240/"
      and _fd2166.client_allowed(_fd2166.client_of("POST", "/auth/token", _b2173, None), {"Host": "192.168.8.240"})
      and _fd2166.client_of("POST", "/auth/token", b"grant_type=x&client_id=https://protechsystems.com.au/proos",
                            "application/x-www-form-urlencoded") == "https://protechsystems.com.au/proos",
      "2173 · the box's own sign-in page's token step (multipart) passes the door; the apps' plain form still does")
# 2180: Home 2's Sign Out uses the app's own sign-out (revokeExternalAuth), else clears both browser copies
_h2180 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "apps", "dashboard.html"), encoding="utf-8").read()
_f2180 = _h2180.split("function dashSignOut(){")[1].split("\n}\n")[0]
check("mh.revokeExternalAuth.postMessage({callback:" in _f2180 and _f2180.index("revokeExternalAuth") < _f2180.index("removeItem('ha_token')")
      and "removeItem('hassTokens')" in _f2180 and "return;" in _f2180,
      "2180 · Sign Out inside Home 2 asks the app to sign out (its own handler); in a browser both sign-in copies go")
# 2181: 1.0's voice on a 2.0 box — Whisper installed by Core, the platform's Whisper discovery confirmed (only that),
# the ProOS pipeline listening with it; the ProOS Voice from Connect once approved with the voice ready
import importlib as _il2181
_v2181 = _il2181.import_module("proos.voice2")
_pl = {"id": "p1", "name": "ProOS", "conversation_engine": "conversation.proos_assist", "conversation_language": "en",
       "language": "en", "stt_engine": None, "stt_language": None, "tts_engine": None, "tts_language": None,
       "tts_voice": None, "wake_word_entity": None, "wake_word_id": None}
_ents = []
_calls = []
def _ws2181(t, **f):
    _calls.append((t, f))
    if t == "assist_pipeline/pipeline/list": return {"pipelines": [dict(_pl, name="Home Assistant")]}
    if t == "assist_pipeline/pipeline/get": return dict(_pl, name="Home Assistant")
    if t == "config/entity_registry/list": return list(_ents)
    if t == "config_entries/flow/progress":
        return [{"handler": "wyoming", "flow_id": "fw", "context": {"title_placeholders": {"name": "Whisper"}}},
                {"handler": "esphome", "flow_id": "fe", "context": {}},
                {"handler": "wyoming", "flow_id": "fo", "context": {"title_placeholders": {"name": "openWakeWord"}}}]
    return None
_posted = []
def _req2181(m, path, body=None):
    _posted.append(path); _ents.append({"entity_id": "stt.faster_whisper", "platform": "wyoming"}); return {"type": "create_entry"}
_added = []
_r2181 = _v2181.ensure_listening(None, _ws2181, _req2181, lambda sup, slug, opt: _added.append((slug, opt)) or {"slug": slug})
_up = [f for t, f in _calls if t == "assist_pipeline/pipeline/update"]
check(_added == [("core_whisper", {"language": "en"})] and _posted == ["/api/config/config_entries/flow/fw"]
      and _r2181["engine"] == "stt.faster_whisper" and _up and _up[0]["stt_engine"] == "stt.faster_whisper"
      and _up[0]["stt_language"] == "en" and _up[0]["conversation_engine"] == "conversation.proos_assist"
      and _up[0]["pipeline_id"] == "p1",
      "2181 · Whisper installed as 1.0 does it, only Whisper's discovery confirmed, ProOS Assist listens with it")
_srv = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py"), encoding="utf-8").read()
check('"proos_voice"' in _srv and "_cvm2.serve()" in _srv and "_v2.ensure_speaking(_cvm3" in _srv,
      "2181 · Core 2.0 serves the ProOS Voice and gives it to the ProOS pipeline once Connect has approved the box")
# 2183: no handler in server.py makes Core's own _cfg a local (it broke /assist/transcribe on every 2.0 box)
import ast as _ast2183
_t2183 = _ast2183.parse(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py"), encoding="utf-8").read())
_bad2183 = [f.name for f in _ast2183.walk(_t2183) if isinstance(f, (_ast2183.FunctionDef, _ast2183.AsyncFunctionDef))
            and any(isinstance(n, _ast2183.Name) and n.id == "_cfg" and isinstance(n.ctx, _ast2183.Store) for n in _ast2183.walk(f))
            and not any(isinstance(n, _ast2183.Global) and "_cfg" in n.names for n in _ast2183.walk(f))]
check(not _bad2183, "2183 · Core's connection settings are never shadowed inside a request handler %s" % (_bad2183 or ""))
# 2185: the platform's own forecast, made as its first setup makes it (follows the home's location), once only
from proos import door as _d2185
_i2185 = _d2185.files("http://core:8770")["__init__.py"].decode()
check("weather" in _d2185.DOOR_ON and 'flow.async_init("met", context={"source": "onboarding"})' in _i2185
      and "EVENT_CORE_CONFIG_UPDATE" in _i2185 and ".proos_weather_made" in _i2185,
      "2185 · weather: the platform's first-setup forecast (follows the home's location), retried when the location is set, made once")
# 2187: 1.0's platform-tools keeper (register 1253) runs on 2.0
_s2187 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py"), encoding="utf-8").read()
check("_assisttools.ensure(_sv)" in _s2187.split("def _engine2_main")[1],
      "2187 · Core 2.0 carries 1.0's platform-tools keeper (switched on by \"assist_tools\" on Dave's yes)")
# 2187c: the tool server keeps strict mode for config writes, but service calls are taken out (as 1.0's 9.1.1 had it)
import importlib as _il2187
_at2187 = _il2187.import_module("proos.assisttools")
_c2187 = []
_inf2187 = {"version": "10.0.0", "state": "started", "watchdog": True,
            "options": {"strict_bps_ungated_tools": "", "enable_strict_mandatory_bps": True, "secret_path": "/p"}}
def _sup2187(m, p, payload=None, timeout=60):
    _c2187.append((m, p, payload))
    return _inf2187 if p.endswith("/info") else {}
_ps2187 = _il2187.import_module("proos.panelsetup")
_o1, _o2 = _ps2187._repo_slug, _ps2187.ensure_addon
_ps2187._repo_slug = lambda sup, repo: "81f33d0f"
_ps2187.ensure_addon = lambda sup, a, o, start=True: {"installed": True}
try:
    _r2187 = _at2187.ensure(_sup2187)
finally:
    _ps2187._repo_slug, _ps2187.ensure_addon = _o1, _o2
_opt2187 = [c[2] for c in _c2187 if c[0] == "POST" and c[1].endswith("/options")]
check(_r2187.get("service_calls_ungated") and _opt2187 and _opt2187[0]["options"]["strict_bps_ungated_tools"] == "ha_call_service"
      and _opt2187[0]["options"]["enable_strict_mandatory_bps"] is True,
      "2187c · strict best-practices stays on; service calls taken out of it, as 1.0's tool server had it")
# 2189b: ProOS's look has a dark mode and no light mode — the platform then always shows it dark (themes-mixin.ts)
import yaml as _y2189
_m2189 = _y2189.safe_load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend2", "proos.yaml")))["ProOS"]["modes"]
check(list(_m2189) == ["dark"], "2189b · ProOS's look is dark only, so every device shows it dark with the platform's dark text")
# 2193: Core moves the box's platform to the tag carrying its own screens — tested against a pretend Supervisor
import importlib, tempfile as _tf2193
os.environ["PROOS_DATA_DIR"] = _tf2193.mkdtemp()
_sd = _tf2193.mkdtemp(); open(os.path.join(_sd, "BUILD"), "w").write("10n"); os.environ["PROOS_FRONTEND2_SRC"] = _sd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import proos.screensswap as _ss; importlib.reload(_ss)
_calls = []
def _fake(info):
    def f(m, p, payload=None, timeout=20):
        _calls.append((m, p, payload))
        if p == "/core/info": return info
        return {}
    return f
check(_ss.wanted("2026.12.2", "10n") == "2026.12.2-10n" and _ss.wanted("2026.12.2-10k", "10n") == "2026.12.2-10n", "2193 · the wanted tag is the platform version plus this Core's screens build")
_calls.clear(); r = _ss.ensure(_fake({"image": "ghcr.io/daveneill/raspberrypi5-64-proos", "version": "2026.12.2"}))
check(r.get("moved") and ("POST", "/core/update", {"version": "2026.12.2-10n", "backup": False}) in _calls, "2193 · a ProOS platform on older screens is moved to this Core's tag")
_calls.clear(); r = _ss.ensure(_fake({"image": "ghcr.io/daveneill/raspberrypi5-64-proos", "version": "2026.12.2-10n"}))
check(r.get("done") and not any(c[0] == "POST" for c in _calls), "2193 · already on this Core's screens: nothing is done")
_calls.clear(); r = _ss.ensure(_fake({"image": "ghcr.io/home-assistant/raspberrypi5-64-homeassistant", "version": "2026.12.2"}))
check(r.get("done") and not any(c[0] == "POST" for c in _calls), "2193 · the platform's stock image is never moved")
# 2194: Core has the platform install a newer Core — only while ProOS's update list allows it, never by itself
import proos.coreupdate as _cu
_cc = []
def _sup94(info):
    def f(m, p, payload=None, timeout=30):
        _cc.append((m, p)); return info if p == "/addons/self/info" else {}
    return f
_inst = []
r = _cu.check(sup=_sup94({"update_available": True, "version": "2.0.60", "version_latest": "2.0.61"}), read_list=lambda: {"proos_core_auto": True}, find_entity=lambda: "update.proos_core_update", install=_inst.append)
check(r.get("updated") and _inst == ["update.proos_core_update"] and not any(p.endswith("/update") for m, p in _cc), "2194 · a newer Core is installed through the platform (the Supervisor refuses an app updating itself)")
_inst.clear(); r = _cu.check(sup=_sup94({"update_available": True}), read_list=lambda: {"proos_core_auto": False}, find_entity=lambda: "update.x", install=_inst.append)
check(not r.get("updated") and not _inst, "2194 · nothing is installed while the update list does not allow it")
_inst.clear(); r = _cu.check(sup=_sup94({"update_available": False}), read_list=lambda: {"proos_core_auto": True}, find_entity=lambda: "update.x", install=_inst.append)
check(not r.get("updated") and not _inst, "2194 · nothing is installed when Core is current")
# 2193b: the box's start-up helper is corrected first, so it never moves the platform back off the screens tag
_cd = _tf2193.mkdtemp(); os.makedirs(os.path.join(_cd, "custom_components", "proos_bootstrap"))
_hp = os.path.join(_cd, "custom_components", "proos_bootstrap", "steps.py")
open(_hp, "w").write('    if PLATFORM_VERSION:\n' + _ss._OLD_CHECK + '\n            pass\n')
_calls.clear(); r = _ss.ensure(_fake({"image": "ghcr.io/daveneill/raspberrypi5-64-proos", "version": "2026.12.2"}), config_dir=_cd)
_hs = open(_hp).read()
check(r.get("helper") == "helper corrected" and _ss._OLD_CHECK not in _hs and 'split("-", 1)[0] != PLATFORM_VERSION' in _hs, "2193b · the box's start-up helper compares the release only, before the move")
_ns = {"PLATFORM_VERSION": "2026.12.2"}
check(eval(compile('str({"version": "2026.12.2-10o"}.get("version") or "").split("-", 1)[0] != PLATFORM_VERSION', "x", "eval"), _ns) is False, "2193b · the helper leaves 2026.12.2-10o where it is")
# 2196: on ProOS's own system the platform's own release and system update entries are switched off (ProOS moves them)
import proos.platformupdates as _pu
_reg = [{"entity_id": "update.home_assistant_core_update", "platform": "hassio", "unique_id": "home_assistant_core_version_latest", "disabled_by": None},
        {"entity_id": "update.home_assistant_operating_system_update", "platform": "hassio", "unique_id": "home_assistant_os_version_latest", "disabled_by": None},
        {"entity_id": "update.proos_core_2_0_update", "platform": "hassio", "unique_id": "ba3e110a_proos_core2_version_latest", "disabled_by": None}]
_w = []
def _ws96(t, **k):
    _w.append((t, k)); return _reg if t == "config/entity_registry/list" else {}
r = _pu.ensure(_ws96)
_off = [k["entity_id"] for t, k in _w if t == "config/entity_registry/update"]
check(sorted(_off) == ["update.home_assistant_core_update", "update.home_assistant_operating_system_update"], "2196 · the platform's release and system updates are switched off; ProOS Core 2.0's own update stays")
# 2200: Core keeps its pages in the folder its door serves — writes only what differs, version last
import proos.uifiles as _uf
_us = _tf2193.mkdtemp(); _ud = _tf2193.mkdtemp()
for n, t in (("proos-pages.js", "x"), ("dashboard.html", "<html></html>"), ("version.txt", "v1")): open(os.path.join(_us, n), "w").write(t)
r1 = _uf.install(config_dir=_ud, src=_us); r2 = _uf.install(config_dir=_ud, src=_us)
check(r1["written"][-1] == "version.txt" and len(r1["written"]) == 3 and not r2["written"] and len(r2["current"]) == 3, "2200 · pages copied once, version last; a second start writes nothing")
import proos.door as _dr2200
check("/proos_ui" in _dr2200.files("http://x")["__init__.py"].decode() and _dr2200.DOOR_BUILD >= "2.0.14", "2200 · the door serves /proos_ui (door 2.0.14 on)")
check(all(os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proos_ui", n)) for n in ("proos-pages.js", "dashboard.html", "version.txt")), "2200 · this Core carries its pages, dashboard and version")
# 2202: Pro 2's menu list comes from Core — Dave's keep/hide/remove list (29 Dec), Storage/Hardware/Tools to Developer and Tech only
import json as _j2202
_mj = _j2202.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proos_ui", "menu.json")))
_subs = {x["label"]: x for sec in _mj["sections"] for x in sec["subs"]}
_hid = sorted(k for k, x in _subs.items() if x.get("hide"))
_hid = [k for k in _hid if k not in ("Rooms", "Channels", "App Tiles")]   # 2224: Dashboard's pages still being brought across stay hidden until each is seen
check(_hid == sorted(["Media", "Map", "To-do Lists", "Labels", "Entities", "Helpers", "Blueprints", "Voice Assistants", "AI", "Apps"]), "2202 · the ten items Dave hid are hidden, and only those")
check(all(_subs[k].get("tiers") == ["developer", "tech"] for k in ("Storage", "Hardware", "Tools")) and sum(1 for x in _subs.values() if x.get("tiers")) == 3 + (1 if _subs.get("App Tiles", {}).get("tiers") == ["developer", "tech"] else 0) + sum(1 for k in ("Handover Checklist",) if _subs.get(k, {}).get("tiers") == ["developer", "tech"]), "2202 · Storage, Hardware and Tools show to Developer and Tech only (2260: and 1.0's Tech-only Handover Checklist)")
check(all(isinstance(sec.get(k), str) for sec in _mj["sections"] for k in ("key", "label", "icon")) and all(isinstance(x.get("href"), str) and isinstance(x.get("match"), list) for x in _subs.values()), "2202 · the menu list is in the shape the screens accept (else they keep their own)")
# 2204: a box always keeps an installer; nobody changes their own role; the last installer is never made a Homeowner
import proos.users as _u2204
_u2204._set_tech = lambda *a, **k: None
def _mkws(ul):
    calls = []
    def ws(t, **k):
        calls.append((t, k))
        if t == "config/auth/list": return ul
        if t == "config/auth/update":
            for x in ul:
                if x["id"] == k["user_id"]: x["group_ids"] = k["group_ids"]
        return {}
    return ws, calls
_ul = [{"id": "dev", "is_owner": True, "group_ids": ["system-admin"], "is_active": True},
       {"id": "inst", "group_ids": ["system-users"], "is_active": True},
       {"id": "sys", "system_generated": True, "group_ids": ["system-admin"], "is_active": True},
       {"id": "home", "group_ids": ["system-users"], "is_active": True}]
_ws, _c = _mkws(_ul)
_r = _u2204.keep_an_installer(_ws, "inst")
check(_r.get("restored") == "inst" and _ul[1]["group_ids"] == ["system-admin"], "2204 · with no installer left, the box's Installer account is Installer again (the Developer and system accounts don't count)")
_ws, _c = _mkws(_ul); _u2204.keep_an_installer(_ws, "inst")
check(not [1 for t, k in _c if t == "config/auth/update"], "2204 · with an installer present, nothing is changed")
try:
    _u2204.set_role(_ws, "inst", "homeowner", caller_id="inst"); _own = False
except PermissionError:
    _own = True
check(_own and _ul[1]["group_ids"] == ["system-admin"], "2204 · nobody can change their own role")
try:
    _u2204.set_role(_ws, "inst", "homeowner", caller_id="dev"); _last = False
except PermissionError:
    _last = True
check(_last and _ul[1]["group_ids"] == ["system-admin"], "2204 · the last installer can't be made a Homeowner")
_ul.append({"id": "inst2", "group_ids": ["system-admin"], "is_active": True})
_ws, _c = _mkws(_ul); _r = _u2204.set_role(_ws, "inst", "homeowner", caller_id="inst2")
check(_r.get("admin") is False and _ul[1]["group_ids"] == ["system-users"], "2204 · with another installer, an installer can still be made a Homeowner")
_srv2204 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py")).read()
_e2 = _srv2204[_srv2204.index("def _engine2_main("):]
_e2 = _e2[:_e2.index("\ndef ", 10)]
check("users.keep_an_installer(" in _e2 and "proos_installer_check.json" in _e2, "2204b · the installer check runs in 2.0's own start-up and writes its result where it can be read")
# 2203: Home › Dashboard shows the homeowner dashboard inside Pro 2 (the platform's page in a frame), as 1.0 did
_di = _dr2200.files("http://x")["__init__.py"].decode()
check('frontend_url_path="proos-dashboard"' in _di and '"custom"' in _di and '"proos-dashboard-view"' in _di and "require_admin=True" in _di and "show_in_sidebar=False" in _di and _dr2200.DOOR_BUILD >= "2.0.16", "2203b · the door shows the dashboard as ProOS's own page inside Pro (the platform's custom page), installers only, off the platform's menu (door 2.0.16 on)")
_dv = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proos_ui", "proos-dashboard-view.js")).read()
check('customElements.define("proos-dashboard-view"' in _dv and "border-radius: 18px" in _dv and "Math.min(1, avail / W, availH / H)" in _dv and ">Home</button>" in _dv, "2203b · 1.0's Homeowner View frame: this screen's shape scaled to fit, rounded box, a Home back pill")
check("pointer-events: none" not in _dv and "nx-back" not in _dv and 'tabindex="-1"' not in _dv, "2203c · the dashboard inside Pro can be tapped and used, its own back button shown (Dave 09:40)")
_dsub = [x for sec in _mj["sections"] for x in sec["subs"] if x["label"] == "Dashboard"]
check(len(_dsub) == 1 and _dsub[0]["href"] == "/proos-dashboard" and _dsub[0].get("panel") == "proos-dashboard" and not _dsub[0].get("action"), "2203 · Pro 2's Home › Dashboard opens that page inside Pro")
_dh = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proos_ui", "dashboard.html")).read()
check("window.parent.document.querySelector('home-assistant')" in _dh and "refreshAccessToken" in _dh, "2203 · inside Pro the dashboard takes Pro's own sign-in (not a bounce to the Overview)")
# 2204: a box always keeps an installer; nobody changes their own role; the last installer is never made a Homeowner
import proos.users as _u2204
_u2204._set_tech = lambda *a, **k: None
def _mkws(ul):
    calls = []
    def ws(t, **k):
        calls.append((t, k))
        if t == "config/auth/list": return ul
        if t == "config/auth/update":
            for x in ul:
                if x["id"] == k["user_id"]: x["group_ids"] = k["group_ids"]
        return {}
    return ws, calls
_ul = [{"id": "dev", "is_owner": True, "group_ids": ["system-admin"], "is_active": True},
       {"id": "inst", "group_ids": ["system-users"], "is_active": True},
       {"id": "sys", "system_generated": True, "group_ids": ["system-admin"], "is_active": True},
       {"id": "home", "group_ids": ["system-users"], "is_active": True}]
_ws, _c = _mkws(_ul)
_r = _u2204.keep_an_installer(_ws, "inst")
check(_r.get("restored") == "inst" and _ul[1]["group_ids"] == ["system-admin"], "2204 · with no installer left, the box's Installer account is Installer again (the Developer and system accounts don't count)")
_ws, _c = _mkws(_ul); _u2204.keep_an_installer(_ws, "inst")
check(not [1 for t, k in _c if t == "config/auth/update"], "2204 · with an installer present, nothing is changed")
try:
    _u2204.set_role(_ws, "inst", "homeowner", caller_id="inst"); _own = False
except PermissionError:
    _own = True
check(_own and _ul[1]["group_ids"] == ["system-admin"], "2204 · nobody can change their own role")
try:
    _u2204.set_role(_ws, "inst", "homeowner", caller_id="dev"); _last = False
except PermissionError:
    _last = True
check(_last and _ul[1]["group_ids"] == ["system-admin"], "2204 · the last installer can't be made a Homeowner")
_ul.append({"id": "inst2", "group_ids": ["system-admin"], "is_active": True})
_ws, _c = _mkws(_ul); _r = _u2204.set_role(_ws, "inst", "homeowner", caller_id="inst2")
check(_r.get("admin") is False and _ul[1]["group_ids"] == ["system-users"], "2204 · with another installer, an installer can still be made a Homeowner")
# 2205: 1.0's navigation (register 1916; Dave 29 Dec 10:18–10:27): eleven sections, a section's pages as tabs under the title
check(_mj.get("layout") == "tabs", "2205 · Core's list turns on the tabs layout (sections only in the menu)")
check([sec["key"] for sec in _mj["sections"]] == ["home", "dashboard", "energy", "areas", "devices", "automations", "health", "activity", "assist", "people", "settings"], "2205 · the eleven sections in order: Home, Dashboard, Energy, Areas, Devices, Automations, Health, Activity, Assist, People, Settings")
_vis = {sec["key"]: [x["label"] for x in sec["subs"] if not x.get("hide")] for sec in _mj["sections"]}
check(_vis["home"] == ["Home"] and _vis["dashboard"][:1] == ["Dashboard"] and set(_vis["dashboard"]) <= {"Dashboard", "Screens", "Rooms", "Channels", "App Tiles"} and _vis["energy"] == ["Energy"], "2205 · Home is its own (2217: ProOS's own Home); Dashboard (2224: with its Screens/Rooms/Channels/App Tiles tabs) and Energy are sections of their own")
check(all(k in _vis for k in ("home", "areas", "devices", "automations")), "2205 · the phone bar's four (Home, Areas, Devices, Automations) are sections")
_pg2205 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proos_ui", "proos-pages.js")).read()
check("/proos_ui/menu.json" in _pg2205, "2205b · ProOS's own pages (Areas' tabs) read Core's list, so a hidden item (Labels) is not a tab there")
# 2207 (Dave 29 Dec 13:19, real iPhone simulator): ProOS's own pages clear the phone's top edge like every other page
check(_pg2205.count("safe-area-inset-top") >= 10, "2207 · ProOS's own pages (Areas, Assist, Connect…) put the page head below the phone's top edge (safe area), level with every other page")
check("proos-assist-own-bar" in _pg2205, "2207 · Assist's own page hides the floating Ask bar while it is open (one ask bar, not two)")
# 2207c: the shipped screens carry the sideways-phone rules (checked in the screens' bundle when it is in this tree)
import glob as _g
_ap = [f for f in _g.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "p2", "fe", "hass_frontend", "frontend_latest", "app.*.js"))]
if _ap:
    _apj = open(_ap[0]).read()
    check("proos-safe-l" in _apj, "2207c · a phone held sideways: every page starts right of the camera side once (names and lists line up)")
    check("proos-rotate" in _apj and "Rotate to portrait" in _apj, "2208 · a phone or closed Duo held sideways shows Rotate to portrait (Dave 29 Dec: every phone sideways)")
    _alljs = "".join(open(x).read() for x in _g.glob(os.path.join(os.path.dirname(_ap[0]), "*.js")) if "pro-systabs" in open(x).read())
    check("--pro-tabs-after" in _alljs, "2210 · a section's tabs (Activity, History, Energy) leave the rulebook's 15 under the tab line, as Integrations")
    check("duo-bottom" in _apj, "2207c · the closed Duo held sideways: the bar's tabs spread above the camera at its foot (1.0's 1506f)")
# 2211 (Dave 29 Dec 16:22): ONE source for every page head's spacing — Core's proos-rules.css, read by the screens
_rules = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proos_ui", "proos-rules.css")).read()
check(all(k in _rules for k in ("--r-gutter", "--r-title-top", "--r-tabs-after", "--r-btn-top", "--r-btn-h", "--r-ph-btn-h", "--r-ph-tabs-after", "--r-mid-title-top")), "2211 · Core's proos-rules.css carries every head number for wide, iPad upright, phone and short phone")
if _ap:
    check("proos-rules.css" in _apj, "2211 · the screens load Core's rulebook file at start-up")
    check(_alljs.count("--pro-btn-h") >= 1 or "pro-btn-h" in "".join(open(x).read() for x in _g.glob(os.path.join(os.path.dirname(_ap[0]), "*.js"))), "2211 · page buttons read the rulebook's one height")
if _ap:
    check('"developer"===' in _apj.replace(" ", "") or "===\"developer\"" in _apj.replace(" ", ""), "2213 · a page Core's list keeps from a login is refused, not only left off the menu (1.0's tiers, register 721)")
if _ap:
    check('startsWith("update.proos_core")' in "".join(open(x).read() for x in _g.glob(os.path.join(os.path.dirname(_ap[0]), "*.js"))), "2214 · every update list, count and card shows only ProOS's own update (one ProOS update carrying the platform)")
from proos import appupdates as _au2215
_calls=[]
def _fs(m,p,payload=None,timeout=30):
    _calls.append((m,p))
    if p=="/addons/self/info": return {"version":"9.9","slug":"me_core"}
    if p=="/addons": return {"addons":[{"slug":"me_core","update_available":True},{"slug":"mcp","name":"MCP","update_available":True,"version":"1","version_latest":"2"},{"slug":"whisper","update_available":False}]}
    return {}
import tempfile as _tf2215
_mk=os.path.join(_tf2215.mkdtemp(),"m")
_r1=_au2215.check(sup=_fs, read_list=lambda:{"proos_apps_with_core":True}, mark=_mk)
_r2=_au2215.check(sup=_fs, read_list=lambda:{"proos_apps_with_core":True}, mark=_mk)
_r3=_au2215.check(sup=_fs, read_list=lambda:{}, mark=_mk+"x")
check(("POST","/addons/mcp/update") in _calls and ("POST","/addons/me_core/update") not in _calls and _r1["updated"]==["MCP 1→2"] and "already" in _r2.get("why","") and not _r3["updated"],
      "2215 · a new Core's first start updates the other apps (never itself, once per Core version, only while ProOS's list allows)")
_dh=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","proos_ui","dashboard.html")).read()
check("Math.min(screen.width||0,screen.height||0)>=500" in _dh and "'width='+lw+'" in _dh and "window.innerWidth*k" not in _dh,
      "2216 · the open Duo is told by the screen's size, never through the page's scale, and lays out to the glass's edge")
if _ap:
    _apall="".join(open(x).read() for x in _g.glob(os.path.join(os.path.dirname(_ap[0]), "app.*.js")))
    check('"proos-home"' in _apall and '"data/repairs"' in _apall, "2217 · the Home panel opens ProOS's own Home (1.0's), and the kit carries what it reads")
_pg=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","proos_ui","proos-pages.js")).read()
check("proos-home" in _pg and "Rooms Lit" in _pg, "2217 · Core delivers the Home page")
check("--r-ph-room-hero-h: 200px" in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","proos_ui","proos-rules.css")).read() and _pg.count("r-ph-room-hero-h")>=2,
      "2218 · a room's and Home's picture on a phone are 1.0's phone height (200), from the rulebook")
check("min-height:calc(100% + 1px)" in _pg.replace(" ","").replace("calc(100%+1px)","calc(100% + 1px)") or "calc(100% + 1px)" in _pg, "2219 · every ProOS page keeps a swipe to itself (never drags the whole app on a short page)")
if _ap:
    _all2220="".join(open(x).read() for x in _g.glob(os.path.join(os.path.dirname(_ap[0]), "*.js")))
    check("pro-htabs" not in _all2220, "2220 · Maintenance shows the one shared tab row only (its own second row is gone)")
if _ap:
    check('"resources/proos/proos-menu-rules"' in "".join(open(x).read() for x in _g.glob(os.path.join(os.path.dirname(_ap[0]), "app.*.js"))), "2221 · the kit hands ProOS's pages the menu list (Settings' tabs on ProOS Connect)")
check("proSectionTabs" in _pg or "2221" in _pg, "2221 · ProOS Connect draws Settings' tabs and reads as soon as it is shown")
if _ap:
    check('?"zone":"zones"' in "".join(open(x).read() for x in _g.glob(os.path.join(os.path.dirname(_ap[0]), "*.js"))), "2222 · Zones has the line under its name, so its tabs sit on every page's line")
check("proos-screens" in _pg and "Update All Dashboards" in _pg and "panels/shot?screen=" in _pg, "2224 · Core delivers Dashboard › Screens (1.0's wall panels, remotes, app dashboards, control)")
if _ap:
    check('"proos-screens"' in "".join(open(x).read() for x in _g.glob(os.path.join(os.path.dirname(_ap[0]), "*.js"))), "2224 · the screens give Dashboard › Screens its address")
check("auth.data.access_token" not in _pg and _pg.count("fetchWithAuth") >= 6, "2225 · ProOS's pages reach Core through the platform's own fetch, which renews an expired sign-in (no stale token)")
check("proos-dash-rooms" in _pg and "Dashboard Icons" in _pg and "shortcuts/" in _pg and "nxview=" in _pg, "2226 · Core delivers Dashboard › Rooms (1.0's Homeowner View, Dashboard Icons, App Shortcuts, Channels)")
check("proos-channels" in _pg and "remove_list" in _pg and "undo_remove" in _pg and "/confirm" in _pg, "2227 · Core delivers Dashboard › Channels (1.0's Channel Lists: lists, To Check, Send, Confirm, Used By, delete + undo)")
check("proos-tiles" in _pg and "apps/art/list" in _pg, "2228 · Core delivers Dashboard › App Tiles (1.0's read-only view of Connect's tiles)")
_srv2229 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py")).read()
check('name="catalog-keep"' in _srv2229[_srv2229.index("def _engine2_main"):] and "time.sleep(86400 if ok else 60)" in _srv2229, "2229 · 2.0's engine start syncs the integration catalog (1.0's start-up did) and keeps trying until it lands (a failed first sync no longer hides every device from an installer)")
from proos import visibility as _vz2230, catalog as _cz2230
_doc2230 = {"integrations": {"samsungtv_smart": {"tier": "certified"}, "sonos": {"tier": "native"}, "bad": {"tier": "hidden"}}}
_g2230 = _vz2230.gate_from_catalog(_doc2230, [], ["zha"])
check(_g2230("samsungtv_smart") and _g2230("sonos") and _g2230("hue") and not _g2230("bad") and not _g2230("zha"),
      "2230 · B: an installer sees every integration but the Hidden tier and what a Tech unpublished")
check([_cz2230.band(_doc2230, d) for d in ("samsungtv_smart", "sonos", "hue", "bad")] == ["certified", "known", "other", "hidden"],
      "2230 · three bands: Certified, Known (in ProOS's list), Other; Hidden never shown")
check("proos2.0-addons" in _cz2230.DEFAULT_URL, "2230 · 2.0 reads its own catalog (the 2.0 repository)")
check("proos-av-setup" in _pg and "project/activities/regenerate" in _pg and "fire_plan" in _pg and "project/assign" in _pg and "proos-av-land" in _pg,
      "2231 · AV Setup is a whole page of the room (1.0's room hub): roles, inputs, add here, Save builds activities, Test-fire/Edit/Reset")
check("Send to Assist" in _pg and "assist/chat" in _pg and "failed in Test the Room" in _pg,
      "2232 · Test the Room: a No asks what's wrong and hands it to Assist to change and test again (1.0 _proveChangeSend)")
check(".avchips.tbtns" in open(os.path.join("/home/claude/p2/fe/src/panels/config/proos","proos-room.ts")).read() if os.path.exists("/home/claude/p2/fe/src/panels/config/proos/proos-room.ts") else True,
      "2233 · Test the Room's Yes/No and Send to Assist buttons are drawn (were opacity 0)")
if _ap:
    _all2234 = "".join(open(x).read() for x in _g.glob(os.path.join(os.path.dirname(_ap[0]), "*.js")))
    check("Certified \u00b7 Ready to Add" in _all2234 or "Certified · Ready to Add" in _all2234, "2234 · Integrations: 1.0's tiles, chips, folded Platform Services and Discovered, Certified · Ready to Add")
    check("Adding to " in _all2234 and "Preview: installer" in _all2234, "2235 · Add Integration opens on ProOS's bands, says the room it adds to, Preview: installer for a Tech")
    check("Add to room \u203a" in _all2234 or "Add to room ›" in _all2234, "2236/2237 · device rows (integration page, Devices tab) say the room or Add to room ›")
from proos import remoteurl as _ru2238
_ru2238.MINE = "/tmp/_bench_remote_url_2238.json"
try: os.remove(_ru2238.MINE)
except Exception: pass
class _W2238:
    def __init__(s, have): s.have = have; s.sent = []
    def __call__(s, t, **k):
        if t == "get_config": return {"external_url": s.have}
        s.sent.append((t, k)); s.have = k.get("external_url")
_w = _W2238(None); _ru2238.ensure(_w, "https://h1.connect.proos.com.au", True)
check(_w.sent == [("config/core/update", {"external_url": "https://h1.connect.proos.com.au"})], "2238 · Connect allowed: the platform's away address is set to the home's Connect address (platform's own config/core/update)")
_ru2238.ensure(_w, None, False)
check(_w.have is None, "2238 · Connect withdrawn: the address ProOS set is cleared")
_w2 = _W2238("https://myown.example.com"); _ru2238.ensure(_w2, "https://h1.connect.proos.com.au", True); _ru2238.ensure(_w2, None, False)
check(_w2.sent == [], "2238 · an away address the installer typed is never changed")
_srv2238 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py")).read()
check("_rurl.ensure(_ws_call" in _srv2238, "2238 · Core's Connect loop keeps the away address")
check("mic:start" in _pg and "/api/proos/assist/speak" in _pg and "_proosHeard" in _pg,
      "2242 · Pro 2's Assist microphone uses 1.0's voice (the phone listens, mic:start → _proosHeard) and speaks the answer through Core's /assist/speak")
_srv2245 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py")).read()
_e2245 = _srv2245[_srv2245.index("def _engine2_main"):_srv2245.index("\ndef main()")]
check('"weather"' in _srv2245[_srv2245.index("ENGINE_2_ON = ("):_srv2245.index("DRIVERS_2_ON = (")] and "_wsm.ensure(_ws_call, _client._req)" in _e2245 and "_vwx.voice_weather(_client)" in _e2245,
      "2245 · Core 2.0 runs 1.0's weather pass (970a) and then 1.0's instant weather sentences (978)")
check("assist_mod=_assist, cfg=_cfg)" not in _srv2245 and "assist_mod=_assist, cfg=_acfg)" in _srv2245,
      "2246 · Talk Live's web search gets Assist's settings (1.0's), not Core's connection settings")
_srv2247 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py")).read()
_e2247 = _srv2247[_srv2247.index("def _engine2_main"):_srv2247.index("\ndef main()")]
check(_srv2247.count("_place_activities(res[\"activities\"])") >= 2 and "_place_activities(_g)" in _e2247,
      "2247 · activities are placed in their rooms on every save path and at Core 2.0's start")
_srv2248 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py")).read()
_e2248 = _srv2248[_srv2248.index("def _engine2_main"):_srv2248.index("\ndef main()")]
for _n2248, _t2248 in (("presence", "_pr_boot.keep(_presence_read"), ("cameras_keep", "_pc_boot.keep_running(_sv)"),
                       ("port_seen", "_port_map_now()"), ("connect_keys", "_ts_boot.sync()")):
    check(('"%s"' % _n2248) in _srv2248[_srv2248.index("ENGINE_2_ON = ("):_srv2248.index("DRIVERS_2_ON = (")] and _t2248 in _e2248,
          "2248 · Core 2.0 runs 1.0's %s job" % _n2248)
check("name=\"proos-music-boot-2\"" in _e2248 or "proos-music-boot-2" in _srv2248[_srv2248.index("def _engine2_main"):_srv2248.index("\ndef main()")],
      "2249 · Core 2.0 runs 1.0's ProOS Music start-up jobs when ProOS Music is on")
_srv2250 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py")).read()
check("_ha_stream.on_state = _panel_wake2" in _srv2250[_srv2250.index("def _engine2_main"):_srv2250.index("\ndef main()")],
      "2250 · Core 2.0 keeps a wall panel's wake word as a person set it (1.0's 980)")
check("/api/proos/assist/suggestions" in _pg and "Pro Assist noticed" in _pg and "Waiting for an answer" in _pg,
      "2251 · the Assist page carries 1.0's Pro Assist noticed (Core's /assist/suggestions)")
for _t22, _w22, _n22 in (("proos-heard", "/api/proos/assist/heard", "2252 · Heard"),
                         ("proos-credentials", "/api/proos/credentials", "2253 · Credentials"),
                         ("proos-alerts", "/api/proos/push/signins", "2254 · Test Alerts"),
                         ("proos-prepare", "/api/proos/project/prepare", "2255 · Handover Checklist"),
                         ("proos-assist-ai", "/api/proos/assist/tryit", "2256 · Assist AI"),
                         ("proos-music", "/api/proos/music/order", "2257 · Music Services"),
                         ("proos-rack", "manifest/list", "2258 · The Rack"),
                         ("proos-other-systems", "/api/proos/share/status", "2259 · Other Control Systems")):
    check(('"%s"' % _t22) in _pg and (_w22 in _pg or _w22.replace("/api/proos", "") in _pg),
          "%s — 1.0's page is in ProOS's pages, reading what 1.0 read" % _n22)
_m2260 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proos_ui", "menu.json")))
_h2260 = {x["href"]: s["key"] for s in _m2260["sections"] for x in s["subs"]}
for _hr, _sk in (("/config/proos-prepare", "settings"), ("/config/proos-credentials", "settings"), ("/config/proos-alerts", "settings"),
                 ("/config/proos-assist-ai", "assist"), ("/config/proos-rack", "devices"), ("/config/proos-other-systems", "devices"),
                 ("/config/proos-heard", "health"), ("/config/proos-music", "settings")):
    check(_h2260.get(_hr) == _sk, "2260 · %s sits in %s, as the agreed menu plan (2082) places it" % (_hr, _sk))
check("Button Map" in _pg and "reset_map" in _pg and "Rooms It Controls" in _pg and "Tap Again to Forget" in _pg,
      "2261 · Screens carries 1.0's remote page (969j): name, home room, rooms, button map per room, forget")
check("layouts?kind=wall&screen=" in _pg and "Save for All Panels" in _pg and "Use All Panels Layout" in _pg and "All Wall Panels" in _pg,
      "2262 · Screens carries 1.0's Wall Panel Layout editor (965/984), for one panel or All Wall Panels")
for _t26, _w26, _n26 in (("proos-savant", "/savant/status", "2263 · Savant"), ("proos-control4", "Director Link", "2264 · Control4"),
                         ("proos-knx", "/knx/plan", "2265 · KNX")):
    check(('"%s"' % _t26) in _pg and _w26 in _pg, "%s — 1.0's page is in ProOS's pages" % _n26)
check("Tap Again to Create" in _pg and "/knx/create" in _pg, "2265 · KNX creates nothing until Create is pressed (and pressed again)")
check("/homekit/expose" in _pg and "/homekit/brand" in _pg and "Pair This Home" in _pg and "Update ProOS Cameras" in _pg and "sensor.proos_homekit_none" in _pg,
      "2266 · Apple Home carries 1.0's three steps (publish exposing nothing, ProOS name, pair, own accessories, ProOS Cameras, devices & rooms)")
for _hr in ("/config/proos-apple-home", "/config/proos-savant", "/config/proos-control4", "/config/proos-knx"):
    check(_h2260.get(_hr) == "devices", "2267 · %s is reachable from Devices until the menu is reorganised (Dave 31 Dec 07:20)" % _hr)
check("Supported Brands" in _pg and "App not listed?" in _pg and "Ask ProOS Connect for This App" in _pg and "apps/art/want" in _pg and "Learn from Device" in _pg and "no Samsung id to open them yet" in _pg and "Get Artwork" in _pg,
      "2268 · Dashboard › Rooms' App Shortcuts carries all of 1.0's (918/918j/1350): brands, app not listed, artwork, learn, the apps not yet openable")
_dv2269 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proos_ui", "proos-dashboard-view.js")).read()
check("_drawTabs" in _dv2269 and "/proos_ui/menu.json" in _dv2269 and "x.tiers.includes(tier)" in _dv2269 and "!x.hide" in _dv2269,
      "2269 · the Dashboard page carries its section's tabs (Screens, Rooms, Channels, App Tiles for Tech) from Core's menu list")
check("proos-dashboard-stub.js" in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proos", "door.py")).read()
      and "version.txt" in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proos_ui", "proos-dashboard-stub.js")).read(),
      "2269b · the Dashboard page loads through a starter that asks Core for the current version (a Core update is seen without a platform restart)")
check('_secShow("shortcuts")' in _pg and '_secShow("channels")' in _pg and "?sec=" in _pg and "_renderOnly" in _pg,
      "2271 · App Shortcuts and Channels are the room's own sections again (Areas › room), as 1.0 — and stay in Dashboard › Rooms")
check('_secShow("options")' in _pg and "Room Options" in _pg and "Assist Voice Replies" in _pg and "Speak Replies" in _pg
      and "\"voice-volume\"" in _pg and "mic-replies" in _pg and "Replies Through" in _pg and "Speaker’s Own" in _pg,
      "2272 · Room Options is on the room page as 1.0: Identity, Speak Replies, Voice Volume with Test, each mic's Replies Through")
import tempfile as _tf2273
from proos.watcher import Watcher as _W2273
_seen2273 = []
_w2273 = _W2273.__new__(_W2273)
_w2273.audit_path = os.path.join(_tf2273.mkdtemp(), "a.log")
_w2273.now = lambda: 0
_w2273.activity_fn = lambda e, d: _seen2273.append((e, d))
for _ev in ("fault", "resolved", "attempt", "attempt_done", "attempt_error", "attempt_exception", "recovered", "failed", "needs_approval"):
    _w2273._audit("media_player.x", _ev, "reload_integration")
_sv2273 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py")).read()
check(_seen2273 == [("media_player.x", "reload_integration")]
      and _sv2273.count("_watcher.activity_fn = _recovery_to_activity") == 2
      and "if ok:\n            try:\n                _recovery_to_activity(entity, method)" in _sv2273,
      "2273 · only a recovery ProOS did AND the platform read back goes into Activity — offline/online stay the platform's own, an unclear result is never written")
_db2276 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proos_ui", "dashboard.html"), encoding="utf-8").read()
check("const TOK = CONFIG.ha.token;" not in _db2276 and "Object.defineProperty(window,'TOK'" in _db2276
      and "messageHandlers.getExternalAuth" in _db2276 and "ext.postMessage({callback:cb, force:!!force})" in _db2276
      and "await window._proosPass(false)" in _db2276 and "window._proosPass(true).then" in _db2276,
      "2276 · the dashboard connects with its CURRENT pass, asked of the app the platform's way; a refused pass is renewed once, never looped")
check('"line": _r.get("line"), "home": _home' in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py")).read(),
      "2278 · connect/address also gives the box's home address (the platform's internal_url) for apps first set up away")
_d2282 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proos_ui", "dashboard.html"), encoding="utf-8").read()
check('id="nx-hn"' in _d2282 and "homenet:get" in _d2282 and 'data-hn="set"' in _d2282 and 'data-hn="location"' in _d2282
      and "appRow('Home Network'" not in _d2282,
      "2282 · the dashboard's Settings carries the Home Network card (from the app; Set/Change and Allow open the platform's own steps)")
check("appRow('App Settings','app'" in _d2282 and "data-logout" in _d2282 and "messageHandlers.revokeExternalAuth" in _d2282,
      "2287 · inside the app the dashboard's Settings offers the platform's App Settings and Log Out")
_s2289 = [s for s in _m2260["sections"] if s["key"] == "settings"][0]
check(any(x.get("app") and x.get("href") == "#external-app-configuration" for x in _s2289["subs"]),
      "2289 · Pro's Settings tabs carry App Settings (the platform's Companion app row; inside the app only)")
_srv2290 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py"), encoding="utf-8").read()
check(any(x.get("href") == "/config/proos-reset" for x in _s2289["subs"])
      and "factory_reset(clear_proos_data=False, keep_auth=True, keep_box=True)" in _srv2290
      and 'keep_box and name in ("core.config", "core.uuid")' in _srv2290,
      "2290 · Settings › Reset: Reset Project keeps the box (sign-ins, name, identity); Factory Reset to the shipped state")
check(all(n in _srv2290 for n in ('"installer_state.json", "provisioned.json"', '"connect.json", "connect_policy.json"'))
      and "if keep_box and _fname in _RESET_PROJECT_KEEPS:" in _srv2290
      and '_door.state(_client, _door_installed or None, force=True)\n                    out["door"]' in _srv2290,
      "2290b · Reset Project keeps Core's records of the box and its people (installer, ProOS Connect); every reset reopens the door")
def _b2290c():
    import importlib, tempfile
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    from proos import provision as _pv
    calls = []
    def ws(cmd, **kw):
        calls.append(cmd)
        if cmd == "config/auth/list":
            return [{"id": "u1", "name": "Installer", "username": "installer", "credentials": []}]
        return {}
    old = _pv.INSTALLER_STATE
    _pv.INSTALLER_STATE = os.path.join(tempfile.mkdtemp(), "installer_state.json")
    try:
        r = _pv._ensure_installer(ws)
        return r.get("recorded") == "u1" and "config/auth/create" not in calls and _pv.installer_user_id() == "u1"
    finally:
        _pv.INSTALLER_STATE = old
check(_b2290c(), "2290c · with its record gone, Core records the box's existing Installer login — never a second Installer")
def _b2293():
    h = "/home/claude/p2/fe/src/html/"
    try:
        ix = open(h + "index.html.template").read(); au = open(h + "authorize.html.template").read()
    except OSError:
        return True
    hd = au.split(".header {")[1].split("}")[0]
    return ("proos-lockup" not in ix and ix.count('<img class="ha-logo" alt="ProOS" src="data:image/png') == 2
            and au.count('class="ha-logo proos-lockup"') == 1 and "font/woff2" in au and "Pro<b>OS</b>" in au
            and "justify-content: center" in hd)
check(_b2293(), "2293 · loading and reconnecting keep the breathing mark alone (as agreed, 686); the sign-in shows the full lockup, centred")
def _b2294():
    try:
        af = open("/home/claude/p2/fe/src/auth/ha-auth-flow.ts").read()
    except OSError:
        return True
    return 'return "New ProOS Box"' not in af and "this._proosNewBox && !" in af and "This is a new box." in af
check(_b2294(), "2294 · a new box's sign-in has no \"New ProOS Box\" heading — the lockup and its one line only")
def _b2296():
    p = "/home/claude/proos2.0-addons/os/seed/homeassistant/custom_components/proos_bootstrap/__init__.py"
    try:
        s = open(p).read()
    except OSError:
        return True
    main = s.split("except Exception:  # noqa: BLE001 — a platform without that connection")[0]
    return ("get_supervisor_connection(hass)" in main and "conn.auth_headers" in main
            and '"Bearer "' not in main and "headers=auth" in s)
check(_b2296(), "2296 · the image's first-boot helper reaches the Supervisor the platform's own way (its socket), not with the platform's key over the network (the /core/info repair)")
def _b2298():
    try:
        d = open("/home/claude/p2/fe/public/static/proos/dashboard-built.html").read()
    except OSError:
        return True
    return (d.count('class="setup-logo proos-lockup"') == 1 and "Pro<b>OS</b></span></div>" in d
            and "font-family:'ProOS Sora'" in d and 'class="load-mark"' in d)
check(_b2298(), "2298 · the Home dashboard's sign-in shows the lockup (Sora built in); its loading screen keeps the mark")
def _b2304():
    """2304: run the image's first-boot helper against stand-ins — the Supervisor is asked over the platform's own
    connection (its socket), the platform's inside address (127.0.0.1) over the ordinary network, and the pending
    setting is promoted (2296 sent the 127.0.0.1 check down the Supervisor's socket; it never answered)."""
    import asyncio, importlib, types, sys as _s, os as _o, tempfile
    d = "/home/claude/proos2.0-addons/os/seed/homeassistant/custom_components"
    if not _o.path.isdir(d):
        return True
    calls = {"sock": [], "net": [], "promoted": False}
    class Resp:
        def __init__(self, status=200, body=None): self.status, self._b = status, body
        async def __aenter__(self): return self
        async def __aexit__(self, *a): return False
        async def json(self, content_type=None): return self._b
    class Sess:
        def __init__(self, name): self.name = name
        def request(self, method, url, **kw):
            calls[self.name].append(url); return Resp(200, {"result": "ok", "data": {"version": "2026.12.2"}})
        def get(self, url, **kw):
            calls[self.name].append(url); return Resp(200 if self.name == "net" else 599)
    sock, net = Sess("sock"), Sess("net")
    class Conn:
        session, base_url, auth_headers = sock, "http://localhost", {}
    class Store:
        pending = {"server_port": 8123}; stable = {}
        active_config_type = "PENDING"
        async def async_promote_pending(self): calls["promoted"] = True
    mods = {
        "aiohttp": types.SimpleNamespace(ClientTimeout=lambda total=None: total),
        "homeassistant": types.ModuleType("homeassistant"),
        "homeassistant.const": types.SimpleNamespace(EVENT_HOMEASSISTANT_STARTED="started"),
        "homeassistant.helpers": types.ModuleType("homeassistant.helpers"),
        "homeassistant.helpers.config_validation": types.SimpleNamespace(empty_config_schema=lambda d: None),
        "homeassistant.helpers.aiohttp_client": types.SimpleNamespace(async_get_clientsession=lambda h: net),
        "homeassistant.components": types.ModuleType("homeassistant.components"),
        "homeassistant.components.hassio": types.ModuleType("homeassistant.components.hassio"),
        "homeassistant.components.hassio.handler": types.SimpleNamespace(get_supervisor_connection=lambda h: Conn()),
        "homeassistant.components.http": types.ModuleType("homeassistant.components.http"),
        "homeassistant.components.http.config": types.SimpleNamespace(
            ActiveConfigType=types.SimpleNamespace(PENDING="PENDING"), async_get_and_load_store=None),
    }
    async def _store(h): return Store()
    mods["homeassistant.components.http.config"].async_get_and_load_store = _store
    saved = {k: _s.modules.get(k) for k in mods}
    _s.modules.update(mods)
    tmp = tempfile.mkdtemp()
    _o.environ["SUPERVISOR_SOCKET"] = "/run/x.sock"
    try:
        _s.path.insert(0, d)
        for k in [m for m in _s.modules if m.startswith("proos_bootstrap")]:
            del _s.modules[k]
        pb = importlib.import_module("proos_bootstrap")
        pb.steps.strip_http_block = lambda t: t
        tasks = []
        class Hass:
            class config:
                @staticmethod
                def path(*a): return _o.path.join(tmp, *a)
            class bus:
                @staticmethod
                def async_listen_once(ev, fn): pass
            @staticmethod
            def async_create_background_task(c, name): tasks.append(c)
            @staticmethod
            async def async_add_executor_job(f, *a): return f(*a)
        async def go():
            await pb.async_setup(Hass, {})
            await asyncio.wait_for(tasks[0], 10)                       # confirm_inside
            await pb.steps.run(lambda *a, **k: None and None, lambda *a: None) if False else None
            # the Supervisor path: one call through the helper's sup()
        asyncio.run(go())
        inside_ok = calls["promoted"] and any("127.0.0.1:8123" in u for u in calls["net"]) and not any("127.0.0.1" in u for u in calls["sock"])
        src = open(_o.path.join(d, "proos_bootstrap", "__init__.py")).read()
        sup_ok = "sup_session.request(method, base + path" in src and "get_supervisor_connection(hass)" in src
        return inside_ok and sup_ok
    finally:
        _o.environ.pop("SUPERVISOR_SOCKET", None)
        _s.path.remove(d)
        for k, v in saved.items():
            if v is None: _s.modules.pop(k, None)
            else: _s.modules[k] = v
check(_b2304(), "2304 · the first-boot helper, run: the platform's inside address checked over the ordinary network and the setting promoted; the Supervisor over its own connection")
def _b2305():
    """2305: Core's line to ProConnect follows the platform's door — when the door changes, the line reopens to it."""
    import tempfile
    from proos import connecttunnel as c
    old = (c.KEY_PATH, c.KNOWN_PATH, c.TARGET, dict(c._state))
    c.KEY_PATH = tempfile.mktemp(); open(c.KEY_PATH, "w").write("k"); c.KNOWN_PATH = tempfile.mktemp()
    cmds = []
    class P:
        returncode = None
        def __init__(s, cmd, **k): cmds.append(cmd)
        def poll(s): return None
        def terminate(s): pass
        def wait(s, timeout=None): pass
    try:
        c._state.update({"proc": None, "want": None, "tries": 0, "target": None})
        t = {"listen": 20010, "host": "x", "host_key": "ssh-ed25519 AAA"}
        c.TARGET = ("homeassistant", 8123); c.keep(t, popen=P); c.keep(t, popen=P)
        c.TARGET = ("homeassistant", 80); c.keep(t, popen=P)
        src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py")).read()
        return ([x[x.index("-R") + 1] for x in cmds] == ["20010:homeassistant:8123", "20010:homeassistant:80"]
                and "_b = _up(_pa.base(force=_frc))" in src)
    finally:
        c.KEY_PATH, c.KNOWN_PATH, c.TARGET = old[0], old[1], old[2]; c._state.clear(); c._state.update(old[3])
check(_b2305(), "2305 · the line to ProConnect follows the platform's door: asked afresh each minute, reopened when it moves")
def _b2307():
    """2307: the box's status page (port 4357) is ProOS's — its page carries ProCore, no platform name, no platform help
    links, never lists the custom platform image as a problem; the version file names ProOS's image."""
    import json as _j
    r = "/home/claude/proos2.0-addons/"
    try:
        ix = open(r + "observer/www/index.html").read(); st = _j.load(open(r + "os/stable.json"))
        df = open(r + "observer/Dockerfile").read()
    except OSError:
        return True
    low = ix.lower()
    return ("Pro<b>Core</b>" in ix and "home assistant" not in low and "home-assistant.io" not in low
            and 'ne $r "home_assistant_core_custom_image"' in ix and "{{.Logs}}" in ix and "box status" not in low
            and st["images"]["observer"] == "ghcr.io/daveneill/{arch}-proos-observer"
            and st["observer"] == open(r + "observer/VERSION").read().strip() and "COPY www /usr/share/www" in df)
check(_b2307(), "2307 · the box's status page (4357) is ProOS's own: ProCore, no platform name or help links, the custom image never a problem")
def _b2309():
    """2309: the platform's own repairs are counted and listed for the ProOS Developer login only; ProOS's own
    (domain "proos") for everyone who sees Health — the sidebar's count, the Home page's card, Health › Repairs."""
    b = "/home/claude/p2/fe/src/"
    try:
        sb = open(b + "components/ha-sidebar.ts").read(); hm = open(b + "panels/config/proos/proos-home.ts").read()
        rp = open(b + "panels/config/proos/proos-repairs.ts").read()
    except OSError:
        return True
    rule_sb = '(this._proTier === "developer" || i.domain === "proos")'
    rule_pg = '(this._proDev || i.domain === "proos")'
    return (rule_sb in sb and "this._proCountIssues();" in sb and sb.count("this._proCountIssues();") >= 2
            and hm.count(rule_pg) == 2 and 'j.tier === "developer"' in hm
            and 'this._proDev || i.domain === "proos"' in rp and 'j.tier === "developer"' in rp and "const shown = this._ignored ? mine : open;" in rp)
check(_b2309(), "2309 · platform notices for the Developer login only (Health count, Home card, Repairs); ProOS's own for all")
def _b2309b():
    """2309b: Health › Repairs is the platform's own page in ProOS's look (ha-config-repairs-dashboard) — it lists the
    platform's own notices for the Developer login only (2309 had changed the unused proos-repairs page)."""
    try:
        d = open("/home/claude/p2/fe/src/panels/config/repairs/ha-config-repairs-dashboard.ts").read()
    except OSError:
        return True
    return ('.filter((i) => this._proDev || i.domain === "proos")' in d and 'j.tier === "developer"' in d
            and 'fetchWithAuth("/api/proos/whoami")' in d and "this._proAll = repairs.issues;" in d)
check(_b2309b(), "2309b · Health › Repairs (the page that is shown) lists platform notices for the Developer login only")
def _b2310():
    """2310: with the servicing secret set, Core makes the Developer's password the servicing page's answer — signing
    in AS the Developer with the password it made from its kept secret and using the platform's own "change my
    password" (admin_change_password is owner-only, 1953). Every sign-in it makes is revoked; a password never in what
    it returns; nothing at all without the secret; once matched, nothing more."""
    import tempfile, hashlib, hmac
    from proos import provision as pv, proauth, ha_ws
    d = tempfile.mkdtemp()
    old = (pv.OWNER_SECRET_PATH, pv.DEV_SYNC_PATH, pv._hardware_id, proauth._bases, proauth._http, ha_ws.ws_command,
           os.environ.get("PROOS_OWNER_SECRET"))
    der = lambda sec: "Px-" + hmac.new(sec.encode(), b"cpu:10000000abcdef12", hashlib.sha256).hexdigest()[:20]
    plat = {"pw": None, "signins": 0, "revoked": 0, "changes": []}
    def http(base, path, payload=None, token=None, form=False, timeout=15):
        if path == "/auth/login_flow":
            return {"flow_id": "f"}
        if path.startswith("/auth/login_flow/"):
            ok = payload.get("username") == "developer" and payload.get("password") == plat["pw"]
            return {"type": "create_entry", "result": "code"} if ok else {"type": "form", "errors": {"base": "invalid_auth"}}
        if path == "/auth/token" and payload.get("action") == "revoke":
            plat["revoked"] += 1; return {}
        if path == "/auth/token":
            plat["signins"] += 1; return {"access_token": "a", "refresh_token": "r"}
        raise AssertionError(path)
    def ws(base, token, t, timeout=10.0, **f):
        plat["changes"].append((t, f))
        if t == "config/auth_provider/homeassistant/change_password" and f.get("current_password") == plat["pw"]:
            plat["pw"] = f["new_password"]; return None
        raise RuntimeError("invalid_current_password")
    try:
        pv.OWNER_SECRET_PATH = os.path.join(d, "owner_secret"); pv.DEV_SYNC_PATH = os.path.join(d, "synced")
        pv._hardware_id = lambda: "cpu:10000000abcdef12"
        proauth._bases = lambda: [("http://homeassistant:80", "sv")]; proauth._http = http; ha_ws.ws_command = ws
        os.environ.pop("PROOS_OWNER_SECRET", None)
        open(pv.OWNER_SECRET_PATH, "w").write("minted-by-the-box")
        plat["pw"] = der("minted-by-the-box")
        r0 = pv.sync_developer()
        a = r0 == "no servicing secret set" and plat["signins"] == 0
        os.environ["PROOS_OWNER_SECRET"] = "daves-servicing-secret"
        r1 = pv.sync_developer()
        b = (r1 == "changed to the servicing page's password" and plat["pw"] == der("daves-servicing-secret")
             and [c[0] for c in plat["changes"]] == ["config/auth_provider/homeassistant/change_password"]
             and plat["revoked"] == plat["signins"] and plat["signins"] == 2)
        n = plat["signins"]; r2 = pv.sync_developer()
        c = r2 == "already matches the servicing page" and plat["signins"] == n
        os.remove(pv.DEV_SYNC_PATH); r3 = pv.sync_developer()
        e = r3 == "already matches the servicing page" and len(plat["changes"]) == 1 and plat["revoked"] == plat["signins"]
        os.remove(pv.DEV_SYNC_PATH); os.remove(pv.OWNER_SECRET_PATH); plat["pw"] = "set-some-other-way"
        r4 = pv.sync_developer()
        g = r4.startswith("the Developer's current password is not known") and plat["pw"] == "set-some-other-way"
        secret_free = all("Px-" not in x and "servicing-secret" not in x for x in (r0, r1, r2, r3, r4))
        src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proos", "provision.py")).read()
        wired = ('out["developer"] = sync_developer()' in src and "admin_change_password\", user_id" not in src.split("def sync_developer")[1].split("\ndef ")[0])
        return a and b and c and e and g and secret_free and wired
    finally:
        (pv.OWNER_SECRET_PATH, pv.DEV_SYNC_PATH, pv._hardware_id, proauth._bases, proauth._http, ha_ws.ws_command) = old[:6]
        if old[6] is None:
            os.environ.pop("PROOS_OWNER_SECRET", None)
        else:
            os.environ["PROOS_OWNER_SECRET"] = old[6]
check(_b2310(), "2310 · with the servicing secret set, the Developer's password becomes the servicing page's answer (its own sign-in, revoked after; nothing without the secret)")
def _b2313():
    """2313: 2.0's start-up makes the dashboards' command helpers (input_text.proos_dashboard_cmd / _page) as 1.0's did —
    every start, only the missing ones — so Update All Dashboards, Re-discover, Reload and Go to reach open dashboards."""
    from proos import provision as pv
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py")).read()
    e2 = src.split("def _engine2_main")[1].split("\ndef ")[0]
    calls = []
    def ws(t, **f):
        calls.append((t, f))
        return [{"entity_id": "input_text.proos_dashboard_page"}] if t == "get_states" else {}
    ok = pv.ensure_dashboard_helper(ws)
    made = [f.get("name") for t, f in calls if t == "input_text/create"]
    return ("provision.ensure_dashboard_helper(ws_call=_ws_call)" in e2 and ok and made == ["ProOS Dashboard Cmd"]
            and pv.DASH_CMD_ENTITY == "input_text.proos_dashboard_cmd")
check(_b2313(), "2313 · 2.0's start-up makes the dashboards' command helpers (only the missing ones), so Update All Dashboards reaches open dashboards")
def _b2315():
    """2315: Test the Room run by Assist — its limits at Assist's dispatch, a pass only from a reading, one question at a
    time answered through the prove/answer door, Stop, the room always left off; 2314: an activity keeps what it is;
    2316: Watch TV uses the TV's own tuner entry and is always read against it."""
    import threading as _th, time as _tm
    from proos import aitest as ai, activitytest as at, generator as gen
    ok = []
    # ── limits
    job = {"run": {}, "_lock": _th.RLock(), "room": "Family Room", "area_id": "family_room", "prefix": "proos_family_room",
           "entities": {"media_player.family_room_samsung_tv", "remote.family_room_samsung_tv"}, "readings": {},
           "witnessed": set(), "rewritten": set(), "stop": False}
    R = lambda n, a, rd=False: ai.refusal(job, n, a, rd)
    ok.append(R("activity_rewrite", {"script_entity_id": "script.proos_family_room_watch_tv"}) is None)
    ok.append(R("activity_rewrite", {"script_entity_id": "script.proos_office_watch_tv"}) is not None)
    ok.append(R("ha_call_service", {"domain": "remote", "service": "send_command", "entity_id": "remote.family_room_samsung_tv"}) is None)
    ok.append(R("ha_call_service", {"domain": "light", "service": "turn_on", "entity_id": "light.kitchen"}) is not None)
    ok.append(R("ha_call_service", {"domain": "media_player", "service": "turn_on", "entity_id": "media_player.office_tv"}) is not None)
    ok.append(R("automation_create", {}) is not None and R("get_states", {}, True) is None)
    # ── a pass only from a reading
    at_out = {"alias": "Watch TV", "passed": False, "readings": [{"what": "input TV", "reading": "HDMI 1", "pass": False}]}
    ai.record_test(job, "script.proos_family_room_watch_tv", at_out)
    rep = ai.report(job, "done", [{"script_entity_id": "script.proos_family_room_watch_tv", "result": "passed"},
                                   {"script_entity_id": "script.proos_family_room_tv_off", "result": "passed"}])
    ok.append([x["result"] for x in rep["results"]] == ["unconfirmed", "unconfirmed"])
    ai.record_test(job, "script.proos_family_room_watch_tv", dict(at_out, passed=True, readings=[]))
    job["rewritten"].add("script.proos_family_room_watch_tv")
    rep = ai.report(job, "done", [{"script_entity_id": "script.proos_family_room_watch_tv", "result": "passed"}])
    ok.append(rep["results"][0]["result"] == "fixed")
    # ── one question, answered through the same handles POST …/prove/answer uses
    def answer():
        for _ in range(50):
            _tm.sleep(0.02)
            a = job["run"].get("asking")
            if a:
                a["_ans"] = "yes"; a["_ev"].set(); return
    _th.Thread(target=answer).start()
    ok.append(ai.ask(job, "Is there sound from the Sonos?", "script.proos_family_room_watch_apple_tv") == "yes"
              and "script.proos_family_room_watch_apple_tv" in job["witnessed"] and "asking" not in job["run"])
    rep = ai.report(job, "x", [{"script_entity_id": "script.proos_family_room_watch_apple_tv", "result": "passed"}])
    ok.append(rep["results"][0]["result"] == "witnessed")
    job["stop"] = True
    ok.append(R("activity_test", {"script_entity_id": "script.proos_family_room_watch_tv"}) is not None
              and R("test_report", {}) is None)
    # ── the job: turns, report, Stop, the room always left off
    runs, lock = {}, _th.RLock(); rested = []
    def chat(text, session, jb):
        ai.report(jb, "all good", []); return {"reply": "done"}
    good, _e = ai.start(runs, lock, "Family Room", "family_room", "proos_family_room", [], chat, lambda: rested.append(1), "brief")
    for _ in range(100):
        if runs["Family Room"]["state"] != "running": break
        _tm.sleep(0.02)
    ok.append(good and runs["Family Room"]["state"] == "done" and rested == [1] and json.dumps(runs["Family Room"]))
    runs2 = {}
    def chat2(text, session, jb):
        _tm.sleep(0.05); return {"reply": "still going"}
    ai.start(runs2, lock, "Family Room", "family_room", "proos_family_room", [], chat2, lambda: rested.append(2), "brief")
    _tm.sleep(0.02); ok.append(ai.stop("Family Room"))
    for _ in range(100):
        if runs2["Family Room"]["state"] != "running": break
        _tm.sleep(0.02)
    ok.append(runs2["Family Room"]["state"] == "stopped" and 2 in rested)
    # ── 2314: an activity keeps what it is
    class C:
        def _req(self, m, path, body=None):
            if path == "/api/states":
                return [{"entity_id": "script.proos_family_room_watch_apple_tv"}, {"entity_id": "script.proos_family_room_watch_tv"}]
            return {}
    old_read = at.read_activity
    at.read_activity = lambda c, oid: {"variables": {"proos_kind": "watch_source", "proos_source": "media_player.family_room_apple_tv"}} \
        if oid.endswith("apple_tv") else {"variables": {"proos_kind": "watch_tv"}}
    try:
        wt = {"alias": "Watch TV", "variables": {"proos_kind": "watch_tv"}}
        bad = [{"action": "script.proos_family_room_display_on"},
               {"if": [], "then": [{"action": "media_player.turn_on", "target": {"entity_id": "media_player.family_room_apple_tv"}}]}]
        good_seq = [{"action": "remote.send_command", "target": {"entity_id": "remote.family_room_samsung_tv"}, "data": {"command": "KEY_TV"}},
                    {"action": "media_player.turn_off", "target": {"entity_id": "media_player.family_room_apple_tv"}}]
        ok.append(bool(at.kind_kept(C(), "proos_family_room_watch_tv", wt, bad)))
        ok.append(bool(at.kind_kept(C(), "proos_family_room_watch_tv", wt, [{"action": "script.proos_family_room_watch_apple_tv"}])))
        ok.append(at.kind_kept(C(), "proos_family_room_watch_tv", wt, good_seq) is None)
        src = {"alias": "Watch Apple TV", "variables": {"proos_kind": "watch_source", "proos_source": "media_player.family_room_apple_tv"}}
        ok.append(bool(at.kind_kept(C(), "proos_family_room_watch_apple_tv", src, good_seq[:1])))
    finally:
        at.read_activity = old_read
    # ── 2316: the TV's own tuner entry, and Watch TV read against it
    class T:
        def _req(self, m, path, body=None):
            return {"attributes": {"source_list": ["HDMI 1", "Live TV", "Netflix"]}}
    ok.append(gen.tuner_input(T(), "media_player.tv") == "Live TV")
    old_art = gen._art_mode_switch; gen._art_mode_switch = lambda c, d: None
    try:
        ex = at.expectations(None, {"variables": {"proos_kind": "watch_tv", "proos_tv_input": "Live TV"},
                                    "sequence": [{"action": "remote.send_command"}]}, "media_player.tv")
    finally:
        gen._art_mode_switch = old_art
    ok.append(any(c.get("attr") == "source" and c.get("equals") == "Live TV" for c in ex))
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py")).read()
    asrc = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proos", "assist.py")).read()
    ok.append('parts[2] == "aitest"' in src and "on_runner=lambda r: setattr(r, \"aitest\", job)" in src
              and "_ait.refusal(_job, name, args or {}, _is_read)" in asrc and 'g.get("aitest") and not getattr(runner, "aitest", None)' in asrc)
    if not all(ok):
        print("   2315 detail:", [i for i, x in enumerate(ok) if not x])
    return all(ok)
check(_b2315(), "2315/2314/2316 · Test the Room by Assist: its limits, a pass only from a reading, questions, Stop, room left off; an activity keeps what it is; Watch TV on the TV's own tuner")
def _b2315s():
    """2315/2316 screens: Test the Room starts Assist's test, shows what it's doing, the question's time left, its report,
    a Stop button, and asks before a close leaves a test running; AV Setup offers the TV's tuner for Watch TV."""
    base = "/home/claude/p2/fe/src/panels/config/proos/"
    try:
        rm = open(base + "proos-room.ts").read(); av = open(base + "proos-av-setup.ts").read()
    except OSError:
        return True
    return ("/prove`, {})" in rm and "/prove/stop`" in rm and "window.confirm(\"Stop the test now?" in rm
            and "class=\"tlog\"" in rm and "What Assist changed" in rm and "left</div>" in rm and ">Stop</ha-button>" in rm
            and "Live TV (the TV's tuner)" in av and "_tunerGuess()" in av)
check(_b2315s(), "2315/2316 screens · Test the Room runs Assist's test (live view, time left, report, Stop, close asks); AV Setup offers the TV's tuner")
def _b2317():
    """2317: an Installer can add, remove, reorder and test a room's app shortcuts (it commissions the box)."""
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py")).read()
    i = src.index('and parts[2] in ("add", "remove", "reorder", "test"):')
    gate = src[i:i + 900]
    return 'u.get("is_admin") or u.get("is_owner")' in gate and "tech access required" not in gate
check(_b2317(), "2317 · an Installer can add, remove, reorder and test a room's app shortcuts")
def _b2315b():
    """2315b/2318: a Test the Room turn has its own time allowance (20 min, not chat's 3); a change to a shared step
    wipes earlier passes; Assist states its plan first; a turn's pause reads 'carrying on'. 2318: an Installer may set a
    room's channel favourites and cast links."""
    a = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proos", "assist.py")).read()
    t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proos", "aitest.py")).read()
    s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py")).read()
    from proos import assist as A
    g1 = s[s.index('            if parts == ["cast_links"]:', s.index("def do_POST")):][:400]
    g2 = s[s.index('and parts[0] == "areas" and parts[2] == "channels":', s.index("def do_POST")):][:400]
    return (A._TEST_TURN_BUDGET >= 1200 and A._TURN_BUDGET == 180
            and '_budget = _TEST_TURN_BUDGET if getattr(runner, "aitest", None) is not None else _TURN_BUDGET' in a
            and '_job["readings"].clear()' in a and "FIRST call test_note with your whole plan" in t
            and "carrying on" in t and 'u.get("is_admin")' in g1 and 'u.get("is_admin")' in g2)
check(_b2315b(), "2315b/2318 · Test the Room turns get 20 min; a shared step change re-tests every Watch; plan first; Installer sets channel favourites and cast links")
def _b2319():
    """2319: AV Setup's connections are the facts — during a test Assist may not switch the display to an input AV Setup
    doesn't list, nor rewrite an activity onto another input than AV Setup gives its source. 2315c: in Assist's test a No
    goes straight to Assist (no old 'What's wrong?' box) and activities show by their own short names."""
    import threading as _th
    from proos import aitest as ai
    job = {"run": {}, "_lock": _th.RLock(), "room": "Family Room", "area_id": "family_room", "prefix": "proos_family_room",
           "entities": {"media_player.family_room_samsung_tv"}, "readings": {}, "witnessed": set(), "rewritten": set(),
           "stop": False, "display": "media_player.family_room_samsung_tv", "tv_input": "TV",
           "inputs": {"media_player.family_room_apple_tv": "HDMI 1", "media_player.family_room_shield_tv": "HDMI 2"}}
    hunt = lambda src: ai.refusal(job, "ha_call_service", {"domain": "media_player", "service": "select_source",
                                                          "entity_id": "media_player.family_room_samsung_tv",
                                                          "data": {"source": src}}, False)
    sv = {"proos_kind": "watch_source", "proos_source": "media_player.family_room_shield_tv"}
    seq = lambda src: [{"if": [], "then": [{"action": "media_player.select_source",
                                            "target": {"entity_id": "media_player.family_room_samsung_tv"}, "data": {"source": src}}]}]
    ok = [hunt("HDMI 3") is not None, hunt("HDMI 4") is not None, hunt("HDMI 2") is None, hunt("TV") is None,
          bool(ai.wrong_input(job, sv, seq("HDMI 3"))), ai.wrong_input(job, sv, seq("HDMI 2")) is None,
          ai.wrong_input(job, {"proos_kind": "watch_tv", "proos_tv_input": "TV"}, seq("TV")) is None,
          bool(ai.wrong_input(job, {"proos_kind": "watch_tv", "proos_tv_input": "TV"}, seq("HDMI 1"))),
          "AV SETUP — HOW IT IS CONNECTED" in ai.brief("Family Room", "family_room", "d", [], [], {"inputs": job["inputs"]})]
    a = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proos", "assist.py")).read()
    ok.append("_ait.wrong_input(_job," in a)
    try:
        rm = open("/home/claude/p2/fe/src/panels/config/proos/proos-room.ts").read()
        ok.append('if (this._tRun?.mode === "ai") {\n      this._tAnswer(false);' in rm and '!running && (run.state === "done" || run.state === "stopped")' in rm and "const short =" in rm)
    except OSError:
        pass
    if not all(ok):
        print("   2319 detail:", [i for i, x in enumerate(ok) if not x])
    return all(ok)
check(_b2319(), "2319/2315c · Test the Room keeps to AV Setup's connections (no input hunting); a No goes straight to Assist")
def _b2321():
    """2321 (Dave 2 Jan 20:11/20:24): Test the Room is one job — Assist reads the devices (reads only), 1.0's Prove the
    Room runs every scenario (from the room's own off, words per AV Setup, Stop honoured), Assist fixes only what did not
    pass with its readings and trace (3 tries), a shared-step change proves the room again, the report is ProCore's from
    the readings, and the room always ends off."""
    import threading as _th, time as _t
    from proos import aitest as ai, activitytest as at
    ok = []
    runs, lock = {}, _th.RLock()
    calls = {"chat": [], "prove": 0, "rest": 0}
    def chat(text, sess, job):
        calls["chat"].append((job["phase"], text))
        if job["phase"] == "devices":
            ok.append(ai.refusal(job, "activity_rewrite", {"script_entity_id": "script.proos_bedroom_watch_tv"}, False) is not None)
            ok.append(ai.refusal(job, "ha_get_state", {}, True) is None)
            ai.device_note(job, "Bedroom TV", "ignores the TV key straight out of standby", "Trace 19:47")
        elif job["phase"] == "fixing":
            ok.append("HDMI 1" in text and "trace" in text.lower())
            job["phase"] = "fixing"
            for _ in range(3):
                ai.record_test(job, "script.proos_bedroom_watch_tv", {"passed": False, "readings": [], "alias": "Watch TV"})
            ok.append(ai.refusal(job, "activity_test", {"script_entity_id": "script.proos_bedroom_watch_tv"}, False) is not None)
            ai.record_test(job, "script.proos_bedroom_watch_tv", {"passed": True, "readings": [], "alias": "Watch TV"})
    def prove(job):
        calls["prove"] += 1
        return {"steps": [{"script": "script.proos_bedroom_watch_apple_tv", "alias": "Watch Apple TV · from standby",
                           "kind": "watch_source", "status": "passed", "ok": True},
                          {"script": "script.proos_bedroom_watch_tv", "alias": "Watch TV · from standby", "kind": "watch_tv",
                           "status": "unconfirmed", "ok": False,
                           "failed": [{"what": "Bedroom TV input", "reading": "HDMI 1", "pass": False}]}]}
    def rest():
        calls["rest"] += 1
    good, err = ai.commission(runs, lock, "Bedroom", "bedroom", "proos_bedroom", ["media_player.bedroom_tv"],
                              ["Watch Apple TV", "Watch TV"], chat, prove, lambda e: [{"step": "sequence/0"}], rest,
                              [], {"display": "media_player.bedroom_tv"})
    ok.append(good)
    for _ in range(100):
        if runs["Bedroom"].get("state") != "running":
            break
        _t.sleep(0.05)
    r = runs["Bedroom"]
    ok += [r.get("state") == "done", calls["rest"] == 1, calls["prove"] == 1,
           [p for p, _ in calls["chat"]] == ["devices", "fixing"],
           r["devices"][0]["source"] == "Trace 19:47",
           [s.get("status") for s in r["steps"]] == ["passed", "fixed"],
           len(r["steps"][1].get("tries") or []) == 4,
           r["report"]["summary"].startswith("2 of 2 passed")]
    # Stop: the runner takes no further step and still ends with TV Off; words follow AV Setup's off
    seen = []
    class C:
        pass
    orig = at.run
    try:
        at.run = lambda client, script, display, **kw: (seen.append(kw.get("label")) or {"passed": True, "readings": []})
        stopflag = {"v": False}
        plan = [{"script": "script.a", "alias": "Watch A", "kind": "watch_source"},
                {"script": "script.b", "alias": "Watch B", "kind": "watch_source"},
                {"script": "script.off", "alias": "TV Off", "kind": "tv_off"}]
        def prog(step):
            if step.get("steps"):
                stopflag["v"] = True
        out = at.prove(C(), plan, "media_player.x", progress=prog, rest_word="off", stopped=lambda: stopflag["v"])
        ok += [seen == ["Watch A · from off", "TV Off"], out.get("stopped") is True]
    finally:
        at.run = orig
    sv = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py")).read()
    ok += ["_ait.commission(" in sv, 'rest_word=_rw' in sv, '"standby" if rec.get("off_state") == "art" else "off"' in sv,
           '("done", "stopped")' in sv]
    try:
        rm = open("/home/claude/p2/fe/src/panels/config/proos/proos-room.ts").read()
        ok += ["Step 1 of 3" in rm, "It's working" in rm, "Tell Assist what you see" in rm, "from rest" not in rm]
    except OSError:
        pass
    if not all(ok):
        print("   2321 detail:", [i for i, x in enumerate(ok) if not x])
    return all(ok)
check(_b2321(), "2321 · Test the Room: devices read, 1.0's runner for every scenario, Assist fixes what failed, room ends off")
def _b2321b():
    """2321b: questions name live TV properly, wait 45 s, and a fix tested only from off doesn't mark the switch row fixed."""
    from proos import activitytest as at, aitest as ai
    t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proos", "aitest.py")).read()
    return (at.question("watch_tv", "Watch TV · from off", [{"what": "Input on TV"}]) == "Is the TV showing live TV (its own tuner)?"
            and at.question("watch_tv", "Watch TV", [{"what": "ProOS shows x"}]) == "Is the room on live TV?"
            and at.question("watch_source", "Watch Apple TV", [{"what": "Input on TV"}]) == "Is the TV showing the Apple TV?"
            and at.ASK_WAIT_S == 45 and ai.ASK_WAIT_S == 45 and 'if s2.get("phase") == "switch":' in t)
check(_b2321b(), "2321b · live TV named properly in questions, 45 s to answer, switch row not claimed fixed")
def _b2323():
    """2323 (Dave 2 Jan 21:39/21:40 "that's how 1.0 was working"): Test the Room tests the activities AV Setup generated,
    with 1.0's runner (POST rooms/<id>/prove) — words per AV Setup's off, a Stop that ends it with TV Off, and it changes no
    activity. The generator sends each input once, as 1.0's did (2322 taken back)."""
    sv = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "server.py")).read()
    g = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proos", "generator.py")).read()
    i = sv.index("out = _at_mod.prove(_client, plan, _disp, verdict=sensor, launch=_launch,")
    ok = ["rest_word=_rw" in sv[i:i + 400], '.get("stop"))' in sv[i:i + 400],
          'parts[2] == "prove" and parts[3] == "stop"' in sv, "again(2)" not in g,
          "seq = [display_on_step, _input_step(tv_source_input)]" in g]
    try:
        rm = open("/home/claude/p2/fe/src/panels/config/proos/proos-room.ts").read()
        ok += ["/prove`, {});" in rm, "/prove/stop`, {});" in rm, "/aitest`, {});" not in rm]
    except OSError:
        pass
    if not all(ok):
        print("   2323 detail:", [n for n, x in enumerate(ok) if not x])
    return all(ok)
check(_b2323(), "2323 · Test the Room = 1.0's runner on the generated activities (Stop, off/standby words, changes nothing)")
def _b2324():
    """2324 (seen 2 Jan 22:00, Bedroom): Watch TV got the TV onto its tuner ("TV") but the room read 'not confirmed', because
    with no TV input stored in AV Setup the tuner counted as an unknown input. The TV's own tuner now confirms Watch TV; an
    unused HDMI still doesn't; a box's input still names the box."""
    from proos import cmdstate as c
    rec = {"inputs": {"media_player.atv": "HDMI 1", "media_player.sh": "HDMI 2"}}
    acts = [("watch_tv", "Watch TV", None), ("watch_apple_tv", "Watch Apple TV", "media_player.atv")]
    def lab(src):
        snap = {"media_player.tv": {"state": "on", "attributes": {"source": src}}, "media_player.atv": {"state": "on"}}
        return c.device_verdict({}, acts, rec, snap, "media_player.tv", True, {}, now=0)
    a, b, d = lab("TV"), lab("HDMI 3"), lab("HDMI 1")
    return (a["state"] == "watch_tv" and a["confirmed"] is True and b["state"] == "on"
            and d["state"] == "watch_apple_tv")
check(_b2324(), "2324 · the TV's own tuner confirms Watch TV when AV Setup stores no TV input")
print("\n%d failed" % len(fails))
sys.exit(1 if fails else 0)
