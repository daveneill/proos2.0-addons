"""THE SPEAKER'S OWN MUSIC ON HEOS — music design stage 5, registers 766–768.
Run: python3 tests/heos_speaker_music_bench.py

Read on Dave's Marantz before building (766, 767): the platform's HEOS integration lists the services,
browses and plays (an address Core builds in the platform's own form plays — Triple M Radio, 9 s); it
cannot search (search_media → HTTP 500), so search goes to the player's own interface. Dave's ruling
(768): a service shows only when signed in AND it gives something to play — Tidal and Deezer are flagged
signed in on his Marantz yet answer nothing. DRIVEN: the real heosmusic with the platform's browse, its
play and the player's interface stood in, in the shapes read on the box. On the box: a MANUAL GATE.
"""
import json
import os
import socket
import sys
import tempfile
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_heos_")

from proos import heosmusic as H     # noqa: E402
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


def src(sid, name, available="True"):
    return {"title": name, "media_class": "directory", "can_expand": True, "can_play": False,
            "media_content_id": "heos://media/%d/music_service?%s" % (sid, urllib.parse.urlencode(
                {"name": name, "image_url": "", "available": available, "service_username": "someone"}))}


def folder(sid, name):
    return {"title": name, "media_class": "directory", "can_expand": True, "can_play": False,
            "media_content_id": "heos://media/%d/container?%s" % (sid, urllib.parse.urlencode(
                {"name": name, "image_url": "", "playable": "False", "browsable": "True", "container_id": name}))}


def station(sid, name, mid):
    return {"title": name, "media_class": "track", "can_expand": False, "can_play": True, "thumbnail": "http://logo/%s.png" % mid,
            "media_content_id": "heos://media/%d/station?%s" % (sid, urllib.parse.urlencode(
                {"name": name, "image_url": "", "playable": "True", "browsable": "False", "media_id": mid}))}


# The platform's browse, as read on the box (767): TuneIn has folders with stations; Tidal and Deezer are
# flagged available but every folder is EMPTY; SiriusXM isn't signed in; Favorites is a HEOS source.
ROOT_NODE = {"children": [src(1, "Pandora"), src(3, "TuneIn"), src(5, "Deezer"), src(10, "Tidal"), src(8, "SiriusXM", "False"),
                          {"title": "Favorites", "media_content_id": "heos://media/1028/heos_service?name=Favorites&image_url=&available=True",
                           "can_expand": True},
                          {"title": "My media", "media_content_id": "media-source://media_source", "can_expand": True}]}
TREE = {}
for s in ROOT_NODE["children"][:4]:
    TREE[s["media_content_id"]] = {"children": []}
t_local, t_trend = folder(3, "Local Radio"), folder(3, "Trending")
TREE[ROOT_NODE["children"][1]["media_content_id"]] = {"children": [t_local, t_trend]}
TREE[t_local["media_content_id"]] = {"children": [station(3, "Gold 104.3", "s30187"), station(3, "Triple M Radio", "s272323")]}
TREE[t_trend["media_content_id"]] = {"children": [station(3, "triple j", "s25508")]}
for sid, name in ((10, "Tidal"), (5, "Deezer")):
    f = folder(sid, "Playlists")
    TREE[[c for c in ROOT_NODE["children"] if c["title"] == name][0]["media_content_id"]] = {"children": [f]}
    TREE[f["media_content_id"]] = {"children": []}
# REGISTER 772, read on the box: Deezer's "Flow" folder lists one fixed entry, "Flow", that the player shows
# without asking Deezer — played, the Marantz stayed idle. Deezer's page is NOT empty; its search refuses.
d_flow = folder(5, "Flow")
TREE[[c for c in ROOT_NODE["children"] if c["title"] == "Deezer"][0]["media_content_id"]]["children"].insert(0, d_flow)
TREE[d_flow["media_content_id"]] = {"children": [station(5, "Flow", "flow")]}
p_az = folder(1, "A-Z")
TREE[ROOT_NODE["children"][0]["media_content_id"]] = {"children": [p_az]}
TREE[p_az["media_content_id"]] = {"children": []}
BROWSED = []


def ws_command(base, tok, t, timeout=None, **f):
    assert t == "media_player/browse_media" and f["entity_id"] == "media_player.marantz_sr5014"
    BROWSED.append(f.get("media_content_id"))
    if "media_content_id" in f and "media_content_type" not in f:
        raise RuntimeError("the platform needs both or neither")
    return ROOT_NODE if not f.get("media_content_id") else TREE.get(f["media_content_id"], {"children": []})


import proos.ha_ws as _ws  # noqa: E402
_ws.ws_command = ws_command

# The player's own interface, as it answered on the box (766/767).
SENT = []
ANSWERS = {
    "browse/get_search_criteria?sid=3": {"heos": {"result": "success", "message": "sid=3"}, "payload": [{"name": "Station", "scid": 4}]},
    "browse/get_search_criteria?sid=1": {"heos": {"result": "success", "message": "sid=1"}, "payload": []},
    "browse/get_search_criteria?sid=5": {"heos": {"result": "success", "message": "sid=5"}, "payload": [{"name": "Artist", "scid": 1}]},
}


def cli_answer(cmd):
    if cmd.startswith("browse/search?sid=3&search=triple%20m"):
        return {"heos": {"result": "success", "message": "sid=3&search=triple m&scid=4&returned=3&count=40"}, "payload": [
            {"container": "no", "mid": "s18517", "type": "station", "playable": "yes", "name": "Triple R", "image_url": "http://r.png"},
            {"container": "no", "mid": "s25508", "type": "station", "playable": "yes", "name": "triple j", "image_url": "http://j.png"},
            {"container": "no", "mid": "s272323", "type": "station", "playable": "yes", "name": "Triple M Radio", "image_url": "http://m.png"}]}
    if cmd.startswith("browse/search?sid=3&search=kiis"):
        return {"heos": {"result": "success", "message": "sid=3"}, "payload": [
            {"container": "no", "mid": "s8880", "type": "station", "playable": "yes", "name": "KIIS 101.1 %26 Pop", "image_url": ""}]}
    if cmd.startswith("browse/search?sid=3&"):
        return {"heos": {"result": "success", "message": "sid=3&returned=0&count=0"}, "payload": []}
    return ANSWERS.get(cmd, {"heos": {"result": "fail", "message": "eid=12&text=System error&syserrno=-1100"}})


class Sock:
    def __init__(self, addr, timeout=None):
        assert addr == ("192.168.8.100", 1255), addr
        self.out = []

    def settimeout(self, t):
        pass

    def sendall(self, b):
        cmd = b.decode().strip()
        assert cmd.startswith("heos://")
        SENT.append(cmd[7:])
        a = cli_answer(cmd[7:])
        self.out = [json.dumps({"heos": {"command": "x", "message": "command under process"}}).encode() + b"\r\n",
                    json.dumps(a).encode() + b"\r\n"]

    def recv(self, n):
        if self.out:
            return self.out.pop(0)
        raise socket.timeout()

    def close(self):
        pass


_real_cli = H.cli
H.cli = lambda host, command, timeout=H.CLI_TIMEOUT_S, connect_to=None: _real_cli(host, command, 2, connect_to=Sock)


class Client:
    base_url, _token = "http://supervisor/core", "t"

    def __init__(self):
        self.calls, self.state = [], {"state": "playing", "attributes": {"media_station": "Triple R", "media_album_id": "s18517", "media_source_id": 3}}
        self.after = None

    def render_template(self, tpl):
        assert "identifiers" in tpl and "media_player.marantz_sr5014" in tpl
        return "594006191"

    def entity_registry(self):
        return [{"entity_id": "media_player.marantz_sr5014", "platform": "heos"},
                {"entity_id": "media_player.office_office", "platform": "sonos"}]

    def call_service(self, d, s, eid, data=None):
        self.calls.append((d, s, eid, data))
        if (data or {}).get("enqueue") in ("next", "add", "play") and self.grows:
            self.queue.append({"queue_id": len(self.queue) + 1})
        if self.after:
            self.state = self.after

    queue = []
    grows = True

    def _req(self, m, p, b=None):
        if m == "POST" and p == "/api/services/heos/get_queue?return_response":
            return {"service_response": {"media_player.marantz_sr5014": {"queue": list(self.queue)}}}
        if m == "POST" and p in ("/api/services/heos/remove_from_queue", "/api/services/heos/move_queue_item"):
            self.calls.append(("heos", p.rsplit("/", 1)[1], b.get("entity_id"), {k: v for k, v in b.items() if k != "entity_id"}))
            return []
        assert m == "GET" and p == "/api/states/media_player.marantz_sr5014"
        return self.state


from proos import platform_entries as _pe  # noqa: E402
_pe.host_of = lambda d: "192.168.8.100" if d == "heos" else ""
H.time.sleep = lambda s: None

c = Client()
mod, sp = S.for_speaker(c, {}, "media_player.marantz_sr5014")
check("1 · a HEOS speaker goes the HEOS road; the player id is the platform's own device identifier; the address the platform's HEOS entry talks to",
      (mod is H, sp.pid, sp.host), (True, "594006191", "192.168.8.100"))
check("1 · …and the registry decides it — a Sonos still goes the Sonos road",
      (S.platform_of(c, "media_player.office_office"), S.can_speak({"entity_id": "media_player.marantz_sr5014", "platform": "heos"})), ("sonos", True))

svc = H.services(sp)
check("2 · DAVE'S RULING (768): only services signed in AND giving something to play are offered — TuneIn",
      [x["service"] for x in svc["services"]], ["TuneIn"])
check("2 · Tidal, Deezer (flagged signed in, nothing in them) and Pandora (empty here) are NOT offered, each named with why",
      sorted(x.split(" ")[0] for x in svc["not_shown"]), ["Deezer", "Pandora", "Tidal"])
check("2 · REGISTER 772: Deezer's page lists a fixed 'Flow' entry, but its search refuses — hidden, in the player's words; "
      "asked with the first title on its own page, no word invented",
      ([x for x in svc["not_shown"] if x.startswith("Deezer")], "browse/search?sid=5&search=Flow&scid=1&range=0,0" in SENT),
      (["Deezer didn't answer a search on this player (the player says: System error)"], True))
check("2 · TuneIn answered its search (asked with its own first title) — offered",
      "browse/search?sid=3&search=Gold%20104.3&scid=4&range=0,0" in SENT, True)
check("2 · a service not signed in isn't even measured; the platform's own media and HEOS sources aren't services",
      any("SiriusXM" in str(x) or "Favorites" in str(x) or "media-source" in str(x) for x in BROWSED), False)
n = len(BROWSED)
H.services(sp)
check("2 · the measurement is kept for a while (only the platform's list is read again)", len(BROWSED) - n, 1)

h = H.home(sp, 3)
check("3 · TuneIn's page is the platform's own: its folders in its order, each with its stations",
      [(x["title"], [i["title"] for i in x.get("items") or []]) for x in h["sections"]],
      [("Local Radio", ["Gold 104.3", "Triple M Radio"]), ("Trending", ["triple j"])])
check("3 · a station plays, a folder opens, the platform's art carried",
      (h["sections"][0]["open"], h["sections"][0]["items"][1]["play"], h["sections"][0]["items"][1]["art"]),
      (True, True, "http://logo/s272323.png"))
check("3 · opening a folder is the platform's own browse", [i["title"] for i in H.open_item(sp, 3, t_trend["media_content_id"])["items"]], ["triple j"])

r = H.search(sp, 3, "triple m")
items = r["results"][0]["items"]
check("4 · search goes to the PLAYER (the platform has none), in the service's own kinds and order",
      (SENT[-1], r["results"][0]["category"], [i["title"] for i in items]),
      ("browse/search?sid=3&search=triple%20m&scid=4&range=0,7", "Station", ["Triple R", "triple j", "Triple M Radio"]))
uri = items[2]["id"]
q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(uri).query))
check("4 · each result carries the PLATFORM's own address for it (what played on the box: station, sid 3, media id)",
      (uri.split("?")[0], q["name"], q["media_id"], q["playable"], q["browsable"], items[2]["art"]),
      ("heos://media/3/station", "Triple M Radio", "s272323", "True", "False", "http://m.png"))
check("4 · the player's escaped names are shown as words", H.search(sp, 3, "kiis")["results"][0]["items"][0]["title"], "KIIS 101.1 & Pop")
try:
    H.search(sp, 1, "x")
    got = None
except S.SpeakerMusicError as e:
    got = "can't be searched" in str(e)
check("4 · a service with no search kinds says so plainly", got, True)
try:
    H.search(sp, 10, "so what")
    got = None
except S.SpeakerMusicError as e:
    got = str(e)
check("4 · the player's refusal is passed on in its own words (Tidal's 'System error', seen 767)",
      got, "the player says: System error")

c.after = {"state": "playing", "attributes": {"media_station": "Triple M Radio", "media_album_id": "s272323", "media_source_id": 3}}
p = H.play(sp, 3, uri)
check("5 · play is the PLATFORM's own play_media, with the platform's address — a station is not 'replace'd",
      c.calls[-1], ("media_player", "play_media", "media_player.marantz_sr5014", {"media_content_id": uri, "media_content_type": "music"}))
check("5 · the answer is the player's own state: playing, showing the asked-for station; the name said",
      (p["ok"], p["state"], p["title"]), (True, "PLAYING", "Triple M Radio"))
c.after = None
c.state = {"state": "paused", "attributes": {"media_station": "Triple M Radio"}}
p = H.play(sp, 3, items[0]["id"], wait_s=0.01)
check("5 · the player doesn't start: not ok, with its own state", (p["ok"], p["state"]), (False, "PAUSED"))
H.play(sp, 3, "heos://media/10/playlist?name=Chill&image_url=&playable=True&browsable=True&container_id=pl1", wait_s=0.01)
check("5 · a playlist replaces what's queued (as the Sonos road does)", c.calls[-1][3].get("enqueue"), "replace")

# REGISTER 785: Play next / Add to queue through the platform's own play (enqueue next/add); the answer is the player's
# own queue, counted before and after (the platform's heos.get_queue)
pl = "heos://media/10/playlist?name=Chill&image_url=&playable=True&browsable=True&container_id=pl1"
c.state = {"state": "playing", "attributes": {"media_type": "song"}}
q = H.play(sp, 10, pl, mode="next")
check("6 · REGISTER 785: Play next is the platform's own play with enqueue 'next'; ok only because the player's queue grew",
      (c.calls[-1][3], q["ok"], q["queued"]), ({"media_content_id": pl, "media_content_type": "music", "enqueue": "next"}, True, 1))
c.state = {"state": "playing", "attributes": {"media_type": "station", "media_station": "Triple M Radio"}}
q = H.play(sp, 10, pl, mode="next")
check("6 · DAVE'S RULING B: Play next while a station plays → the platform's enqueue 'play' (played now, the queue carries on)",
      (c.calls[-1][3]["enqueue"], q["started"], q["on_queue"]), ("play", True, False))
c.grows = False
q = H.play(sp, 10, pl, mode="add")
check("6 · the queue didn't grow: not ok — never 'added' on the platform's say-so alone", (c.calls[-1][3]["enqueue"], q["ok"]), ("add", False))
try:
    H.play(sp, 3, uri, mode="add")
    got = None
except S.SpeakerMusicError as e:
    got = str(e)
check("6 · a station can't be queued — said plainly", got, "a station can't go in the queue — play it instead")
# REGISTER 790: the player's own queue through the platform's own HEOS services
c.queue = [{"queue_id": 1, "song": "Alright", "artist": "Supergrass", "image_url": "http://a/1.jpg"},
           {"queue_id": 2, "song": "So What", "artist": "P!nk", "image_url": ""},
           {"queue_id": 3, "song": "Move", "artist": "Adam Port", "image_url": ""}]
c.state = {"state": "playing", "attributes": {"media_queue_id": 2, "media_type": "song"}}
hq = H.queue(sp)
check("6 · REGISTER 790: the queue is the player's own (heos.get_queue), each item by its own queue id; the playing one "
      "is the player's media_queue_id", ([(x["queue_item_id"], x["name"]) for x in hq["items"]], hq["current_index"], hq["on_queue"]),
      ([("q:1", "Alright"), ("q:2", "So What"), ("q:3", "Move")], 1, True))
H.queue_remove(sp, "q:3")
H.queue_move(sp, "q:1", 2)
H.queue_play(sp, "q:2")
check("6 · remove, move (to a 1-based place) and play-from-queue are the platform's own HEOS services",
      [x for x in c.calls[-3:]],
      [("heos", "remove_from_queue", "media_player.marantz_sr5014", {"queue_ids": [3]}),
       ("heos", "move_queue_item", "media_player.marantz_sr5014", {"queue_ids": [1], "destination_position": 3}),
       ("media_player", "play_media", "media_player.marantz_sr5014", {"media_content_id": "2", "media_content_type": "queue"})])
check("6 · Assist searches the service the player is ON when it can be searched", H.assist_service(sp, {"media_source_id": 3}), (3, None, "TuneIn"))
check("6 · …else the first offered that can be searched", H.assist_service(sp, {"media_source_id": 1028}), (3, None, "TuneIn"))

# READ
zl = open(os.path.join(ROOT, "zipfiles.txt"), encoding="utf-8").read().split()
check("READ · the new module is in the zip's own list (register 741's lesson)", "proos/heosmusic.py" in zl, True)
srv = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
# RE-PINNED, register 778: the Connect route (a sign-in of ProOS's own) is the third, and takes the same road.
# RE-PINNED, register 790: the queue's read and change routes are the fourth and fifth — the same road.
# RE-PINNED, register 829: the playlist list and its two actions (add, save the queue) are the sixth and seventh — the same road.
# RE-PINNED, register 841: Add to Favourites is the eighth — the same road.
# RE-PINNED, register 1616 (found by the full gate of 29 Nov 2026): 1592's group volume — its read and its change — are the ninth
# and tenth, and take the same road (Dave 29 Nov 15:47: the group's volume is the speakers' own, mirrored).
# RE-PINNED, register 1821 (Dave 9 Dec 2026: Sonos's own art for any service added — "Go"): the read of what a speaker lists for
# a service is the eleventh, and takes the same road.
check("READ · all eleven music routes take the brand's road from the registry, never naming a brand",
      srv.count("_spm0.for_speaker(_client, _speaker_net_info(), _eid)"), 11)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
