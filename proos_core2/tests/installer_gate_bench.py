"""An installer sees a room through the publish gate, and can never drop what they were not shown.
Run: python3 core/tests/installer_gate_bench.py

5 Sep 2026 (register 338). Dave, on an installer's Family Room page reading
"No AV equipment is assigned to this room yet" over a room with six devices
and five generated activities: "check all the room pages as the integrations
ran from all these pages also and needs to mirror the behaviour of the
integrations page based on user mode." Every room door in Core was
tech/owner-only, so an installer (a platform admin who is not tech) got 403
and an empty room. Now the doors open to installers with the SAME gate the
Integrations page applies (certified per Core's catalog, or published by
Tech), each room says how many devices were withheld, and an installer's
save puts back everything the veil hid before it is validated.
"""
import copy
import os
import sys

HERE = os.path.dirname(__file__)
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
from proos import visibility as V  # noqa: E402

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


# the gate: Dave's real catalog shape
CAT = {"integrations": {"samsungtv_smart": {"tier": "certified"}, "apple_tv": {"tier": "certified"},
                        "sonos": {"tier": "native"}, "androidtv_remote": {"tier": "native"}, "spy": {"tier": "hidden"}}}
g = V.gate_from_catalog(CAT, ["androidtv_remote"])
check("certified is always visible", g("samsungtv_smart"))
check("published native is visible", g("androidtv_remote"))
check("unpublished native is not", g("sonos"), False)
check("hidden is never visible, even if published", V.gate_from_catalog(CAT, ["spy"])("spy"), False)
check("an integration the catalog has never heard of is visible only when published", (g("wiz"), V.gate_from_catalog(CAT, ["wiz"])("wiz")), (False, True))
check("no domain → not visible", g(""), False)

# a commissioned room: Samsung display (certified), Shield source (published),
# Apple TV source (certified), Sonos speakers (native, unpublished), a Denon
# AV switch (unpublished), inputs on each, a fold of the Shield's Cast twin
REC = {"name": "Family Room", "committed": True,
       "display": "media_player.tv", "sources": ["media_player.shield", "media_player.atv"],
       "audio": ["media_player.sonos"], "speakers": ["media_player.sonos"], "tvaudio": "media_player.sonos",
       "avswitch": {"entity": "media_player.avr", "inputs": {"media_player.shield": "CBL", "media_player.atv": "BD"}, "output": "HDMI 1"},
       "inputs": {"media_player.shield": "HDMI 2", "media_player.atv": "HDMI 3"},
       "candidates": {"display": None, "sources": ["media_player.cast2"], "audio": ["media_player.sonos2"]},
       "folded": {"media_player.shield_cast": "media_player.shield"},
       "meta": {"media_player.tv": {"integration": "samsungtv_smart"}, "media_player.shield": {"integration": "androidtv_remote"},
                "media_player.atv": {"integration": "apple_tv"}, "media_player.sonos": {"integration": "sonos"},
                "media_player.avr": {"integration": "denonavr"}, "media_player.cast2": {"integration": "cast"},
                "media_player.sonos2": {"integration": "sonos"}, "media_player.shield_cast": {"integration": "cast"}}}
PROJ = {"areas": {"family_room": REC, "den": {"name": "Den", "committed": True, "display": "media_player.den_tv",
                                              "sources": [], "audio": [], "meta": {"media_player.den_tv": {"integration": "webostv"}}}}}
resolver = lambda e: {"media_player.orphan": "sonos"}.get(e, "")  # noqa: E731

# 1. the veil
v = V.veil(PROJ, g, resolver)
fr = v["areas"]["family_room"]
check("VEIL: the display (certified) stays", fr["display"], "media_player.tv")
check("  …sources: the published Shield and the certified Apple TV stay", fr["sources"], ["media_player.shield", "media_player.atv"])
check("  …the unpublished Sonos leaves audio, speakers and tvaudio", (fr["audio"], fr["speakers"], fr["tvaudio"]), ([], [], None))
check("  …the unpublished AV switch leaves, with its inputs", fr["avswitch"], None)
check("  …display inputs are kept only for visible sources", fr["inputs"], {"media_player.shield": "HDMI 2", "media_player.atv": "HDMI 3"})
check("  …candidates: the Cast (unpublished) and the second Sonos leave", fr["candidates"], {"display": None, "sources": [], "audio": []})
check("  …a fold whose half is unpublished leaves too", fr["folded"], {})
check("  …meta carries only what is shown", sorted(fr["meta"]), ["media_player.atv", "media_player.shield", "media_player.tv"])
check("  …and the room SAYS how many were withheld (honesty rule)", fr["withheld"], 5)   # sonos, avr, cast2, sonos2, shield_cast
den = v["areas"]["den"]
check("  …the Den's LG display (webostv, unpublished) is withheld — the room is empty but present", (den["display"], den["withheld"]), (None, 1))
check("the veil never touches the stored record", PROJ["areas"]["family_room"]["audio"], ["media_player.sonos"])
check("an entity with no meta is judged by the registry's platform", V.veil_record({"sources": ["media_player.orphan"], "meta": {}}, g, resolver)["sources"], [])
check("a tech is never veiled (the caller decides — veil is only called for installers)", V.veil(PROJ, lambda d: True)["areas"]["family_room"]["withheld"], 0)

# 2. the unveil: an installer's save
posted = copy.deepcopy(v)
posted["areas"]["family_room"]["sources"] = ["media_player.atv"]           # the installer removed the Shield
posted["areas"]["family_room"]["inputs"] = {"media_player.atv": "HDMI 4"}   # and changed the Apple TV's input
del posted["areas"]["den"]                                                 # and their post lacks the Den entirely
u = V.unveil(posted, PROJ, g, resolver)
fr2 = u["areas"]["family_room"]
check("UNVEIL: the installer's change stands — the Shield is gone, the Apple TV input is HDMI 4",
      (fr2["sources"], fr2["inputs"].get("media_player.atv")), (["media_player.atv"], "HDMI 4"))
check("  …the withheld Sonos returns to audio, speakers and tvaudio", (fr2["audio"], fr2["speakers"], fr2["tvaudio"]),
      (["media_player.sonos"], ["media_player.sonos"], "media_player.sonos"))
check("  …the withheld AV switch returns whole, with its inputs", fr2["avswitch"], REC["avswitch"])
check("  …its meta returns", "media_player.sonos" in fr2["meta"] and "media_player.avr" in fr2["meta"])
check("  …the fold returns", fr2["folded"], {"media_player.shield_cast": "media_player.shield"})
check("  …withheld is not saved", "withheld" in fr2, False)
check("  …a room the installer's post did not carry is kept as stored", u["areas"]["den"], PROJ["areas"]["den"])
# the installer cannot remove what they cannot see, even by posting an empty room
empty = {"areas": {"family_room": {"name": "Family Room", "committed": True, "display": None, "sources": [], "audio": []}}}
u2 = V.unveil(empty, PROJ, g, resolver)["areas"]["family_room"]
check("an empty post from an installer keeps every withheld member", (u2["audio"], u2["avswitch"]["entity"]), (["media_player.sonos"], "media_player.avr"))
check("  …but a VISIBLE member they removed stays removed (their choice)", u2["sources"], [])
check("  …and the display they could see and cleared stays cleared", u2["display"], None)
check("unveil with nothing hidden returns the post as posted", V.unveil({"areas": {"x": {"sources": ["a"], "meta": {"a": {"integration": "apple_tv"}}}}}, {"areas": {"x": {"sources": ["a", "b"], "meta": {"a": {"integration": "apple_tv"}, "b": {"integration": "apple_tv"}}}}}, g)["areas"]["x"]["sources"], ["a"])

# 3. device lists
devs = [{"entity": "media_player.a", "integration": "sonos"}, {"entity": "media_player.b", "integration": "apple_tv"}, {"entity_id": "light.c", "integration": "wiz"}]
check("veil_devices keeps only visible integrations", [d.get("entity") for d in V.veil_devices(devs, g)], ["media_player.b"])

# 4. the doors (server.py)
check("the caller tiers exist: tech | installer | None", "def _project_caller(u):" in SRV and '"installer"' in SRV[SRV.find("def _project_caller"):SRV.find("def _installer_gate")])
check("the gate is built from Core's catalog + the published list", "_visibility.gate_from_catalog(doc, pub)" in SRV)
check("GET /project is veiled for an installer", "return self._send(200, _veil_for(u, project.load()))" in SRV)
check("GET /project/unassigned is veiled for an installer", "devs = _visibility.veil_devices(devs, _installer_gate())" in SRV)
check("preview and suggest are veiled for an installer", SRV.count("_veil_for(u, project.merge(") == 2)
_get_block = SRV[SRV.find('if parts == ["project"]:'):SRV.find('if parts == ["rooms"]:')]
_post_block = SRV[SRV.find('if parts and parts[0] == "project":'):SRV.find('if parts == ["unifi", "setup"]:')]
check("no project door says 'tech access required' any more (GET)", "tech access required" in _get_block, False)
check("no project door says 'tech access required' any more (POST)", "tech access required" in _post_block, False)
check("an installer's POST /project is unveiled against the stored record, never overwrite",
      "_proj_body = _visibility.unveil(_proj_body, project.load()," in SRV and "ow = False" in SRV)
check("an installer may only place a device they can see", '"that device is not published to installers"' in SRV)
check("verify is veiled for an installer", '_a[_k] = [e for e in (_a.get(_k) or []) if _g(_p(e))]' in SRV)
check("the room's non-AV device list is veiled for an installer, with a withheld count", SRV.count('_view["withheld"] = len(_all) - len(_view["devices"])') == 1 and 'view["withheld"] = len(_all) - len(view["devices"])' in SRV)
check("  …and an installer's device-overlay updates are limited to what they can see", "_ups = [x for x in _ups if isinstance(x, dict) and _g(_p(x.get(\"entity_id\")))]" in SRV)

print()
if FAIL:
    print("FAILED %d: %s" % (len(FAIL), FAIL)); sys.exit(1)
print("%d checks passed" % PASS)
