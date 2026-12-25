"""A PERSON'S OWN APPLE MUSIC — register 843 (music design stage 7; Dave 13 Oct 18:12 "yes okay").
Run: python3 tests/apple_music_personal_bench.py

DRIVEN: the real applemusic and speakermusic code with Apple stood in by its own answer shapes (/me/library/…,
/me/recommendations, the Music-User-Token header). The sign-in itself happens in the ProOS app (Apple's StoreKit) —
a MANUAL GATE on Dave's iPhone/iPad, then his own library read on the box.
"""
import io
import json
import os
import sys
import tempfile
import time
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_amp_")

from proos import applemusic as AM  # noqa: E402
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


import base64  # noqa: E402


def tok(exp):
    b = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip("=")  # noqa: E731
    return b({"alg": "ES256", "kid": "K55WJWFRSD"}) + "." + b({"iss": "TEAM", "exp": exp}) + ".sig"


AM.save_token(tok(time.time() + 86400 * 100))
SENT, ANSWERS, REFUSE = [], {}, set()


class Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def urlopen(req, timeout=None):
    SENT.append((req.full_url, req.headers.get("Music-user-token")))
    for k in REFUSE:
        if k in req.full_url:
            raise urllib.error.HTTPError(req.full_url, 401, "no", {}, None)
    for k, v in ANSWERS.items():
        if k in req.full_url:
            return Resp(json.dumps(v).encode())
    return Resp(b'{"data": []}')


AM.urllib.request.urlopen = urlopen


def lib(kind, lid, name, cat=None):
    a = {"name": name, "artwork": {"url": "https://x/{w}x{h}.jpg"}}
    if cat:
        a["playParams"] = {"catalogId": cat}
    return {"id": lid, "type": kind, "attributes": a}


check("1 · nobody signed in yet; the home can offer the sign-in (its token is good)", AM.person_status("dave"),
      {"signed_in": False, "since": None, "can_sign_in": True})
check("1 · the developer token is handed out only while good", AM.developer_token() is not None, True)
st = AM.save_person("dave", "USER-TOKEN-0123456789abcdef")
check("1 · Dave's sign-in kept for Dave only — never said for anyone else", [st["signed_in"], AM.person_status("ryan")["signed_in"]], [True, False])
check("1 · the file is Core's own, readable by Core alone", oct(os.stat(AM.PEOPLE_PATH).st_mode & 0o777), "0o600")

ANSWERS["/me/library/recently-added"] = {"data": [lib("library-albums", "l.AAA", "21")]}
ANSWERS["/me/library/playlists/p.123/tracks"] = {"data": [lib("library-songs", "i.1", "Hello", "1544"), lib("library-songs", "i.2", "My Upload")]}
ANSWERS["/me/library/playlists"] = {"data": [lib("library-playlists", "p.123", "Dave's Mix")]}
ANSWERS["/me/library/albums"] = {"data": [lib("library-albums", "l.AAA", "21")]}
ANSWERS["/me/recommendations"] = {"data": [{"id": "6-27s5hU6azhJY", "attributes": {"title": {"stringForDisplay": "Made for You"}},
                                            "relationships": {"contents": {"data": [lib("playlists", "pl.pm-1", "Favourites Mix"),
                                                                                    lib("stations", "ra.1", "Dave's Station")]}}}]}
home = AM.my_home("USER-TOKEN-0123456789abcdef", "au")
check("2 · Dave's own shelves in Apple's own words and order", [h["title"] for h in home],
      ["Recently Added", "Your Playlists", "Your Albums", "Made for You"])
check("2 · every request for them carries his own sign-in", all(u for (url, u) in SENT if "/me/" in url), True)
check("2 · his library playlist opens as his; a station (not playable song by song) is left out",
      [home[1]["items"][0]["id"], [i["title"] for i in home[3]["items"]]], ["apple:lplaylists:p.123", ["Favourites Mix"]])
songs = AM.tracks("apple:lplaylists:p.123", "au", user="USER-TOKEN-0123456789abcdef")
check("3 · his playlist's songs become catalogue songs (what the speaker plays); an upload with no catalogue id is left out",
      [c["id"] for c in songs], ["apple:songs:1544"])
try:
    AM.tracks("apple:lplaylists:p.123", "au")
    got = None
except AM.AppleMusicError as e:
    got = str(e)
check("3 · someone's own playlist without their sign-in says so — never someone else's", "signed in" in (got or ""), True)

S._CLIENT["c"] = None
S._session = lambda sp, sid, a=None, tz=None: {"account": type("A", (), {"serial_number": 3})()}
ANSWERS["/charts"] = {"results": {"playlists": [{"name": "Top Playlists", "data": [lib("playlists", "pl.1", "Hits")]}]}}
with S.as_person("dave"):
    h = S.home(object(), 204)
check("4 · Apple Music's home for Dave: his own shelves first, then Apple's charts", [h["signed_in"], h["sections"][0]["title"], h["sections"][-1]["title"]],
      [True, "Recently Added", "Top Playlists"])
with S.as_person("ryan"):
    h2 = S.home(object(), 204)
check("4 · for Ryan (not signed in): charts only, and it says so", [h2["signed_in"], [x["title"] for x in h2["sections"]]], [False, ["Top Playlists"]])
check("4 · outside a request nobody's own Apple Music is used", S._apple_user(), None)
REFUSE.add("/me/library/recently-added")
try:
    AM.my_home("USER-TOKEN-0123456789abcdef", "au")
    got = None
except AM.AppleMusicError as e:
    got = str(e)
check("5 · Apple refusing his sign-in is said plainly: sign in again", "sign in again" in (got or ""), True)
check("6 · signing out forgets it", AM.clear_person("dave")["signed_in"], False)
src = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
check("7 · Core: status and developer token for signed-in people; keep and forget a sign-in; whose Apple Music around home/open/play",
      ['["speakers", "apple", "developer-token"]' in src, '["speakers", "apple", "me", "signout"]' in src,
       src.count("_spm0.as_person(") >= 3], [True, True, True])

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
