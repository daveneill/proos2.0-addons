"""One box seen twice is one device — brand-agnostic, keyed on what the device reports.
Run: python3 core/tests/twin_fold_bench.py

5 Sep 2026 (register 315). A Shield is registered by the platform as two
devices — its remote driver and its built-in Chromecast — with no shared
identifier; both were added to three of Dave's rooms as Sources, the second
with no input, invisible in Pro (the 4 Aug row collapse hid the row and
nothing else), and Health raised "commit didn't fully apply" that no
recommit could clear. Dave: "is the fix brand agnostic — this is not just
a fix for the type of media player."

What is pinned, with discovery.fold_twins / project.drop_twins EXTRACTED
AND RUN on fake registries:
  1. the Shield case folds: Chromecast half → remote half (richer path)
  2. a Sony Google TV (own driver + Chromecast) folds the same way — no brand
     or integration name decides it
  3. an AVR seen by its driver and by HEOS folds to the certified driver
  4. two REAL boxes with the same name and two different MACs never fold
  5. the same driver twice (an AVR's zones) never folds
  6. missing facts never fold (no manufacturer / model / device name)
  7. an installer's rename is ignored — the device's OWN name is the key
  8. drop_twins strips the folded half from every member list and the input
     maps, never the display or the AV switch, and records what it folded
  9. discover_av folds before roles (the folded half is never a candidate)
 10. the committed path heals in memory (controller) and on disk (save),
     each with a log line naming the device
"""
import os
import sys

HERE = os.path.dirname(__file__)
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
DISC = open(os.path.join(ROOT, "proos", "discovery.py"), encoding="utf-8").read()
PROJ = open(os.path.join(ROOT, "proos", "project.py"), encoding="utf-8").read()
CTRL = open(os.path.join(ROOT, "proos", "controller.py"), encoding="utf-8").read()
SRV = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


try:
    from proos import discovery, project
    fold_twins = discovery.fold_twins
    device_facts = discovery.device_facts
    drop_twins = project.drop_twins
except (ImportError, AttributeError):
    fold_twins = device_facts = drop_twins = None
check("discovery.fold_twins / device_facts and project.drop_twins exist",
      all(x is not None for x in (fold_twins, device_facts, drop_twins)))
if fold_twins is None:
    print("\nFAILED: the fold does not exist yet"); sys.exit(1)


def F(integration, manufacturer, model, dev_name, hw_ids=(), n=1, remote=False):
    return {"integration": integration, "manufacturer": manufacturer, "model": model,
            "dev_name": dev_name, "hw_ids": list(hw_ids), "n_entities": n, "has_remote": remote}


# 1. the Shield case (facts exactly as read from Dave's box, 5 Sep)
facts = {
    "media_player.living_room_shield": F("cast", "NVIDIA", "SHIELD Android TV", "Living Room Shield"),
    "media_player.living_room_shield_2": F("androidtv_remote", "NVIDIA", "SHIELD Android TV", "Living Room Shield",
                                           ["mac:00:04:4b:e8:b9:49"], n=3, remote=True),
    "media_player.living_room_living_room_apple_tv": F("apple_tv", "Apple", "Apple TV 4K", "Living Room Apple TV",
                                                       n=2, remote=True),
}
kept, folded = fold_twins(facts, list(facts))
check("the Shield's Chromecast half folds into its remote half",
      folded == {"media_player.living_room_shield": "media_player.living_room_shield_2"})
check("  …the kept list keeps its order and loses only the twin",
      kept == ["media_player.living_room_shield_2", "media_player.living_room_living_room_apple_tv"])

# 2. a Sony Google TV: own driver + Chromecast, neither certified — the richer path wins on facts
facts = {"media_player.sony_tv": F("bravia_tv", "Sony", "XR-65A80J", "Den TV", ["mac:aa:bb:cc:dd:ee:01"], n=4),
         "media_player.sony_tv_2": F("cast", "Sony", "XR-65A80J", "Den TV")}
_, folded = fold_twins(facts, list(facts))
check("a Sony Google TV folds the same way — nothing names a brand",
      folded == {"media_player.sony_tv_2": "media_player.sony_tv"})
_rule = DISC[DISC.find("def _twin_score"):DISC.find("@dataclass")].lower()
check("  …no brand or integration name appears in the rule itself",
      bool(_rule) and not any(w in _rule for w in ("cast", "shield", "androidtv", "sony", "heos", "apple", "samsung")))

# 3. an AVR by its driver and by HEOS
facts = {"media_player.marantz_heos": F("heos", "Marantz", "SR5014", "Marantz SR5014", n=1),
         "media_player.marantz": F("denonavr", "Marantz", "SR5014", "Marantz SR5014", ["mac:00:05:cd:00:00:01"], n=3)}
_, folded = fold_twins(facts, list(facts))
check("an AVR seen by its driver and by HEOS folds to the certified driver",
      folded == {"media_player.marantz_heos": "media_player.marantz"})

# 4. two real boxes, same name, two MACs
facts = {"media_player.shield_a": F("androidtv_remote", "NVIDIA", "SHIELD Android TV", "Shield",
                                    ["mac:00:04:4b:00:00:01"], n=3, remote=True),
         "media_player.shield_b": F("cast", "NVIDIA", "SHIELD Android TV", "Shield", ["mac:00:04:4b:00:00:02"])}
_, folded = fold_twins(facts, list(facts))
check("two REAL boxes with the same name and different hardware addresses never fold", folded, {})

# 5. same driver twice = zones, not twins
facts = {"media_player.avr_main": F("denonavr", "Denon", "AVR-X3800H", "Denon AVR", ["mac:00:05:cd:00:00:09"], n=3),
         "media_player.avr_zone2": F("denonavr", "Denon", "AVR-X3800H", "Denon AVR", ["mac:00:05:cd:00:00:09"], n=3)}
_, folded = fold_twins(facts, list(facts))
check("the same driver twice (an AVR's zones) never folds", folded, {})

# 6. missing facts
for missing in ("manufacturer", "model", "dev_name"):
    facts = {"media_player.a": F("cast", "NVIDIA", "SHIELD Android TV", "Shield"),
             "media_player.b": F("androidtv_remote", "NVIDIA", "SHIELD Android TV", "Shield", n=3)}
    facts["media_player.a"][missing] = None
    _, folded = fold_twins(facts, list(facts))
    check("no %s reported = no fold" % missing, folded, {})
_, folded = fold_twins({}, ["media_player.a", "media_player.b"])
check("no facts at all = no fold, no crash", folded, {})

# 7. the device's own name, not the installer's rename — device_facts reads dev registry 'name'
class _Client:
    def entity_registry(self):
        return [{"entity_id": "media_player.x", "device_id": "d1", "platform": "cast", "name": "My Renamed Thing"},
                {"entity_id": "media_player.y", "device_id": "d2", "platform": "androidtv_remote"},
                {"entity_id": "remote.y", "device_id": "d2", "platform": "androidtv_remote"}]

    def device_registry(self):
        return [{"id": "d1", "name": "Shield", "name_by_user": "Renamed", "manufacturer": "NVIDIA",
                 "model": "SHIELD Android TV", "connections": []},
                {"id": "d2", "name": "Shield", "manufacturer": "NVIDIA", "model": "SHIELD Android TV",
                 "connections": [["mac", "00:04:4B:E8:B9:49"]]}]
df = device_facts(_Client(), ["media_player.x", "media_player.y"])
check("device_facts keys on the device's OWN name (not the installer's rename)",
      df["media_player.x"]["dev_name"] == "Shield" and df["media_player.y"]["dev_name"] == "Shield")
check("  …reads the platform as the integration, counts entities, sees the remote, lowercases the MAC",
      df["media_player.y"]["integration"] == "androidtv_remote" and df["media_player.y"]["n_entities"] == 2
      and df["media_player.y"]["has_remote"] is True and df["media_player.y"]["hw_ids"] == ["mac:00:04:4b:e8:b9:49"])
_, folded = fold_twins(df, ["media_player.x", "media_player.y"])
check("  …and the two fold", folded == {"media_player.x": "media_player.y"})


class _Broken:
    def entity_registry(self):
        raise RuntimeError("ws down")

    def device_registry(self):
        return []
check("a registry that cannot be read gives no facts (fail-open = no fold)", device_facts(_Broken(), ["a"]), {})

# 8. drop_twins on a committed record shaped like Dave's Living Room
rec = {"committed": True, "display": "media_player.living_room_tv",
       "sources": ["media_player.living_room_living_room_apple_tv", "media_player.living_room_shield_2",
                   "media_player.living_room_shield"],
       "audio": ["media_player.marantz_sr5014"], "speakers": ["media_player.marantz_sr5014"],
       "tvaudio": None, "inputs": {"media_player.living_room_shield": "HDMI 9"},
       "avswitch": {"entity": "media_player.marantz_sr5014",
                    "inputs": {"media_player.living_room_shield_2": "Blu-ray", "media_player.living_room_shield": "CD"}},
       "slots": {"video": [{"entity": "media_player.living_room_tv"}], "audio": [{"entity": "media_player.marantz_sr5014"}],
                 "video_audio": [], "video_volume": [], "audio_volume": [{"entity": "media_player.marantz_sr5014"}],
                 "switch": {"entity": "media_player.marantz_sr5014"}}}
dropped = drop_twins(rec, {"media_player.living_room_shield": "media_player.living_room_shield_2"})
check("drop_twins removes the folded half from the sources", dropped == ["media_player.living_room_shield"]
      and rec["sources"] == ["media_player.living_room_living_room_apple_tv", "media_player.living_room_shield_2"])
check("  …and from the input maps (display and AV switch)",
      "media_player.living_room_shield" not in rec["inputs"] and "media_player.living_room_shield" not in rec["avswitch"]["inputs"]
      and rec["avswitch"]["inputs"] == {"media_player.living_room_shield_2": "Blu-ray"})
check("  …records what it folded on the room", rec.get("folded") == {"media_player.living_room_shield": "media_player.living_room_shield_2"})
rec2 = {"committed": True, "display": "media_player.tv", "sources": ["media_player.tv", "media_player.box"],
        "avswitch": {"entity": "media_player.avr", "inputs": {}}, "audio": ["media_player.avr"], "speakers": ["media_player.avr"]}
dropped = drop_twins(rec2, {"media_player.tv": "media_player.tv_2", "media_player.avr": "media_player.avr_2"})
check("the display and the AV switch are never dropped (the installer chose them by hand)",
      dropped == [] and rec2["display"] == "media_player.tv" and rec2["sources"] == ["media_player.tv", "media_player.box"]
      and rec2["audio"] == ["media_player.avr"])
check("an empty fold changes nothing", drop_twins({"committed": True, "sources": ["a"]}, {}), [])
rec3 = {"committed": True, "display": "media_player.tv", "sources": ["media_player.s"], "audio": ["media_player.sp", "media_player.sp2"],
        "speakers": ["media_player.sp", "media_player.sp2"], "tvaudio": "media_player.sp2", "audio_volume": ["media_player.sp2"],
        "slots": {"audio": [{"entity": "media_player.sp"}, {"entity": "media_player.sp2"}], "audio_volume": [{"entity": "media_player.sp2"}]}}
drop_twins(rec3, {"media_player.sp2": "media_player.sp"})
check("a folded speaker leaves audio, speakers, tvaudio, the volume lists and the slots together",
      rec3["audio"] == ["media_player.sp"] and rec3["speakers"] == ["media_player.sp"] and rec3["tvaudio"] is None
      and rec3["audio_volume"] == [] and rec3["slots"]["audio"] == [{"entity": "media_player.sp"}]
      and rec3["slots"]["audio_volume"] == [])

# 9. discover_av folds before roles
da = DISC[DISC.find("def discover_av("):]
check("discover_av folds before any role is assigned",
      # (Re-pinned with cause, register 912: discover_av now calls match_twins, which also reports a receiver's
      # paired music half; the fold still happens before any role.)
      0 < da.find("cluster.folded, cluster.paired = match_twins(") < da.find("role = role_for(")
      and 'if r.get("entity") in cluster.folded:' in da and "continue" in da)
check("  …and says so in the log, naming both halves", "one device seen twice, folded" in da)
check("the suggested record carries the fold for Pro",
      '"folded": dict(getattr(cluster, "folded", None) or {})' in PROJ)
mg = PROJ[PROJ.find("def merge("):PROJ.find("def _all_member_entities(")]
check("a rescan heals a stored record of a twin it still holds", "drop_twins(merged, _fold)" in mg)

# 10. the committed path
cc = CTRL[CTRL.find("def _committed_cluster("):CTRL.find("def refresh(")]
check("the controller runs a committed room without its twin, in memory",
      "project.heal_twins(self.client, rec)" in cc and "_cluster_from_record(self.client, self.area_id, rec)" in cc   # by area id since reg 441
      and cc.find("heal_twins") < cc.find("_cluster_from_record"))
check("  …with a log line that names the device",
      '%s one device seen twice — running "' in cc and '"without: %s (kept: %s)"' in cc)
# (register 323: POST /project's body became _commit_project so Assist saves
# through the same door; the pins follow the function — the rules are the same)
sv = SRV[SRV.find("def _commit_project("):SRV.find("\ndef ", SRV.find("def _commit_project(") + 1)]
check("Save Room drops the twin before the record is saved and mirrored",
      "project.heal_twins(_client, _rec)" in sv and sv.find("heal_twins") < sv.find("saved = project.save(_proj_body)")
      and sv.find("heal_twins") < sv.find("project.mirror(_client, saved)"))
check("  …names what it folded in the reply and the log", '"folded": _folded' in sv and "commit folded one-device-seen-twice" in sv)
ht = PROJ[PROJ.find("def heal_twins("):PROJ.find("def capture_anchors(")]
check("heal_twins never raises and folds nothing without facts",
      "except Exception" in ht and "return []" in ht and "discovery.device_facts(client, members)" in ht)

print()
if FAIL:
    print("FAILED %d: %s" % (len(FAIL), FAIL)); sys.exit(1)
print("%d checks passed" % PASS)
