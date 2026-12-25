"""THE SPEAKER'S OWN PLAYLISTS — register 828 (Dave 13 Oct 15:08 "go 3"; queue build 3, scoped in 781).
Run: python3 tests/speaker_playlists_bench.py

DRIVEN: the real speakermusic (Sonos) and heosmusic (HEOS) playlist calls, with the speaker stood in by its own
command shapes — Sonos AddURIToSavedQueue / SaveQueue / the library's playlist search (UpdateID, TotalMatches), and the
HEOS CLI's browse sid 1025 and player/save_queue as pyheos 1.0.6 sends them. A real add on Dave's speakers is a MANUAL GATE.
"""
import os
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_pl_"))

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
    def __init__(self, item_id, title, can_browse=False):
        self.item_id, self.title, self.can_browse = item_id, title, can_browse


class Speaker:
    """A Sonos speaker's own playlist answers."""
    def __init__(self, take=True):
        self.lists = {"SQ:1": ["a"], "SQ:2": []}
        self.titles = {"SQ:1": "Dinner", "SQ:2": "Workout"}
        self.update, self.take, self.sent, self.queue = 7, take, [], ["q1", "q2"]
        me = self

        class Lib:
            def _music_lib_search(self, pid, start, n):
                return {"UpdateID": str(me.update), "TotalMatches": str(len(me.lists[pid]))}, None

        class AV:
            def AddURIToSavedQueue(self, args):
                d = dict(args)
                me.sent.append(d)
                if me.take and d["UpdateID"] == str(me.update):
                    me.lists[d["ObjectID"]].append(d["EnqueuedURI"])
                    me.update += 1
                return {"NewUpdateID": str(me.update)}
        self.music_library, self.avTransport = Lib(), AV()

    def get_sonos_playlists(self, complete_result=False):
        return [Item(k, v) for k, v in self.titles.items()]

    def create_sonos_playlist(self, title):
        k = "SQ:%d" % (len(self.lists) + 1)
        self.lists[k], self.titles[k] = [], title
        return Item(k, title)

    def create_sonos_playlist_from_queue(self, title):
        k = "SQ:%d" % (len(self.lists) + 1)
        self.lists[k], self.titles[k] = list(self.queue), title
        return Item(k, title)

    def get_queue(self, max_items=100):
        return self.queue[:max_items]


ALBUM = Item("album:1", "Rumours", can_browse=True)
SONGS = [Item("t:%d" % n, "Song %d" % n) for n in range(3)]


class Br:
    def get_metadata(self, it, count=100):
        return type("R", (), {"items": SONGS})()


SESSION = {"br": Br(), "items": {"album:1": ALBUM, "t:0": SONGS[0]}, "lock": threading.Lock()}
S._session = lambda sp, sid, acct=None, tz=None: SESSION
S.prepare = lambda br, t: ("x-sonos-http:%s.mp4?sid=12" % t.item_id, "<meta/>")

sp = Speaker()
check("1 · Sonos: the speaker's own playlists, and it can add, create and save the queue",
      S.playlists(sp), {"playlists": [{"id": "SQ:1", "title": "Dinner"}, {"id": "SQ:2", "title": "Workout"}],
                        "can_add": True, "can_create": True, "can_save_queue": True})
r = S.add_to_playlist(sp, 12, "t:0", "SQ:1")
check("2 · one song added with the speaker's own update number; said from the playlist's own count, read back",
      [r["ok"], r["added"], r["holds"], sp.sent[0]["UpdateID"], sp.sent[0]["ObjectID"], sp.sent[0]["AddAtIndex"]],
      [True, 1, 2, "7", "SQ:1", 4294967295])
r = S.add_to_playlist(sp, 12, "album:1", "SQ:2")
t0 = time.time()
while len(sp.lists["SQ:2"]) < 3 and time.time() - t0 < 3:
    time.sleep(0.02)
check("2 · an album: the first track confirmed, the rest follow in order, each with the newest update number",
      [r["added"], r["more"], sp.lists["SQ:2"]],
      [1, 2, ["x-sonos-http:t:%d.mp4?sid=12" % n for n in range(3)]])
r = S.add_to_playlist(sp, 12, "t:0", None, "Road Trip")
check("3 · a new playlist is made by the speaker, then added to", [r["ok"], sp.titles[r["playlist_id"]], r["holds"]],
      [True, "Road Trip", 1])
for args, words in (((12, "t:0", None, " "), "needs a name"),):
    try:
        S.add_to_playlist(sp, *args)
        got = None
    except S.SpeakerMusicError as e:
        got = str(e)
    check("3 · a new playlist with no name is refused in plain words", words in (got or ""), True)
sp2 = Speaker(take=False)
try:
    S.add_to_playlist(sp2, 12, "t:0", "SQ:1")
    got = None
except S.SpeakerMusicError as e:
    got = str(e)
check("4 · the speaker answers but the playlist's count didn't move → NOT said to be added", "didn't add it" in (got or ""), True)
S.prepare = lambda br, t: ("x-sonosapi-radio:ST:1?sid=236", "<meta/>")
try:
    S.add_to_playlist(Speaker(), 12, "t:0", "SQ:1")
    got = None
except S.SpeakerMusicError as e:
    got = str(e)
check("4 · a station can't go in a playlist — said, nothing sent", "station" in (got or ""), True)
r = S.save_queue(sp, "Tonight")
check("5 · Sonos: Save Queue as Playlist — the speaker's own SaveQueue, said from the new playlist's own count",
      [r["ok"], r["holds"], sp.titles[r["playlist_id"]]], [True, 2, "Tonight"])
sp.queue = []
try:
    S.save_queue(sp, "Empty")
    got = None
except S.SpeakerMusicError as e:
    got = str(e)
check("5 · an empty queue isn't saved", "empty" in (got or ""), True)

# ── HEOS ──
SENT, LISTS, QUEUE = [], [{"cid": "101", "name": "Dinner"}], [{"queue_id": 1}]


def cli(host, cmd, timeout=12, connect_to=None):
    SENT.append(cmd)
    if cmd.startswith("browse/browse?sid=1025"):
        return {}, list(LISTS)
    if cmd.startswith("player/save_queue"):
        name = cmd.split("name=", 1)[1].replace("%26", "&").replace("%3D", "=").replace("%25", "%")
        LISTS.append({"cid": str(100 + len(LISTS) + 1), "name": name})
        return {}, None
    raise AssertionError(cmd)


H.cli = cli
H._queue_raw = lambda sp: list(QUEUE)
hp = type("HP", (), {"host": "10.0.0.5", "pid": -5})()
check("6 · HEOS: its own playlists (source 1025); it can't add one song, it can save the queue",
      H.playlists(hp), {"playlists": [{"id": "101", "title": "Dinner"}], "can_add": False, "can_create": False,
                        "can_save_queue": True})
try:
    H.add_to_playlist(hp, 12, "x")
    got = None
except S.SpeakerMusicError as e:
    got = str(e)
check("6 · asking HEOS to add one song is refused in plain words (it has no such command)", "can't add one song" in (got or ""), True)
r = H.save_queue(hp, "Rock & Roll")
check("7 · HEOS: the queue saved with the player's own command, the name quoted the library's way, confirmed in its list",
      [r["ok"], [c for c in SENT if c.startswith("player/")]], [True, ["player/save_queue?pid=-5&name=Rock %26 Roll"]])
QUEUE.clear()
try:
    H.save_queue(hp, "Empty")
    got = None
except S.SpeakerMusicError as e:
    got = str(e)
check("7 · an empty HEOS queue isn't saved", "empty" in (got or ""), True)

src = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
check("8 · Core serves the list and the two actions (household power, like the queue)",
      ['parts == ["speakers", "music", "playlists"]' in src, 'parts[3] in ("add", "save_queue")' in src], [True, True])

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
