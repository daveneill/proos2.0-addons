"""ADD TO SONOS FAVOURITES — register 841 (Dave 13 Oct 18:12 "yes okay" to a proof on the Office).
Run: python3 tests/sonos_add_favourite_bench.py

DRIVEN: the real add_favourite with the speaker stood in by its own answers — CreateObject on FV:2 returning the new
favourite's ObjectID (the Sonos app's own call, as captured), and its favourites list read back. A real add on the Office
is the MANUAL GATE (then seen in the Sonos app, and removed there).
"""
import os
import sys
import tempfile
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_fav_"))

from proos import speakermusic as S  # noqa: E402
from proos import heosmusic as H  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Item:
    def __init__(self, item_id, title, kind, item_type):
        self.item_id, self.title, self.kind, self.item_type = item_id, title, kind, item_type
        self.artist, self.album_art_uri, self.raw = "", "", {}

    @property
    def can_browse(self):
        return self.kind == "mediaCollection"


class Fav:
    def __init__(self, item_id):
        self.item_id = item_id


class Speaker:
    def __init__(self, answer="FV:2/41", listed=True):
        self.sent, self.favs = [], [Fav("FV:2/16")]
        me = self

        class CD:
            def CreateObject(self, args):
                me.sent.append(dict(args))
                if listed and answer.startswith("FV:2/"):
                    me.favs.append(Fav(answer))
                return {"ObjectID": answer, "Result": ""}

        class Lib:
            def get_sonos_favorites(self, complete_result=False):
                return list(me.favs)
        self.contentDirectory, self.music_library = CD(), Lib()


SONG = Item("spotify:track:39uLYY", "Poison Tree", "mediaMetadata", "track")
SONG.album_art_uri = "https://i.scdn.co/image/ab67616d0000b273abc?x=1&y=2"
PL = Item("spotify:playlist:37i9dQ", "Chill House", "mediaCollection", "playlist")
ALB = Item("spotify:album:1Abc", "21", "mediaCollection", "album")
FOLDER = Item("yourmusic_root", "Your Music", "mediaCollection", "collection")
acct = type("A", (), {"udn": "SA_RINCON3079_X_#Svc3079-0-Token", "serial_number": 2})()
br = type("B", (), {"account": acct, "music_service": None})()
S._session = lambda sp, sid, a=None, tz=None: {"br": br, "lock": threading.Lock(),
                                                "items": {SONG.item_id: SONG, PL.item_id: PL, ALB.item_id: ALB, FOLDER.item_id: FOLDER}}
S.prepare = lambda b, t: ("x-sonos-spotify:%s?sid=12&flags=8232&sn=2" % t.item_id.replace(":", "%3a"), "<DIDL-Lite><item></item></DIDL-Lite>")   # register 847: shaped like the library's (a closing </item>)
S.service_names = lambda sp: {12: "Spotify"}
# the library's escaping, stood in exactly as soco 97dba03 writes it (the Mac's gate has no soco; the box does)
S._escape_id = lambda i: (str(i).replace(":", "%3a").replace("/", "%2f").replace("?", "%3f").replace("=", "%3d").replace("&", "%26").replace("#", "%23"))

sp = Speaker()
r = S.add_favourite(sp, 12, SONG.item_id)
el = sp.sent[-1]["Elements"]
check("1 · a song: the speaker's own CreateObject on FV:2, in the Sonos app's shape",
      [sp.sent[-1]["ContainerID"], "<r:type>instantPlay</r:type>" in el, "<r:description>Spotify</r:description>" in el,
       "object.itemobject.item.sonos-favorite" in el], ["FV:2", True, True, True])
check("1 · …with the library's own address, and its metadata escaped inside r:resMD",
      ['protocolInfo="x-sonos-spotify:*:*:*">x-sonos-spotify:spotify%3atrack%3a39uLYY?sid=12&amp;flags=8232&amp;sn=2</res>' in el,
       "<r:resMD>&lt;DIDL-Lite&gt;&lt;item&gt;" in el and "&lt;/item&gt;&lt;/DIDL-Lite&gt;</r:resMD>" in el], [True, True])
check("847 · the favourite carries the item's own picture — on the favourite and inside its metadata",
      ['<upnp:albumArtURI>https://i.scdn.co/image/ab67616d0000b273abc?x=1&amp;y=2</upnp:albumArtURI><res' in el,
       "&lt;upnp:albumArtURI&gt;https://i.scdn.co/image/ab67616d0000b273abc?x=1&amp;amp;y=2&lt;/upnp:albumArtURI&gt;&lt;/item&gt;" in el], [True, True])
check("1 · said added only with the speaker's new favourite, found in its own list", [r["ok"], r["favourite_id"]], [True, "FV:2/41"])
S.add_favourite(Speaker(), 12, PL.item_id)
sp2 = Speaker(); S.add_favourite(sp2, 12, PL.item_id); e2 = sp2.sent[-1]["Elements"]
check("2 · a playlist: the container address the library's share-link plugin uses, with this account's descriptor",
      ["x-rincon-cpcontainer:1006206cspotify%3aplaylist%3a37i9dQ" in e2, "object.container.playlistContainer" in e2,
       "SA_RINCON3079_X_#Svc3079-0-Token" in e2], [True, True, True])
sp3 = Speaker(); S.add_favourite(sp3, 12, ALB.item_id)
check("2 · an album: the album container address", "x-rincon-cpcontainer:1004206cspotify%3aalbum%3a1Abc" in sp3.sent[-1]["Elements"], True)
for spk, what, words in ((Speaker(answer=""), SONG, "didn't make"), (Speaker(listed=False), SONG, "isn't in its favourites"),
                         (Speaker(), FOLDER, "open it and choose")):
    try:
        S.add_favourite(spk, 12, what.item_id)
        got = None
    except S.SpeakerMusicError as e:
        got = str(e)
    check("3 · NOT said added: %s" % words, words in (got or ""), True)
try:
    H.add_favourite(None, 12, "x")
    got = None
except S.SpeakerMusicError as e:
    got = str(e)
check("4 · HEOS says plainly it only adds a playing station (its own app)", "station" in (got or ""), True)
src = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
check("5 · Core serves it as a household power, like the queue", 'parts == ["speakers", "music", "favourites", "add"]' in src, True)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
