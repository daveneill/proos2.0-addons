"""A source saved without an input is named, with the fix where it lives.
Run: python3 core/tests/source_no_input_bench.py

5 Sep 2026 (register 320). Health said "<Room> — commit didn't fully apply
… activities still provisional: watch_living_room_shield" with one action,
Recommit — for a source that had been SAVED to the room with no input
(the Shield's Chromecast half, 315). The commit applied exactly; the saved
room was what was wrong; recommitting re-saved it, forever. Assist read
that card, could not act on it, and reached for the platform.

What is pinned, with healthmon.provisional_reasons EXTRACTED AND RUN:
  1. a provisional activity whose source has no display input and no
     AV-switch input is a NO-INPUT case, named by its friendly name
  2. a source with a display input, or an AV-switch input, is not
  3. the display-as-its-own-source is never a no-input case
  4. a non-provisional activity is nothing
  5. a provisional activity with an input is UNEXPLAINED (the old card)
  6. names: friendly_name, else the record's meta name, else words from
     the id — never a raw entity id
  7. the scan raises one card per input-less source: title names the
     room and the source, the cause says the fix is in Pro and that saving
     again changes nothing, the action opens the room — and there is NO
     Recommit action on it
  8. the old "commit didn't fully apply" card survives only for the
     unexplained keys
"""
import os
import sys

HERE = os.path.dirname(__file__)
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
SRC = open(os.path.join(ROOT, "proos", "healthmon.py"), encoding="utf-8").read()
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


i = SRC.find("def provisional_reasons(")
j = SRC.find("\ndef ", i + 1)
fn = SRC[i:j] if i >= 0 else "def provisional_reasons(rec, acts, snapall):\n    return 'NOT IN HEALTHMON', []"
ns = {}
exec(fn, ns)
pr = ns["provisional_reasons"]
check("provisional_reasons exists in healthmon", i >= 0)


class A:
    def __init__(self, key, source_eid, provisional):
        self.key, self.source_eid, self.provisional = key, source_eid, provisional


SH_CAST, SH_REM, ATV, TV = ("media_player.living_room_shield", "media_player.living_room_shield_2",
                            "media_player.living_room_living_room_apple_tv", "media_player.living_room_tv")
rec = {"display": TV, "sources": [ATV, SH_REM, SH_CAST],
       "inputs": {},
       "avswitch": {"entity": "media_player.marantz_sr5014",
                    "inputs": {ATV: "Apple TV", SH_REM: "Blu-ray"}},
       "meta": {SH_CAST: {"name": "Living Room Shield (meta)"}}}
acts = {"watch_living_room_living_room_apple_tv": A("watch_living_room_living_room_apple_tv", ATV, False),
        "watch_living_room_shield_2": A("watch_living_room_shield_2", SH_REM, False),
        "watch_living_room_shield": A("watch_living_room_shield", SH_CAST, True),
        "tv_off": A("tv_off", None, False)}
snap = {SH_CAST: {"state": "off", "attributes": {"friendly_name": "Living Room Shield"}}}

# 1. Dave's Living Room, as read from the box
ni, un = pr(rec, acts, snap)
check("the Chromecast half — saved, provisional, no input anywhere — is a no-input case, by name",
      ni == [(SH_CAST, "Living Room Shield")])
check("  …and nothing is left unexplained", un, [])

# 2. an input on the display, or on the AV switch, is an input
ni, un = pr({"display": TV, "inputs": {SH_CAST: "HDMI 3"}}, {"k": A("k", SH_CAST, True)}, snap)
check("a display input means it is NOT a no-input case (unexplained instead)", (ni, un), ([], ["k"]))
ni, un = pr({"display": TV, "avswitch": {"entity": "x", "inputs": {SH_CAST: "CD"}}}, {"k": A("k", SH_CAST, True)}, snap)
check("an AV-switch input means it is NOT a no-input case", (ni, un), ([], ["k"]))

# 3. the display as its own source
ni, un = pr({"display": TV, "sources": [TV], "inputs": {}}, {"watch_tv": A("watch_tv", TV, True)}, snap)
check("the display as its own source is never a no-input case", (ni, un), ([], ["watch_tv"]))

# 4. non-provisional is nothing
check("a non-provisional activity is nothing", pr(rec, {"k": A("k", SH_CAST, False)}, snap), ([], []))

# 5/6. names
ni, _ = pr(rec, {"k": A("k", SH_CAST, True)}, {})
check("no friendly_name -> the record's meta name", ni, [(SH_CAST, "Living Room Shield (meta)")])
ni, _ = pr({"display": TV}, {"k": A("k", SH_CAST, True)}, {})
# RE-PINNED 13 Sep 2026 (register 440): with no name from the platform and
# none in the record, the card shows the id itself — an honest id, never a
# name ProOS invented from it.
check("no meta either -> the id itself, never a name invented from it", ni, [(SH_CAST, SH_CAST)])
ni, _ = pr(rec, {"k": A("k", SH_CAST, True), "k2": A("k2", SH_CAST, True)}, snap)
check("one source, one entry, however many activities name it", len(ni), 1)
check("a missing record is not a crash", pr(None, {"k": A("k", SH_CAST, True)}, snap), ([(SH_CAST, "Living Room Shield")], []))
check("a broadcast/off activity (no source) that is provisional is unexplained, not a no-input case",
      pr(rec, {"tv_off": A("tv_off", None, True)}, snap), ([], ["tv_off"]))

# 7/8. the scan's cards
blk = SRC[SRC.find("# 3 · provisional flags on a committed room"):SRC.find("# 4 · frozen integration session")]
check("the scan asks WHY before it raises anything", "_no_input, _unexplained = provisional_reasons(rec, acts, snapall)" in blk)
check("one card per input-less source, keyed by the source", 'cid = _iid("source_no_input", slug, _se)' in blk)
check("  …the title names the room and the source", '"title": "%s — %s has no input assigned" % (room, _sname)' in blk)
check("  …the cause says where the fix lives and that saving again changes nothing",
      "Open the room in " in blk and "Pro and give it an input (Devices & AV), or " in blk
      and "Saving again without doing that changes nothing." in blk)
ni_card = blk[blk.find('"kind": "source_no_input"'):blk.find("if _unexplained:")]
check("  …its action opens the room, and it carries NO Recommit action",
      '{"kind": "room", "room": slug,' in ni_card and '"recommit"' not in ni_card)
check("the old 'commit didn't fully apply' card survives only for what is unexplained",
      "if _unexplained:" in blk and '% ", ".join(sorted(_unexplained))' in blk
      and blk.find("if _unexplained:") > blk.find('"source_no_input"'))
check("prov_keys — the old undifferentiated list — is gone", "prov_keys" not in SRC)

# A SOURCE WITHOUT AN INPUT CANNOT BE SAVED (register 325). Dave: "I dont want
# a warning before it saves a source with no input — it needs to not be
# possible." project.sources_without_input, EXTRACTED AND RUN; the save door
# refuses on it, after the twin fold and before anything is written.
PJ = open(os.path.join(ROOT, "proos", "project.py"), encoding="utf-8").read()
pi = PJ.find("def sources_without_input(")
pj = PJ.find("\ndef ", pi + 1)
pns = {}
exec(PJ[pi:pj] if pi >= 0 else "def sources_without_input(p):\n    return 'NOT IN PROJECT'", pns)
swi = pns["sources_without_input"]
proj = {"areas": {
    "living_room": {"committed": True, "name": "Living Room", "display": TV,
                    "sources": [ATV, SH_REM, SH_CAST, TV, "media_player.marantz_sr5014"],
                    "inputs": {ATV: "HDMI 2"},
                    "avswitch": {"entity": "media_player.marantz_sr5014", "inputs": {SH_REM: "Blu-ray"}}},
    "office": {"committed": True, "name": "Office", "sources": ["media_player.x"], "audio": ["media_player.s"]},
    "den": {"committed": False, "display": "media_player.den_tv", "sources": ["media_player.den_box"]},
}}
check("the one source with no input anywhere is named, with its room",
      swi(proj), [{"room": "Living Room", "entity": SH_CAST}])
check("  …a display input counts, an AV-switch input counts, the display itself and the AV switch never need one",
      [x["entity"] for x in swi(proj)] == [SH_CAST])
check("  …a music room (no display) has no routes to judge; an uncommitted room is not judged",
      swi({"areas": {k: v for k, v in proj["areas"].items() if k != "living_room"}}), [])
check("  …a clean project passes", swi({"areas": {"lr": {"committed": True, "display": TV, "sources": [ATV], "inputs": {ATV: "HDMI 1"}}}}), [])
check("  …an empty or missing project is nothing", (swi({}), swi(None)), ([], []))
SRV = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
cp = SRV[SRV.find("def _commit_project("):SRV.find("\ndef ", SRV.find("def _commit_project(") + 1)]
check("the save door refuses a source with no input, 409, naming it",
      "_noin = project.sources_without_input(_proj_body)" in cp and 'return 409, {"error": "a source has no input assigned",' in cp
      and '"no_input": _noin}' in cp)
check("  …AFTER the twin fold (a folded half is never the reason) and BEFORE anything is written",
      cp.find("heal_twins") < cp.find("sources_without_input") < cp.find("capture_anchors") < cp.find("project.save("))

print()
if FAIL:
    print("FAILED %d: %s" % (len(FAIL), FAIL)); sys.exit(1)
print("%d checks passed" % PASS)
