"""A RECEIVER SEEN TWICE IS ONE BOX WITH TWO JOBS — video on its driver, music on its streaming half (register 912).
Run: python3 core/tests/receiver_music_half_bench.py

Dave, 16 Oct 17:24 / 17:47, the Living Room Marantz: "the Marantz SR5014 Denon Heos is already assigned to the room but
wont let me add it as its the same physical unit and is used for audio only like sonos" — "what build we make needs to
support all receiver integrations that present this way any brand as one is audio and one is video".

READ ON THE BOX: the Denon driver's device says model "Marantz SR5014", identifier "Marantz SR5014-BHL36191003541",
class "receiver"; the HEOS device says model "SR5014", serial "BHL36191003541", no class. The 315 name rule could not
match them ("Marantz SR5014" != "SR5014"), and had it matched it would have FOLDED the music half away.

DRIVEN — discovery.device_facts on a fake platform, discovery.match_twins / fold_twins, project.heal_twins and
project.merge:
  1  device_facts reads the hardware keys (MACs, ids, serial) and each player's class, and says when the class was read
  2  the box's exact pair is ONE box by hardware (the serial inside the other's id) — though the names disagree
  3  …and the music half is PAIRED to the receiver, not folded: both stay; fold_twins folds nothing
  4  any brand: a receiver + a speaker-class half sharing a MAC pairs the same way; no brand name appears in the rule
  5  a half whose class could not be read is never paired (no facts, no pair) — it folds as before
  6  two receivers with different serials are two boxes; the same driver twice (zones) is never matched
  7  a non-receiver twin (a streamer's built-in cast half) still FOLDS
  8  heal_twins on a committed room never strips the paired music half
  9  merge refreshes `paired` from the scan and un-folds a half an older record had folded
"""
import json
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import discovery as D  # noqa: E402
from proos import project as P  # noqa: E402

DISC = open(os.path.join(HERE, "..", "proos", "discovery.py"), encoding="utf-8").read()
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Box:
    """The platform as the box answered on 16 Oct (registries + each player's class)."""
    def __init__(self, devs, ents, classes, template_ok=True):
        self.devs, self.ents, self.classes, self.ok = devs, ents, classes, template_ok

    def device_registry(self):
        return self.devs

    def entity_registry(self):
        return self.ents

    def render_template(self, t):
        if not self.ok:
            raise RuntimeError("template refused")
        k = t.index("for e in ") + len("for e in ")
        want = json.loads(t[k:t.index(" %}", k)])
        return json.dumps({e: self.classes.get(e) for e in want})


DEVS = [{"id": "d_avr", "manufacturer": "Marantz", "model": "Marantz SR5014", "name": "Marantz SR5014",
         "connections": [], "identifiers": [["denonavr", "Marantz SR5014-BHL36191003541"]], "serial_number": None},
        {"id": "d_heos", "manufacturer": "Marantz", "model": "SR5014", "name": "Marantz SR5014",
         "connections": [], "identifiers": [["heos", "594006191"]], "serial_number": "BHL36191003541"}]
ENTS = [{"entity_id": "media_player.marantz_sr5014", "device_id": "d_avr", "platform": "denonavr"},
        {"entity_id": "binary_sensor.marantz_sr5014_connection", "device_id": "d_avr", "platform": "denonavr"},
        {"entity_id": "media_player.marantz_sr5014_2", "device_id": "d_heos", "platform": "heos"}]
CLS = {"media_player.marantz_sr5014": "receiver", "media_player.marantz_sr5014_2": None}
AVR, HEOS = "media_player.marantz_sr5014", "media_player.marantz_sr5014_2"

# 1
F = D.device_facts(Box(DEVS, ENTS, CLS), [AVR, HEOS])
check("1 · device_facts reads the serial and the ids", (F[HEOS]["serial"], "marantz sr5014-bhl36191003541" in F[AVR]["ids"]),
      ("bhl36191003541", True))
check("1 · …and each player's class, saying it was read (HEOS genuinely has none)",
      (F[AVR]["dc"], F[AVR]["dc_read"], F[HEOS]["dc"], F[HEOS]["dc_read"]), ("receiver", True, None, True))
# 2
check("2 · one box by HARDWARE although the names disagree", D.same_hardware(F[AVR], F[HEOS]), True)
# 3
kept, folded, paired = D.match_twins(F, [AVR, HEOS])
check("3 · the music half is PAIRED to the receiver", paired, {HEOS: AVR})
check("3 · …not folded: both stay", (kept, folded), ([AVR, HEOS], {}))
check("3 · …and fold_twins (what Save and the controller use) folds nothing", D.fold_twins(F, [AVR, HEOS])[1], {})
# 4
F2 = {"media_player.rx": {"integration": "drv_a", "manufacturer": "Acme", "model": "RX-1", "dev_name": "Den RX", "hw_ids": ["mac:aa:bb:cc:00:00:01"],
                          "macs": ["aa:bb:cc:00:00:01"], "ids": [], "serial": None, "dc": "receiver", "dc_read": True, "n_entities": 3},
      "media_player.rx_stream": {"integration": "drv_b", "manufacturer": "Acme Audio", "model": "RX1", "dev_name": "RX stream", "hw_ids": ["mac:aa:bb:cc:00:00:01"],
                                 "macs": ["aa:bb:cc:00:00:01"], "ids": [], "serial": None, "dc": "speaker", "dc_read": True, "n_entities": 1}}
check("4 · any brand: a receiver + a speaker-class half on one MAC pairs", D.match_twins(F2, list(F2))[2], {"media_player.rx_stream": "media_player.rx"})
_rule = DISC[DISC.find("def hw_keys("):DISC.find("@dataclass")].lower()
check("4 · …no brand or integration name in the rule", not any(w in _rule for w in ("heos", "denon", "marantz", "sonos", "yamaha", "musiccast", "cast", "shield", "apple", "samsung")))
# 5
F3 = D.device_facts(Box(DEVS, ENTS, CLS, template_ok=False), [AVR, HEOS])
k3, f3, p3 = D.match_twins(F3, [AVR, HEOS])
check("5 · class unread: never paired (no facts, no pair) — the hardware match still folds the poorer half", (p3, f3), ({}, {HEOS: AVR}))
# 6
OTHER = dict(F[HEOS], serial="zzz99999999", ids=["zzz99999999"], integration="heos", model="SR6015")
check("6 · two receivers with different serials and different models are two boxes",
      D.match_twins({AVR: F[AVR], "media_player.other": OTHER}, [AVR, "media_player.other"])[1:], ({}, {}))
Z2 = dict(F[AVR])
check("6 · the same driver twice (zones) is never matched", D.match_twins({AVR: F[AVR], "media_player.zone2": Z2}, [AVR, "media_player.zone2"])[1:], ({}, {}))
# 7
SH = {"media_player.shield_2": {"integration": "androidtv_remote", "manufacturer": "NVIDIA", "model": "SHIELD Android TV", "dev_name": "Shield",
                                "hw_ids": ["mac:48:b0:2d:00:70:06"], "macs": ["48:b0:2d:00:70:06"], "ids": [], "serial": None, "dc": None, "dc_read": True, "n_entities": 4, "has_remote": True},
      "media_player.shield": {"integration": "cast", "manufacturer": "NVIDIA", "model": "SHIELD Android TV", "dev_name": "Shield",
                              "hw_ids": [], "macs": [], "ids": [], "serial": None, "dc": None, "dc_read": True, "n_entities": 1}}
check("7 · a streamer's built-in cast half still FOLDS (no receiver in the box)", D.match_twins(SH, list(SH))[1:], ({"media_player.shield": "media_player.shield_2"}, {}))
# 8
rec = {"committed": True, "display": "media_player.tv", "sources": ["media_player.atv"], "audio": [AVR, HEOS], "speakers": [AVR, HEOS],
       "tvaudio": AVR, "avswitch": {"entity": AVR, "inputs": {"media_player.atv": "Apple TV"}}}
ENTS2 = ENTS + [{"entity_id": "media_player.tv", "device_id": "d_tv", "platform": "samsungtv_smart"},
                {"entity_id": "media_player.atv", "device_id": "d_atv", "platform": "apple_tv"}]
DEVS2 = DEVS + [{"id": "d_tv", "manufacturer": "Samsung", "model": "QA50", "name": "TV"}, {"id": "d_atv", "manufacturer": "Apple", "model": "Apple TV 4K", "name": "ATV"}]
dropped = P.heal_twins(Box(DEVS2, ENTS2, dict(CLS, **{"media_player.tv": "tv", "media_player.atv": None})), rec)
check("8 · heal_twins never strips the paired music half from a committed room", (dropped, HEOS in rec["audio"], HEOS in rec["speakers"]), ([], True, True))
# 9
prior = {"areas": {"living_room": {"committed": True, "name": "Living Room", "audio": [AVR], "folded": {HEOS: AVR}}}}
scan = {"areas": {"living_room": {"name": "Living Room", "candidates": {"audio": [HEOS, AVR]}, "folded": {}, "paired": {HEOS: AVR}, "meta": {}}}}
m = P.merge(prior, scan)["areas"]["living_room"]
check("9 · merge refreshes `paired` from the scan", m.get("paired"), {HEOS: AVR})
check("9 · …and un-folds a half an older record had folded", HEOS in (m.get("folded") or {}), False)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
