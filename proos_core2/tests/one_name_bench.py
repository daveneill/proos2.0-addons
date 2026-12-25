"""A device has ONE name — the room page, the device page and the platform read the same word.
Run: python3 core/tests/one_name_bench.py

5 Sep 2026, register 330 (the same evening, from Dave's screenshots on
1.0.538): the WiZ strip's LIGHT was renamed "LED Strip - Window" but the
DEVICE under Systems › Integrations still read "WiZ RGBW Tunable 3B2792",
and the room page showed both joined. Read from the box: the bulb carries
five entities — its light, a Power sensor (no category), a Signal
strength sensor and Connection flag (diagnostic) and an effect-speed
number (config). The 328 rule counted the power sensor as a second
"primary" entity, so the device was never renamed. Now the rule counts
CONTROL entities only (IDENTITY_DOMAINS — what a device IS; readings and
settings describe it) and heal_names() converges a split on every room
read, so Dave's existing rename comes together without retyping.

5 Sep 2026, register 331. Dave: "It should just act like native HA — if the
device name is changed it updates everywhere it would in HA." So the
DEVICE carries the name, the platform's way: renaming the thing on the
room page renames its device; an entity that follows its device
(has_entity_name) is never given a name of its own — an override is
exactly what would stop the device's name reaching it — so any override
is CLEARED and the platform derives the friendly name; an entity that
cannot follow (an older integration) is named directly. Several-control
devices name only the entity you named, as the platform's entity
settings would.

5 Sep 2026 (register 328). Dave: "I just changed the names of the lights in
the room page and it does not change the actual name this needs to be the
same and editable from both places." The room page kept a private
"assistant name" in the room-devices overlay (/data/room_devices.json) that
nothing else read; the device page under Systems › Integrations wrote the
device registry; the entity page wrote the entity registry. Three names.

What is pinned, with a fake platform that records every registry write:
  1. rename(): the entity's registry name is written; when the device has
     exactly ONE primary entity (a bulb, a plug, a blind) the device's user
     name is written too — when it has several (an AVR), only the entity
  2. rename_device(): the same rule from the device side
  3. an empty name clears both; an unknown entity is refused; a platform
     refusal is reported, never swallowed
  4. set_devices() no longer stores a name — a `name` update goes to the
     registry through rename(); without a platform it is an error, not a
     silent keep; role / exclude still land in the overlay
  5. discover() speaks the registry's name, never an overlay name; a name a
     previous version left in the overlay is moved into the registry on the
     first read and dropped
  6. the server: POST /areas/<a>/devices passes the platform to set_devices
     and relays a refusal; POST /rename exists, installer-gated, entity or
     device; Pro's two save paths call /rename and no longer write
     name / name_by_user to the registry themselves
"""
import os
import sys
import json
import tempfile

HERE = os.path.dirname(__file__)
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
_TMP = tempfile.mkdtemp()
os.environ["PROOS_DATA_DIR"] = _TMP
from proos import roomdevices as rd  # noqa: E402

SRV = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
LH = open(os.path.join(ROOT, "proos", "live_ha.py"), encoding="utf-8").read()
PRO = open(os.path.join(ROOT, "..", "deploy", "pro.html"), encoding="utf-8").read()
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Platform:
    """Two devices: a bulb — as the box really holds it: one light PLUS a
    power sensor (no category), a signal sensor + connection flag
    (diagnostic) and an effect-speed number (config) — and an AVR (a
    media_player + a zone switch + a diagnostic sensor). Records every
    registry write."""
    def __init__(self, refuse=False):
        self.writes = []
        self.refuse = refuse
        self.devs = [{"id": "d_bulb", "name": "WiZ RGBW Tunable", "name_by_user": None, "area_id": "office"},
                     {"id": "d_avr", "name": "Denon AVR", "name_by_user": "Office Amp", "area_id": "office"}]
        self.ents = [{"entity_id": "light.wiz_rgbw", "device_id": "d_bulb", "name": None, "original_name": None,
                      "platform": "wiz", "area_id": None, "entity_category": None, "has_entity_name": True},
                     {"entity_id": "sensor.wiz_rgbw_power", "device_id": "d_bulb", "name": None, "original_name": "Power",
                      "platform": "wiz", "area_id": None, "entity_category": None, "has_entity_name": True},
                     {"entity_id": "sensor.wiz_rgbw_signal", "device_id": "d_bulb", "name": None, "original_name": "Signal strength",
                      "platform": "wiz", "area_id": None, "entity_category": "diagnostic", "has_entity_name": True},
                     {"entity_id": "binary_sensor.wiz_connection", "device_id": "d_bulb", "name": None, "original_name": "Connection",
                      "platform": "wiz", "area_id": None, "entity_category": "diagnostic", "has_entity_name": True},
                     {"entity_id": "number.wiz_rgbw", "device_id": "d_bulb", "name": None, "original_name": None,
                      "platform": "wiz", "area_id": None, "entity_category": "config", "has_entity_name": True},
                     {"entity_id": "media_player.avr", "device_id": "d_avr", "name": None, "original_name": "Denon AVR",
                      "platform": "denonavr", "area_id": None, "entity_category": None, "has_entity_name": False},
                     {"entity_id": "switch.avr_zone2", "device_id": "d_avr", "name": "Zone 2", "original_name": "Zone 2",
                      "platform": "denonavr", "area_id": None, "entity_category": None, "has_entity_name": False},
                     {"entity_id": "sensor.avr_signal", "device_id": "d_avr", "name": None, "original_name": "Signal",
                      "platform": "denonavr", "area_id": None, "entity_category": "diagnostic", "has_entity_name": False}]

    def device_registry(self):
        return [dict(d) for d in self.devs]

    def entity_registry(self):
        return [dict(e) for e in self.ents]

    def set_entity_name(self, eid, name):
        if self.refuse:
            raise RuntimeError("registry says no")
        self.writes.append(("entity", eid, name))
        for e in self.ents:
            if e["entity_id"] == eid:
                e["name"] = name

    def set_device_name(self, did, name):
        if self.refuse:
            raise RuntimeError("registry says no")
        self.writes.append(("device", did, name))
        for d in self.devs:
            if d["id"] == did:
                d["name_by_user"] = name

    def snapshot(self, eids):
        return {e: {"state": "on", "attributes": {"friendly_name": e}} for e in eids}


# 1. rename — one primary entity: entity AND device; several: entity only
p = Platform()
r = rd.rename(p, "light.wiz_rgbw", "  Office Desk Lamp ")
check("renaming the light on the room page renames its DEVICE — the bulb is one control (its power/signal readings describe it, they are not it)",
      ("device", "d_bulb", "Office Desk Lamp") in p.writes)
check("  …and the light, which follows its device, is given NO name of its own (the platform derives it — native)",
      [w for w in p.writes if w[0] == "entity"], [])
check("  …and says so", r.get("ok") and r.get("device_renamed") and r.get("device_id") == "d_bulb" and r.get("entity") == "follows", True)
check("  …the name is trimmed", r.get("name"), "Office Desk Lamp")
p = Platform(); p.ents[0]["name"] = "Old Override"
rd.rename(p, "light.wiz_rgbw", "Office Desk Lamp")
check("  …an override the light already carried is CLEARED so the device's name reaches it",
      p.writes, [("device", "d_bulb", "Office Desk Lamp"), ("entity", "light.wiz_rgbw", None)])
p = Platform(); p.ents[0]["has_entity_name"] = False
rd.rename(p, "light.wiz_rgbw", "Office Desk Lamp")
check("  …a light that CANNOT follow its device (older integration) is named directly as well",
      p.writes, [("device", "d_bulb", "Office Desk Lamp"), ("entity", "light.wiz_rgbw", "Office Desk Lamp")])
p = Platform()
r = rd.rename(p, "switch.avr_zone2", "Patio Zone")
check("an AVR's zone switch renamed: the entity only — the AVR is several things",
      p.writes, [("entity", "switch.avr_zone2", "Patio Zone")])
check("  …device_renamed is False", r.get("device_renamed"), False)
p = Platform()
rd.rename(p, "media_player.avr", "Office Amp")
check("  …a diagnostic entity does not count toward 'several' but the switch does — still entity only",
      [w[0] for w in p.writes], ["entity"])
p = Platform(); p.ents = [e for e in p.ents if e.get("device_id") != "d_bulb"] + [
    {"entity_id": "light.orphan", "device_id": None, "name": None, "original_name": "Orphan", "platform": "x", "area_id": "office", "entity_category": None, "has_entity_name": False}]
rd.rename(p, "light.orphan", "Hall Light")
check("an entity with no device is simply named", p.writes, [("entity", "light.orphan", "Hall Light")])

# 2. rename_device — same rule from the device side
p = Platform()
r = rd.rename_device(p, "d_bulb", "Reading Lamp")
check("rename_device writes the device's user name", ("device", "d_bulb", "Reading Lamp") in p.writes)
check("  …and writes NOTHING to the light — it follows its device natively", [w for w in p.writes if w[0] == "entity"], [])
check("  …naming which follows", (r.get("entity_renamed"), r.get("entity")), ("light.wiz_rgbw", "follows"))
p = Platform(); p.ents[0]["name"] = "Stuck Override"
rd.rename_device(p, "d_bulb", "Reading Lamp")
check("  …an override on the light is cleared so the device's name reaches it — 'updates everywhere it would'",
      p.writes, [("device", "d_bulb", "Reading Lamp"), ("entity", "light.wiz_rgbw", None)])
p = Platform(); p.ents[0]["has_entity_name"] = False
rd.rename_device(p, "d_bulb", "Reading Lamp")
check("  …a light that cannot follow is named directly", p.writes, [("device", "d_bulb", "Reading Lamp"), ("entity", "light.wiz_rgbw", "Reading Lamp")])
p = Platform()
r = rd.rename_device(p, "d_avr", "Big Amp")
check("renaming the AVR renames the device only — its entities keep their own names", p.writes, [("device", "d_avr", "Big Amp")])
check("  …entity_renamed is None", r.get("entity_renamed"), None)

# 3. clearing, unknown, refusal
p = Platform()
r = rd.rename(p, "light.wiz_rgbw", "   ")
check("an empty name clears the device's user name (it falls back to its paired name; the light follows)",
      p.writes, [("device", "d_bulb", None)])
check("an unknown entity is refused", "error" in rd.rename(Platform(), "light.nope", "X"))
check("a blank entity_id is refused", "error" in rd.rename(Platform(), "", "X"))
r = rd.rename(Platform(refuse=True), "light.wiz_rgbw", "X")
check("a platform refusal is reported, not swallowed", "refused" in (r.get("error") or ""))
r = rd.rename_device(Platform(refuse=True), "d_bulb", "X")
check("  …from the device side too", "refused" in (r.get("error") or ""))

# 4. set_devices — a name is not an overlay field
p = Platform()
res = rd.set_devices("office", [{"entity_id": "light.wiz_rgbw", "name": "Desk Lamp", "role": "main"}], client=p)
ov = rd.area_overlay("office").get("light.wiz_rgbw") or {}
check("set_devices with a name: the role lands in the overlay", ov.get("role"), "main")
check("  …the name does NOT", "name" in ov, False)
check("  …it went to the registry through rename — the DEVICE, the light following",
      p.writes, [("device", "d_bulb", "Desk Lamp")])
check("  …and the result names what was renamed", [x.get("entity_id") for x in res.get("renamed") or []], ["light.wiz_rgbw"])
res = rd.set_devices("office", [{"entity_id": "light.wiz_rgbw", "name": "Desk Lamp"}])
check("without a platform, a name is an error — never silently kept", bool(res.get("errors")))
check("  …and still not stored", "name" in (rd.area_overlay("office").get("light.wiz_rgbw") or {}), False)
res = rd.set_devices("office", [{"entity_id": "light.wiz_rgbw", "name": "X"}], client=Platform(refuse=True))
check("a refused rename is reported in errors", bool(res.get("errors")))
# RE-PINNED 1146 (Dave 1 Nov: "hidden from assist has been missed again … fix properly"): Hidden from Assist is the
# platform's own Expose to Assist — it goes to the platform's expose command, never into ProOS's overlay, and is still
# never a NAME write. Covered in full by assist_visibility_is_the_platforms_bench.
_hid, _orig_sah = [], rd.set_assist_hidden
rd.set_assist_hidden = lambda c, e, h: _hid.append((e, h)) or {"ok": True}
_pw = Platform()
rd.set_devices("office", [{"entity_id": "light.wiz_rgbw", "excluded": True}], client=_pw)
rd.set_assist_hidden = _orig_sah
check("exclude goes to the platform's expose setting, not the overlay, and is no name write",
      (_hid, "excluded" in (rd.area_overlay("office").get("light.wiz_rgbw") or {}), _pw.writes), ([("light.wiz_rgbw", True)], False, []))
check("  …the signature still accepts the old two-argument call", rd.set_devices("office", [{"entity_id": "light.wiz_rgbw", "role": "lamp"}]).get("ok"), True)

# 5. discover speaks the registry's name; an old overlay name migrates once
with open(os.path.join(_TMP, "room_devices.json"), "w") as fh:
    json.dump({"office": {"light.wiz_rgbw": {"name": "Typed On Room Page", "role": "main"},
                          "switch.avr_zone2": {"excluded": True}}}, fh)
p = Platform()
view = rd.discover(p, "office")
names = {d["entity_id"]: d["name"] for d in view["devices"]}
check("an older overlay name is moved into the registry on the first read — onto the device",
      ("device", "d_bulb", "Typed On Room Page") in p.writes and not [w for w in p.writes if w[0] == "entity" and w[2]])
check("  …and the room page now reads that name FROM the registry", names.get("light.wiz_rgbw"), "Typed On Room Page")
ov = rd.area_overlay("office")
check("  …and it is gone from the overlay, the role kept", ("name" in ov.get("light.wiz_rgbw", {}), ov.get("light.wiz_rgbw", {}).get("role")), (False, "main"))
check("  …the exclude on the other row untouched", ov.get("switch.avr_zone2", {}).get("excluded"), True)
p2 = Platform()
rd.discover(p2, "office")
check("  …a second read writes nothing (migrated once)", p2.writes, [])
# a name the platform would not take stays for next time
with open(os.path.join(_TMP, "room_devices.json"), "w") as fh:
    json.dump({"office": {"light.wiz_rgbw": {"name": "Keep Me"}}}, fh)
rd.discover(Platform(refuse=True), "office")
check("  …one the platform refused is kept for next time, not lost", rd.area_overlay("office").get("light.wiz_rgbw", {}).get("name"), "Keep Me")
rd.discover(Platform(), "office")
check("  …and moves when the platform is back", rd.area_overlay("office"), {})
src = open(os.path.join(ROOT, "proos", "roomdevices.py"), encoding="utf-8").read()
disc = src[src.find("def discover("):src.find("def available(")]
check("PIN: discover never reads an overlay name", 'ov.get("name")' in disc, False)

# 5b. heal on read (register 330): a split made before this rule comes together
p = Platform()
p.ents[0]["name"] = "LED Strip - Window"        # the light was renamed; the device never was
healed = rd.heal_names(p, "office")
check("heal_names brings a single-control device to its entity's name — and clears the entity's override so it follows from now on",
      p.writes, [("device", "d_bulb", "LED Strip - Window"), ("entity", "light.wiz_rgbw", None)])
check("  …and says what it healed", [h.get("entity_id") for h in healed], ["light.wiz_rgbw"])
p2 = Platform(); p2.ents[0]["name"] = "LED Strip - Window"; p2.devs[0]["name_by_user"] = "LED Strip - Window"
check("  …already together: nothing written", (rd.heal_names(p2, "office"), p2.writes), ([], []))
p3 = Platform()                                      # the AVR's zone switch renamed — the AVR is several controls
for e in p3.ents:
    if e["entity_id"] == "switch.avr_zone2":
        e["name"] = "Zone Two"
check("  …a several-control device is left alone", (rd.heal_names(p3, "office"), p3.writes), ([], []))
p4 = Platform(); p4.ents[0]["name"] = None; p4.devs[0]["name_by_user"] = "Reading Lamp"
check("  …an entity with NO explicit name is not written (it already follows its device)", p4.writes, [])
p5 = Platform(); p5.ents[0]["name"] = "Lamp"; p5.devs[0]["area_id"] = "den"
check("  …only this room's devices are healed", rd.heal_names(p5, "office"), [])
p6 = Platform(); p6.ents[0]["name"] = "LED Strip - Window"
view = rd.discover(p6, "office")
check("discover heals before it reads — the room page and the device page read one word",
      ("device", "d_bulb", "LED Strip - Window") in p6.writes
      and {d["entity_id"]: d["name"] for d in view["devices"]}.get("light.wiz_rgbw") == "LED Strip - Window")
check("  …and tells Pro what it healed", [h.get("entity_id") for h in view.get("healed") or []], ["light.wiz_rgbw"])
check("  …Pro refreshes its device pages on that word", "if(d&&d.healed&&d.healed.length){ loadSite()" in PRO)
p7 = Platform(); p7.ents[0]["name"] = "Old Lamp"; p7.ents[0]["has_entity_name"] = False
rd.heal_names(p7, "office")
check("  …an entity that cannot follow keeps its own name when healed (the device takes it too)",
      p7.writes, [("device", "d_bulb", "Old Lamp"), ("entity", "light.wiz_rgbw", "Old Lamp")])
check("  …and the row is not 'device — entity' any more", any(" — " in d["name"] for d in view["devices"] if d["entity_id"] == "light.wiz_rgbw"), False)
check("PIN: identity is what you control — sensor/binary_sensor/number are not identity domains",
      all(d not in rd.IDENTITY_DOMAINS for d in ("sensor", "binary_sensor", "number", "select", "button", "event"))
      and all(d in rd.IDENTITY_DOMAINS for d in ("light", "switch", "cover", "climate", "fan", "lock", "media_player")))

# 6. the doors
check("live_ha has set_entity_name and set_device_name (WebSocket registry writes)",
      "def set_entity_name(self, entity_id: str, name):" in LH and "def set_device_name(self, device_id: str, name):" in LH
      and 'name_by_user=((name or "").strip() or None)' in LH)
post = SRV[SRV.find('if len(parts) == 3 and parts[0] == "areas" and parts[2] == "devices":', SRV.find("def do_POST")):]
post = post[:post.find('if parts == ["androidtv", "apps", "copy"]:')]
# (register 338: the updates pass through the installer gate first — `_ups` — the platform is still handed over)
check("POST /areas/<a>/devices hands the platform to set_devices", "_roomdevices.set_devices(parts[1], _ups,\n                                               client=_client)" in post)
check("  …and relays a refused rename as an error, not a 200", '"the platform refused the rename"' in post and "502" in post)
check("POST /rename exists", 'if parts == ["rename"]:' in post)
rn = post[post.find('if parts == ["rename"]:'):]
check("  …installer-gated", '"installer access required"' in rn)
check("  …entity or device, through roomdevices", "_roomdevices.rename(_client, b.get(\"entity_id\"), b.get(\"name\"))" in rn
      and "_roomdevices.rename_device(_client, b.get(\"device_id\"), b.get(\"name\"))" in rn)
# Pro
sr = PRO[PRO.find("async function saveRename(){"):PRO.find("function openRoomFromDevice(){")]
check("Pro's device rename (Systems › Integrations) saves through /rename", "proCoreUrl()+'/rename'" in sr and "device_id:id, name:v" in sr)
check("  …and no longer writes name_by_user itself", "name_by_user" in sr, False)
se = PRO[PRO.find("async function saveEntSettings(){"):PRO.find("// ── device command tester")]
check("Pro's entity page saves the name through /rename", "proCoreUrl()+'/rename'" in se and "entity_id:id, name" in se)
check("  …and the registry write it still does (icon, type, precision) carries no name", "name:name||null" in se, False)
check("  …only when the name changed", "if(name!==((e.name||'')).trim())" in se)
check("the room page tells the truth about what the field is",
      "the device\\u2019s name \\u2014 the same everywhere" in PRO and "what the assistant calls it" not in PRO)
check("  …and relays a rename Core refused by its words", "toast(j&&j.error?j.error:'Save failed')" in PRO)
check("  …and repaints the device pages after a rename", "if(d&&d.renamed&&d.renamed.length){ loadSite()" in PRO)
import re
m = re.search(r"const PROOS_BUILD='(\d+)';", PRO)
check("Pro carries build 2026090508 or later", bool(m) and int(m.group(1)) >= 2026090508)

print()
if FAIL:
    print("FAILED %d: %s" % (len(FAIL), FAIL)); sys.exit(1)
print("%d checks passed" % PASS)
