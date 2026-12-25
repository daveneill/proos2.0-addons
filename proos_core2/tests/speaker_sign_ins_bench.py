"""SIGN-INS OF PROOS'S OWN, AND A SERVICE SHOWS ONLY WHEN IT ANSWERS — registers 768, 775–778.
Run: python3 tests/speaker_sign_ins_bench.py

Read on the box (775): Pandora refuses the household's stored sign-in to ProOS ("AuthTokenExpired: Failed to reauth
device id"), though the speaker plays it. Proven from the Mac (776/777): the person signs in on Pandora's own page
(the library's link flow), ProOS's own sign-in browses (0.7 s) and searches (0.3 s), and the speaker plays what it finds
with the household's account (PLAYING 5.8 s); nothing written to the speaker. Dave (768): a service shows only when it
answers; (12 Oct 09:31) "I want any signins to be on both". DRIVEN: the real speakermusic with the library stood in, in
the shapes read on the box. The sign-in itself on the box is a MANUAL GATE.
"""
import json
import os
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_links_")

from proos import speakermusic as S  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Acct:
    def __init__(self, sid, serial, nick="", token="", key=""):
        self.service_id, self.serial_number, self.nickname, self.token, self.key = sid, serial, nick, token, key


HOUSEHOLD = [Acct(303, 1), Acct(12, 2, "Dave", "spot-tok", "k"), Acct(236, 4, "dave@x", "household-tok", "household-key"),
             Acct(204, 3, "Dave", "t")]
NAMES = {303: "Sonos Radio", 12: "Spotify", 236: "Pandora", 204: "Apple Music"}
AUTH = {"Sonos Radio": "Anonymous", "Spotify": "AppLink", "Pandora": "AppLink", "Apple Music": "AppLink"}
ASKED = []


class Item:
    def __init__(self, title):
        self.item_id, self.title, self.can_browse = title, title, True


class Res:
    def __init__(self, items):
        self.items = items


class Browser:
    def __init__(self, name, account=None, device=None, time_zone=None):
        self.name, self.account = name, account

    def get_metadata(self, *a, **k):
        ASKED.append((self.name, self.account.token))
        if self.name == "Pandora" and self.account.token == "household-tok":
            raise RuntimeError("Client.AuthTokenExpired: Failed to reauth device id (HTTP 200)")
        if self.name == "Pandora" and self.account.token == "own-tok":
            self.account.token, self.account.key = "own-tok-renewed", "own-key-renewed"   # the service renews it
        return Res([Item("My Stations")])


class Link:
    standalone_supported, show_link_code, link_code = True, False, "A6CD8D65"
    registration_url = "https://www.pandora.com/sonosactivation?activation_code=A6CD8D65&need_account=false"


class Cred:
    auth_token, private_key, nickname = "own-tok", "own-key", "dave@x"


SIGNED = {"done": False}


class Manager:
    def __init__(self, name, device=None):
        self.name = name

    def begin_link(self):
        return Link()

    def get_device_auth_token(self, link):
        if not SIGNED["done"]:
            raise RuntimeError("Pandora getDeviceAuthToken failed: NOT_LINKED_RETRY")
        return Cred()


class MS:
    def __init__(self, name, device=None):
        self.auth_type = AUTH.get(name, "Anonymous")


mods = {"soco": types.ModuleType("soco"), "soco.music_services": types.ModuleType("soco.music_services"),
        "soco.music_services.browser": types.ModuleType("soco.music_services.browser"),
        "soco.music_services.onboarding": types.ModuleType("soco.music_services.onboarding"),
        "soco.music_services.music_service": types.ModuleType("soco.music_services.music_service")}
mods["soco.music_services.browser"].MusicServiceBrowser = Browser
mods["soco.music_services.onboarding"].MusicServiceAccountManager = Manager
mods["soco.music_services.music_service"].MusicService = MS
sys.modules.update(mods)


class Sp:
    household_id = "Sonos_HH"


S.accounts_of = lambda sp: (HOUSEHOLD, "kept")
S.service_names = lambda sp: NAMES
from proos import applemusic as _am  # noqa: E402
_am.ready = lambda: False
sp = Sp()

r = S.services(sp)
check("1 · DAVE'S RULING (768) on Sonos: only services that ANSWER are offered — Pandora (refused to ProOS) and Apple "
      "(no token) are not", [x["service"] for x in r["services"]], ["Sonos Radio", "Spotify"])
check("1 · …each not offered is named with why, in the service's own words",
      sorted(r["not_shown"]), ["Apple Music needs the installer's Apple token (Pro › Tech Tools › Assist)",
                               "Pandora didn't answer (Client.AuthTokenExpired: Failed to reauth device id (HTTP 200))"])
check("1 · Pandora can be signed in on its own page, so it is offered to CONNECT; Apple (sign-in only from the Sonos phone app) is not",
      [x["service"] for x in r["connect"]], ["Pandora"])
n = len(ASKED)
S.services(sp)
check("1 · the answers are kept a while — not asked again on every page open", len(ASKED) - n, 0)
S._ANSWERED.clear()

c = S.connect_begin(sp, 236)
check("2 · Connect gives the service's OWN sign-in page — the person signs in there; ProOS never sees a password",
      (c["service"], c["url"].startswith("https://www.pandora.com/sonosactivation"), c["code"]), ("Pandora", True, None))
w = S.connect_finish(sp, 236)
check("2 · asked before the person has signed in: waiting, said so — nothing kept",
      (w["ok"], w["waiting"], os.path.exists(S.LINKS_PATH)), (False, True, False))
SIGNED["done"] = True
f = S.connect_finish(sp, 236)
check("2 · once signed in: ProOS's own sign-in kept on the box for the household's FIRST-ADDED Pandora account",
      (f["ok"], sorted(json.load(open(S.LINKS_PATH))["Sonos_HH"]["236"].keys())), (True, ["4"]))
try:
    S.connect_begin(sp, 204)
    got = None
except S.SpeakerMusicError as e:
    got = "own app" in str(e)
check("2 · Apple Music can't be connected from here — said plainly", got, True)

r = S.services(sp)
check("3 · Pandora now ANSWERS with ProOS's own sign-in and is offered, marked as ProOS's own; nothing left to connect",
      ([(x["service"], x.get("own_sign_in")) for x in r["services"]], r["connect"]),
      ([("Sonos Radio", False), ("Spotify", False), ("Pandora", True)], []))
check("3 · the household's own account is untouched — ProOS's sign-in is used in a copy",
      (HOUSEHOLD[2].token, HOUSEHOLD[2].key), ("household-tok", "household-key"))
check("3 · …and the speaker still plays with the household's account (the copy keeps its serial — sn=4, as played on the box)",
      S.with_own_sign_in("Sonos_HH", HOUSEHOLD[2]).serial_number, 4)
check("3 · the service renewed ProOS's sign-in while answering — the renewed one is kept, so a restart doesn't hold a spent one",
      json.load(open(S.LINKS_PATH))["Sonos_HH"]["236"]["4"]["token"], "own-tok-renewed")
check("3 · the sign-in is never sent back out — services() carries no token",
      "own-tok" in json.dumps(r) or "household-tok" in json.dumps(r), False)

# READ · routes, the page, the reset
srv = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
i = srv.index('if parts[:3] == ["speakers", "music", "connect"]')
check("READ · the connect routes are a household power (any signed-in person — Dave: 'on both'), not installer-only",
      "installer access required" in srv[i:i + 1600], False)
check("READ · a factory reset wipes ProOS's own sign-ins", '"speaker_links.json"' in srv[srv.index("apple_music_token.json\","):][:400], True)
dash = open(os.path.join(ROOT, "apps", "dashboard.html"), encoding="utf-8").read()
pro = open(os.path.join(ROOT, "apps", "pro.html"), encoding="utf-8").read()
check("READ · Connect is on BOTH the homeowner's Music page and Pro (Dave, 12 Oct 09:31)",
      ("/speakers/music/connect" in dash, "/speakers/music/connect" in pro), (True, True))

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
