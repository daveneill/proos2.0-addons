"""A SERVICE'S LISTS OPEN AND PLAY — register 833 (seen on the box, Dave 13 Oct 16:40: Spotify › Your Music › Songs and
Albums answered "Spotify items of type 'tracklist' cannot be played directly; browse into the item").
Run: python3 tests/service_lists_open_bench.py

READ ON THE BOX FIRST (through Core, the Office Sonos): Songs = trackList, Albums = albumList, both marked by Spotify as not
browsable but playable; opened anyway they answer 377 tracks and 23 albums. DRIVEN: the real card() and play() with the
library's own item model (soco's MusicServiceBrowseItem) and the service stood in.
"""
import os
import sys
import tempfile
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_lists_"))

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


class Item:
    """The library's own item shape: can_browse is kind == mediaCollection."""
    def __init__(self, item_id, title, kind, item_type, raw=None):
        self.item_id, self.title, self.kind, self.item_type = item_id, title, kind, item_type
        self.artist, self.album_art_uri, self.raw = "", "", raw or {}

    @property
    def can_browse(self):
        return self.kind == "mediaCollection"


SONGS = Item("your_songs", "Songs", "mediaMetadata", "trackList", {"canPlay": "true"})
ALBUMS = Item("your_albums", "Albums", "mediaMetadata", "albumList", {"canPlay": "true"})
PLAYLISTS = Item("playlists", "Playlists", "mediaCollection", "container")
TRACK = Item("t:1", "All I Want", "mediaMetadata", "track")
STATION = Item("st:1", "Triple M", "mediaMetadata", "station.broadcast")
RADIO_TL = Item("r:1", "Sonos Radio show", "mediaMetadata", "trackList.program")

check("1 · Songs (a trackList Spotify marks not browsable) opens", S.card(SONGS)["open"], True)
check("1 · Albums (an albumList) opens", S.card(ALBUMS)["open"], True)
check("1 · a real container still opens; a track, a station and a Sonos Radio program (trackList.program) do not",
      [S.card(PLAYLISTS)["open"], S.card(TRACK)["open"], S.card(STATION)["open"], S.card(RADIO_TL)["open"]],
      [True, False, False, False])

KIDS = {"your_songs": [Item("t:%d" % n, "Song %d" % n, "mediaMetadata", "track") for n in range(3)],
        "your_albums": [Item("a:1", "21", "mediaCollection", "album")]}


class Br:
    def get_metadata(self, it, count=100):
        return type("R", (), {"items": KIDS[it.item_id]})()


SESSION = {"br": Br(), "items": {"your_songs": SONGS, "your_albums": ALBUMS}, "lock": threading.Lock()}
S._session = lambda sp, sid, acct=None, tz=None: SESSION
PREPPED = []
S.prepare = lambda br, t: (PREPPED.append(t.item_id) or ("x-sonos-spotify:%s?sid=12" % t.item_id, "<m/>"))
PLAYED = []
S._queue_play = lambda sp, s, tracks, prep, title, wait_s: (PLAYED.append([t.item_id for t in tracks]) or {"ok": True, "title": title})
r = S.play(object(), 12, "your_songs")
check("2 · playing Songs plays what is in it — never asks the library to play the list itself",
      [r["ok"], PLAYED[-1], "your_songs" in PREPPED], [True, ["t:0", "t:1", "t:2"], False])
try:
    S.play(object(), 12, "your_albums")
    got = None
except S.SpeakerMusicError as e:
    got = str(e)
check("2 · Albums holds albums, not songs → said plainly: open it to choose", "open it to choose" in (got or ""), True)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
