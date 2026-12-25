"""THE SAVANT PROFILE — written to the Developer's Guide, shipped by Core.
Run: python3 tests/savant_profile_bench.py [old_build_root]

28 Sep 2026, register 631 (Savant Bridge 2, build 3). The profile the Savant
dealer imports is an ordinary IP device profile per Savant's Component Profile
Developer's Guide: the host connects OUT to the device (the ProOS box), frames
with send_postfix / receive_end_condition, parses with status_messages, polls
with execute_on_schedule. It ships inside Core and Pro serves it, so the
profile and the feed can never disagree — and this bench holds them to it:

 1. it is well-formed XML with the header the guide requires, and its name
    obeys Blueprint's <manufacturer>_<model>.xml rule
 2. IP control: tcp/25804 (the feed's port), LF framing both ways, the data
    connector carries the control port (guide Fig 26)
 3. every line the feed SENDS has a status message that parses it
    (HELLO / ACT / DSP / PONG), room-named with append_data_to_state_names
 4. every line the feed READS is what an action SENDS: Ping → PING on a 30 s
    schedule; ReportZone(Zone, Key, Value) → SAV|Zone|Key|Value
 5. nothing from the retired design: no co-processor, no script, no
    third-party service-request listener, no user_zone / prefix, no launcher
 6. it ships in the zip and Core serves it at /savant/profile
"""
from __future__ import annotations

import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", "/tmp/proos_savantprofile_bench")

PASS = 0
FAIL = []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s  wanted %r got %r" % (name, want, got))


PATH = os.path.join(ROOT, "savant", "proos_avbridge.xml")
SRC = open(PATH, encoding="utf-8").read()
root = ET.fromstring(SRC)

# ── 1 · shape and name ────────────────────────────────────────────────────
check("the root is a component with Savant's schema reference",
      root.tag == "component" and "racepoint_component_profile.xsd" in SRC)
man, mod = root.get("manufacturer"), root.get("model")
check("the file name is <manufacturer>_<model>.xml, lower case (Blueprint's placement rule)",
      os.path.basename(PATH) == ("%s_%s.xml" % (man, mod)).lower())
check("it says what it is", "ProOS AV Bridge 2" in (root.get("alias") or ""))

# ── 2 · IP control ───────────────────────────────────────────────────────
from proos import savantfeed  # noqa: E402

ip = root.find("./control_interfaces/ip")
check("IP control on the feed's port, tcp",
      ip is not None and int(ip.get("port")) == savantfeed.PORT and ip.get("protocol") == "tcp")
check("LF framing both ways (send_postfix / receive_end_condition 0A)",
      (ip.findtext("send_postfix"), ip.findtext("receive_end_condition")) == ("0A", "0A"))
ctl = root.find("./media_interfaces/data/combined_media/control")
check("the data connector carries the control port (guide Fig 26)",
      ctl is not None and int(ctl.get("port")) == savantfeed.PORT)
check("one resource so Blueprint places it; no AV paths claimed",
      len(root.findall(".//resource")) == 1 and not root.findall(".//input") and not root.findall(".//output"))

# ── 3 · what the feed sends, the profile parses ──────────────────────────
lc = root.find("./logical_component")
sms = {sm.get("name"): sm for sm in lc.findall("./status_messages/status_message")}
def first_constant(sm):
    c = sm.find("constant")
    return (c.text or "") if c is not None else ""
check("HELLO|proos|<version> → CoreVersion",
      first_constant(sms["Hello"]) == "HELLO|proos|" and sms["Hello"].find(".//update").get("state") == "CoreVersion")
act = sms["Activity"]
check("ACT|<room>|<verdict>: constant, room up to '|', verdict to end",
      first_constant(act) == "ACT|"
      and act.findall("data")[0].get("terminator") == "|"
      and act.findall("data")[1].get("terminator_type") == "end_of_data")
check("…named per room with append_data_to_state_names (the guide's lighting/security construct)",
      act.find("append_data_to_state_names").get("state") == "Room"
      and act.findall("data")[0].find("update").get("state") == "Room")
keys = {m.get("key") for m in act.findall(".//map")}
check("…every verdict the publisher can settle maps IsRoomOn",
      {"off", "", "watch_apple_tv", "watch_shield", "watch_tv", "on", "playing", "paused", "idle"} <= keys)
dsp = sms["Display"]
dmaps = {m.get("key"): {u.get("state"): (u.text or "") for u in m.findall("update")} for m in dsp.findall(".//map")}
check("DSP|<room>|on|off → TVPowerStatus ON/OFF and IsTVOn true/false, per room",
      first_constant(dsp) == "DSP|" and dmaps.get("on") == {"TVPowerStatus": "ON", "IsTVOn": "true"}
      and dmaps.get("off") == {"TVPowerStatus": "OFF", "IsTVOn": "false"}
      and dsp.find("append_data_to_state_names").get("state") == "Room")
pong = sms["Pong"]
check("PONG → BridgeAlive true (whole-line key match)",
      pong.find("data/data_map").get("match_required") == "yes"
      and pong.find("data/data_map/map").get("key") == "PONG"
      and pong.find(".//map/update").get("state") == "BridgeAlive")

# the feed's own line kinds, read from its source, all covered
feed_src = open(os.path.join(ROOT, "proos", "savantfeed.py")).read()
kinds = set(re.findall(r'_set\("([A-Z]+)"', feed_src)) | {"HELLO", "PONG"}
covered = {first_constant(sm).split("|")[0] for sm in sms.values()} | {"PONG"}
check("every line kind the feed emits has a status message (%s)" % sorted(kinds), kinds <= covered)

# ── 4 · what the profile sends, the feed reads ───────────────────────────
acts = {a.get("name"): a for a in lc.findall("./custom_component_actions/action")}
ping = acts["Ping"]
check("Ping sends PING every 30 s (execute_on_schedule — the guide's poll)",
      ping.findtext(".//command_string") == "PING"
      and ping.find("execute_on_schedule").get("period_ms") == "30000")
rz = acts["ReportZone"]
args = [a.get("name") for a in rz.findall("action_argument")]
params = rz.findall(".//parameter_list/parameter")
built = rz.findtext(".//command_string") + "".join(
    ("<%s>" % p.get("action_argument")) if p.get("action_argument") else (p.text or "") for p in params)
check("ReportZone(Zone, Key, Value) builds SAV|<Zone>|<Key>|<Value>",
      args == ["Zone", "Key", "Value"] and built == "SAV|<Zone>|<Key>|<Value>")
check("…which is exactly the line the feed parses",
      'startswith("SAV|")' in feed_src and 'split("|", 3)' in feed_src)
check("every command has the delay the guide requires",
      all(c.find("delay") is not None for c in lc.findall(".//command")))

# ── 5 · nothing from the retired design ──────────────────────────────────
low = SRC.lower()
check("no co-processor, no script, no third-party listener, no launcher",
      not any(w in low for w in ("coprocessor", "env ruby", "cdata", "listen_for_third_party",
                                 "user_zone", "runcliprogram", "hass_ws", "sclibridge")))
check("it never names the platform", "home assistant" not in low and "hass" not in low)

# ── 6 · shipped and served ───────────────────────────────────────────────
zf = open(os.path.join(ROOT, "zipfiles.txt")).read()
check("the profile and its README ship in the zip",
      "savant/proos_avbridge.xml" in zf and "savant/README.md" in zf)
srv = open(os.path.join(ROOT, "server.py")).read()
check("…and the image carries it (register 634: the zip had it, the image did not — Pro said \"not in this build\")",
      "COPY savant /app/savant" in open(os.path.join(ROOT, "Dockerfile")).read())
check("Core serves it at /savant/profile as a download",
      '["savant", "profile"]' in srv and 'filename="proos_avbridge.xml"' in srv)

OLD = sys.argv[1] if len(sys.argv) > 1 else ""
if OLD and os.path.isdir(OLD):
    old_p = os.path.join(OLD, "savant", "proos_avbridge.xml")
    if os.path.exists(old_p):
        old = ET.fromstring(open(old_p).read())
        check("the profile's port and model never move (a placed profile is forever)",
              old.get("model") == mod and old.find("./control_interfaces/ip").get("port") == ip.get("port"))
    else:
        check("the previous build shipped no profile; this one does", True)
else:
    print("SKIPPED  old-build comparison (no root given)")

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
