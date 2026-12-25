"""A SPEAKER'S FAVOURITES ARE NOT APPS — register 1824.
Run: python3 tests/a_speakers_favourites_are_not_apps_bench.py

READ ON DAVE'S BOX, 9 Dec 2026 19:27 (Core 1.0.1835): App Tiles listed 48 names as missing a tile. 26 of them came ONLY from
Sonos speakers' source lists — "80s Mix", "Dave's Tunes", "Bec's Top 100", "3AW 693 AM News Talk", "Gold 104.3 FM",
"Deep of You (feat. Marlo Rex)" … A speaker's source list is its favourites and stations, not apps. They cluttered
App Tiles and were reported to ProOS Connect as wanted (only the first 50 are sent — real apps can be pushed off the end).
Dave, 19:25: "Yes and yes" (take them out, as its own build).
THE RULE: the source list of a speaker ProOS plays music through (the registry's own word for what it is — never its
name) is not read as apps. A TV's or a streaming box's list still is. The home's music SERVICES are still counted (1822).
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import tempfile  # noqa: E402
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_fav_")
SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  got " + repr(got)[:300])


src = re.search(r"def _site_app_names\(\):.*?\n    return sorted\(names\)\n", SRV, re.S).group(0)
REG = [{"entity_id": "media_player.office", "platform": "sonos"}, {"entity_id": "media_player.den", "platform": "heos"},
       {"entity_id": "media_player.tv", "platform": "apple_tv"}, {"entity_id": "media_player.shield", "platform": "androidtv_remote", "config_entry_id": "c1"}]
STATES = [{"entity_id": "media_player.office", "attributes": {"source_list": ["80s Mix", "Dave’s Tunes", "TV"]}},
          {"entity_id": "media_player.den", "attributes": {"source_list": ["Gold 104.3 FM"]}},
          {"entity_id": "media_player.tv", "attributes": {"source_list": ["Netflix", "Infuse"]}},
          {"entity_id": "light.x", "attributes": {"source_list": ["nope"]}}]


class C:
    def __init__(self, reg):
        self._reg = reg

    def entity_registry(self):
        if self._reg is None:
            raise OSError("registry unreachable")
        return self._reg


def run(reg):
    ns = {"_all_states": lambda c: STATES, "_client": C(reg), "_ATV_DOMAINS": ("androidtv_remote",),
          "_atv_apps_of": lambda entry: {"com.x": "Kodi"} if entry == "c1" else {}}
    exec(src, ns)
    return ns["_site_app_names"]()


got = run(REG)
check("a speaker's favourites and stations are not counted as apps (Sonos and HEOS alike)", [n for n in got if n in ("80s Mix", "Dave’s Tunes", "TV", "Gold 104.3 FM")], [])
# RE-PINNED, register 1828: music services are no longer counted here at all (their tiles come from Sonos's list).
check("a TV's apps still are, and an Android box's", got, ["Infuse", "Kodi", "Netflix"])
check("it is decided by what the registry says the device is, through the one rule for a music speaker", "_spm0.can_speak(e)" in src and not re.search(r"['\"]sonos['\"]|['\"]heos['\"]", src))
check("if the registry cannot be read, nothing is dropped by guess: the lists are read as before", run(None), ["80s Mix", "Dave’s Tunes", "Gold 104.3 FM", "Infuse", "Netflix", "TV"])
check("the two roads that use the list are unchanged", "_appart.audit(_site_app_names())" in SRV and "_ts_boot.report_wanted(_site_app_names())" in SRV)
print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
