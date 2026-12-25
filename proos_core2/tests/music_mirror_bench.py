"""
Stage 1 Music Mirror bench — run: python3 tests/music_mirror_bench.py

Stage 1 of the ProOS Music Mirror (audit 2026-08-09, built 10 Aug 2026):
CORE BECOMES THE ONLY MUSIC API. Every music page must render what the engine
returns, so Core must offer the engine's own commands one-for-one — a thin
mirror, never a hand-rolled approximation.

The whole day of 9 Aug went wrong because ProOS re-implemented the engine by
hand and played through Home Assistant's media_player.play_media, which raised
"No playable items found" BEFORE the engine was ever asked and then swallowed
that error into "answering slowly". So the mirror has three non-negotiable
properties, and this bench pins every one of them:

  1. Each reader/writer asks the ENGINE'S REAL command — the same command its
     own UI uses (music/<type>/library_items, music/item, player_queues/
     play_media, players/cmd/*, …).
  2. Arguments are passed through UNCHANGED — Core does not reshape the call.
  3. A failure RAISES with the engine's own message, so the route can report
     the reason. Never an empty payload that looks fine and does nothing.

It also pins the guard that keeps the passthrough safe: media types and player
commands are ALLOWLISTED, so the mirror can never be turned into a path to
arbitrary or admin engine commands (one mechanism per question).
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_mirror_"))
from proos import ma as ma_mod                                    # noqa: E402
from proos.ma import MaUnavailable                                # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


CALLS = []


class _FakeClient:
    """Stands in for MaClient: records commands, returns a scripted answer."""
    scripted = None
    raises = None

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def command(self, command, **args):
        CALLS.append((command, args))
        if _FakeClient.raises:
            raise _FakeClient.raises
        return _FakeClient.scripted


# Find the music client class (the one carrying the mirror readers) without
# touching the network — exactly as the recommendations bench does.
target = None
for _name, _obj in vars(ma_mod).items():
    if isinstance(_obj, type) and hasattr(_obj, "library_items"):
        target = _obj
        break
check("the music mirror client exists (has library_items)", target is not None)

obj = object.__new__(target)
obj._client = lambda: _FakeClient()                              # noqa: SLF001


def one_call():
    return CALLS[0] if len(CALLS) == 1 else ("<%d calls>" % len(CALLS), None)


# ── 1 · library_items + count mirror all SEVEN media types ─────────────────
SEVEN = ("artists", "albums", "tracks", "playlists",
         "radios", "podcasts", "audiobooks")
check("all seven engine media types are allowlisted",
      tuple(getattr(target, "LIBRARY_MEDIA_TYPES", ())) == SEVEN)

for mt in SEVEN:
    CALLS.clear()
    _FakeClient.scripted = [{"item_id": "x"}]
    out = obj.library_items(mt, limit=50, offset=0)
    check("library_items(%s) asks music/%s/library_items, args passed through" % (mt, mt),
          one_call() == ("music/%s/library_items" % mt, {"limit": 50, "offset": 0}))
    check("  library_items(%s) hands the engine's rows back untouched" % mt,
          out == [{"item_id": "x"}])

    CALLS.clear()
    _FakeClient.scripted = 137
    cnt = obj.library_count(mt, favorite=True)
    check("count(%s) asks music/%s/count, args passed through" % (mt, mt),
          one_call() == ("music/%s/count" % mt, {"favorite": True}))
    check("  count(%s) returns the engine's number as-is" % mt, cnt == 137)

# an unknown library type never reaches the engine
CALLS.clear()
raised = None
try:
    obj.library_items("genres")            # a real engine area, but NOT stage 1
except Exception as e:                                            # noqa: BLE001
    raised = e
check("an unknown library type is refused, never sent to the engine",
      isinstance(raised, MaUnavailable) and CALLS == [])

# an empty library page is empty, not broken
CALLS.clear()
_FakeClient.scripted = None
check("an empty library page returns [] (a fresh box), never an error",
      obj.library_items("tracks") == [])

# ── 2 · single-item lookups (music/item, music/item_by_uri) ────────────────
CALLS.clear()
_FakeClient.scripted = {"item_id": "366", "name": "Moves Like Jagger"}
it = obj.item(media_type="track", item_id="366", provider="apple_music--5YbenZ9Q")
check("item() asks music/item with the args passed through unchanged",
      one_call() == ("music/item",
                     {"media_type": "track", "item_id": "366",
                      "provider": "apple_music--5YbenZ9Q"}))
check("  item() returns the engine's record untouched", it["name"] == "Moves Like Jagger")

CALLS.clear()
_FakeClient.scripted = {"uri": "library://track/366"}
obj.item_by_uri(uri="library://track/366")
check("item_by_uri() asks music/item_by_uri, uri passed through",
      one_call() == ("music/item_by_uri", {"uri": "library://track/366"}))

# ── 3 · the three engine feeds ─────────────────────────────────────────────
for meth, cmd in (("recently_played", "music/recently_played_items"),
                  ("recently_added", "music/recently_added_tracks"),
                  ("in_progress", "music/in_progress_items")):
    CALLS.clear()
    _FakeClient.scripted = [{"item_id": "a"}]
    out = getattr(obj, meth)(limit=25)
    check("%s() asks %s, args passed through" % (meth, cmd),
          one_call() == (cmd, {"limit": 25}))
    check("  %s() hands the engine's list back untouched" % meth, out == [{"item_id": "a"}])

# ── search: the engine's own cross-provider search ─────────────────────────
CALLS.clear()
_FakeClient.scripted = {"tracks": [{"name": "One More Time"}]}
sr = obj.search("daft punk", limit=5)
check("search() asks the engine's music/search with query + limit passed through",
      one_call() == ("music/search", {"search_query": "daft punk", "limit": 5}))
check("  search() hands the engine's results back untouched",
      sr == {"tracks": [{"name": "One More Time"}]})

# ── genres: the whole subsystem, allowlisted reads + writes ────────────────
check("all seven genre reads are allowlisted",
      set(getattr(target, "GENRE_READS", ())) >=
      {"library_items", "count", "media_counts", "global_exclusions",
       "genres_for_media_item", "scanner_status", "radio_mode_base_tracks",
       "genre_exclusions_for_media_item"})
check("the genre curator writes are allowlisted",
      set(getattr(target, "GENRE_WRITES", ())) >=
      {"merge", "add_alias", "remove_alias", "promote_alias", "add_media_mapping",
       "remove_media_mapping", "restore_defaults", "scan_mappings",
       "exclude_genre_from_media_item", "remove_genre_exclusion",
       "remove_global_exclusion", "add"})
CALLS.clear()
_FakeClient.scripted = [{"item_id": "rock", "name": "Rock"}]
gl = obj.genre("library_items", limit=100)
check("genre('library_items') asks music/genres/library_items, args passed through",
      one_call() == ("music/genres/library_items", {"limit": 100}))
check("  genre reader hands the engine's list back untouched",
      gl == [{"item_id": "rock", "name": "Rock"}])
# A genre WRITE is admin-only in the engine ("22 Admin access required",
# measured live 10 Aug). RE-PINNED register 445: it runs through
# _admin_command — the platform's own link, where the engine's admin gate
# answers and a refusal is said plainly — no second channel, no identity
# headers, no installer identity handed in.
ADMIN_CALLS = []
obj._admin_command = lambda command, **args: (                     # noqa: SLF001
    ADMIN_CALLS.append((command, args)) or {"ok": True})
CALLS.clear(); ADMIN_CALLS.clear()
obj.genre("merge", target_genre="rock", source_genre="rock-n-roll")
check("a genre WRITE goes through the admin path (the platform's own link), not the plain client",
      CALLS == [] and len(ADMIN_CALLS) == 1
      and ADMIN_CALLS[0][0] == "music/genres/merge"
      and ADMIN_CALLS[0][1] == {"target_genre": "rock", "source_genre": "rock-n-roll"})
CALLS.clear(); ADMIN_CALLS.clear()
_FakeClient.scripted = {"running": False}
obj.genre("scanner_status")
check("  a genre READ still uses the ordinary client (reads need no admin)",
      ADMIN_CALLS == [] and one_call() == ("music/genres/scanner_status", {}))
CALLS.clear()
raised = None
try:
    obj.genre("drop_database")          # not a genre command
except Exception as e:                                            # noqa: BLE001
    raised = e
check("an unknown genre command is refused, never sent to the engine",
      isinstance(raised, MaUnavailable) and CALLS == [])

# ── a genre's contents, grouped from the engine's own per-item tags ────────
CALLS.clear()
_GENRES = [{"item_id": "47", "name": "rock",
            "genre_aliases": ["Classic Rock", "Indie Rock", "Electronic"]},
           # the engine SHARES aliases between genres — "Electronic" is listed
           # under six of them on Dave's box, which filed a dance track under
           # Classical until an ambiguous tag was made to count for nothing.
           {"item_id": "9", "name": "classical",
            "genre_aliases": ["Electronic", "Baroque"]}]
_TRACKS = [{"name": "Shoot to Thrill", "metadata": {"genres": ["Rock", "Music"]}},
           {"name": "Indie One", "metadata": {"genres": ["indie rock"]}},
           {"name": "Not This", "metadata": {"genres": ["Jazz"]}},
           {"name": "No Tags", "metadata": {}},
           # tagged only with a SHARED alias — belongs to neither genre
           {"name": "Ambiguous", "metadata": {"genres": ["Electronic"]}}]


class _GenreClient(_FakeClient):
    def command(self, command, **args):                          # noqa: D102
        CALLS.append((command, args))
        if command == "music/genres/library_items":
            return _GENRES
        if command in ("music/tracks/library_items", "music/albums/library_items",
                       "music/artists/library_items"):
            return _TRACKS if command.startswith("music/tracks") else []
        return None


obj._client = lambda: _GenreClient()                             # noqa: SLF001
gc = obj.genre_content("Rock", limit=50)
check("genre content matches the genre's OWN name, case-insensitively",
      any(t["name"] == "Shoot to Thrill" for t in gc["tracks"]))
check("  and every alternate name the engine folds into it (Indie Rock → Rock)",
      any(t["name"] == "Indie One" for t in gc["tracks"]))
check("  and nothing else — a Jazz track and an untagged one stay out",
      len(gc["tracks"]) == 2)
check("  a tag SHARED by several genres files nothing (it cannot decide one)",
      not any(t["name"] == "Ambiguous" for t in gc["tracks"]))
CALLS.clear()
obj._client = lambda: _GenreClient()                             # noqa: SLF001
_cl = obj.genre_content("classical", limit=50)
check("  so Classical does not swallow an Electronic-tagged track",
      _cl["tracks"] == [])
# PIN REWRITTEN (Stage 3 remainder build 2, 16 Aug 2026): the answer now
# also carries `coverage` — the scan's honesty record (scanned / total /
# matched / complete per type), added when the walk went whole-library.
# It is not a media category; the RULE — the three categories are exactly
# the engine's, never invented — is unchanged and still pinned here.
check("  it groups tracks, albums and artists, never inventing a category",
      sorted(gc.keys()) == ["albums", "artists", "coverage", "tracks"])
obj._client = lambda: _FakeClient()                              # noqa: SLF001

# ── favourites: remove is the engine's own command ─────────────────────────
CALLS.clear()
_FakeClient.scripted = {"ok": True}
obj.favorite_remove("spotify--kU9YXn5A://track/123")
check("favorite_remove() asks the engine's music/favorites/remove_item",
      one_call() == ("music/favorites/remove_item",
                     {"item": "spotify--kU9YXn5A://track/123"}))

# ── PLAY: player_queues/play_media — the call that replaces HA's path ───────
CALLS.clear()
_FakeClient.scripted = {"queued": 1}
obj.queue_play_media("player_office", "spotify--kU9YXn5A://track/123", option="play")
check("queue_play_media() asks the engine's player_queues/play_media",
      one_call() == ("player_queues/play_media",
                     {"queue_id": "player_office",
                      "media": "spotify--kU9YXn5A://track/123",
                      "option": "play"}))

# The exact failure that cost the day: the engine (via HA) said "No playable
# items found" and ProOS hid it. Here the mirror MUST re-raise it verbatim.
CALLS.clear()
_FakeClient.raises = RuntimeError("MA 'player_queues/play_media' error: "
                                  "No playable items found")
raised = None
try:
    obj.queue_play_media("player_office", "library://track/366")
except Exception as e:                                            # noqa: BLE001
    raised = e
check("a failed play RAISES with the engine's own message (never swallowed)",
      raised is not None and "No playable items found" in str(raised))
_FakeClient.raises = None

# ── TRANSPORT is the platform's (register 445) ─────────────────────────────
# players/cmd/* sent a command to the engine while the state came back from
# the platform — the split confirm loop the mirror audit named. Gone: a
# player is driven through the platform's media_player services like every
# other player, and nothing in the pages or Assist ever called the passthrough.
check("no transport passthrough to the engine exists",
      not hasattr(target, "PLAYER_COMMANDS") and not hasattr(obj, "player_command"))

# ── the route contract, read off the server source ─────────────────────────
SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()

check("library list is served per media type",
      '["music", "library"]' in SRV and "_ma.library_items(" in SRV)
check("  library count is served per media type",
      '["music", "count"]' in SRV and "_ma.library_count(" in SRV)
check("single-item lookup is served (music/item)",
      '["music", "item"]' in SRV and "_ma.item(" in SRV)
check("uri lookup is served (music/item-by-uri)",
      '["music", "item-by-uri"]' in SRV and "_ma.item_by_uri(" in SRV)
check("the three feeds are served",
      '["music", "recently-played"]' in SRV
      and '["music", "recently-added"]' in SRV
      and '["music", "in-progress"]' in SRV)
check("PLAY is served through Core, not HA (music/play -> queue_play_media)",
      '["music", "play"]' in SRV and "_ma.queue_play_media(" in SRV)
check("transport is NOT served by Core — the platform's media_player services are the road (register 445)",
      '["music", "cmd"' not in SRV and "player_command(" not in SRV)
check("favourite remove is served",
      '["music", "favorite", "remove"]' in SRV and "_ma.favorite_remove(" in SRV)
check("cross-provider search is served through Core (music/search)",
      '["music", "search"]' in SRV and "_ma.search(" in SRV)
# ENGINE ACCOUNTS — the last settings area. auth/users and auth/user/update are
# the pair the pairing-admin guarantee has used since 1.0.391, so the names are
# proven rather than guessed; both are admin-only, so both ride the admin
# channel, and the route is installer-gated because these logins can
# reconfigure the engine.
check("engine accounts are served, INSTALLER-only, through the admin path (register 445: the platform's own link)",
      '["music", "users"]' in SRV and "_ma.users()" in SRV
      and "_ma.user_set_role(" in SRV
      and "_ma_ingress_identity" not in SRV)
# A URI IS NOT A BROWSE PATH — browsing library://album/2 returns only the ".."
# row, which is why drilling into an album, artist or playlist showed "Nothing
# here". An item's contents come from the engine's own per-type commands.
check("what is inside an item is served by the engine's per-type commands",
      '["music", "item-children"]' in SRV and "_ma.item_children(" in SRV)
check("a library rescan is served, INSTALLER-only, through the admin path",
      '["music", "sync"]' in SRV and "_ma.sync(" in SRV)
check("the About panel reads what the engine says about itself",
      '["music", "about"]' in SRV and "_ma.server_info(" in SRV)
ADMIN_CALLS2 = []
obj._admin_command = lambda command, **args: (                     # noqa: SLF001
    ADMIN_CALLS2.append((command, args)) or [{"user_id": "1", "role": "admin"}])
CALLS.clear()
obj.users()
check("users() asks the engine's auth/users through the admin path, never the plain client",
      CALLS == [] and ADMIN_CALLS2 == [("auth/users", {})])
ADMIN_CALLS2.clear()
obj.user_set_role("7", "admin")
check("  a role change asks auth/user/update with the engine's own arg names",
      ADMIN_CALLS2 == [("auth/user/update", {"user_id": "7", "role": "admin"})])
CALLS.clear()
_FakeClient.scripted = [{"name": "t"}]
_kids = obj.item_children("artist", "286", "library")
check("an artist opens its ALBUMS and its TRACKS, both from the engine",
      [c[0] for c in CALLS] == ["music/artists/artist_albums",
                                "music/artists/artist_tracks"]
      and CALLS[0][1] == {"item_id": "286",
                          "provider_instance_id_or_domain": "library"}
      and sorted(_kids.keys()) == ["albums", "tracks"])
CALLS.clear()
obj.item_children("album", "2", "library")
check("  an album opens its tracks", 
      [c[0] for c in CALLS] == ["music/albums/album_tracks"])
CALLS.clear()
raised = None
try:
    obj.item_children("track", "1", "library")
except Exception as e:                                            # noqa: BLE001
    raised = e
check("  a type with nothing to open is refused, never sent to the engine",
      isinstance(raised, MaUnavailable) and CALLS == [])
ADMIN_CALLS2.clear()
obj.sync()
check("sync() asks the engine's music/sync through the admin path",
      ADMIN_CALLS2 == [("music/sync", {})])
ADMIN_CALLS2.clear()
raised = None
try:
    obj.user_set_role("7", "superuser")
except Exception as e:                                            # noqa: BLE001
    raised = e
check("  an unknown role is refused before it reaches the engine",
      isinstance(raised, MaUnavailable) and ADMIN_CALLS2 == [])
# A GENRE'S CONTENTS, grouped from the engine's own per-item genre words. The
# engine files nothing against its genre taxonomy on 2.9.5 (scan maps 0, every
# genre has no provider_mappings, media_counts crashes) — but each track and
# album carries its own genre tags, so grouping by those, PLUS the genre's own
# alternate names, is the honest answer. Nothing invented: names and items both
# come from the engine.
check("a genre's contents are served, grouped from the engine's own tags",
      '["music", "genre-content"]' in SRV and "_ma.genre_content(" in SRV)
check("the shown-genre list is served, and only the INSTALLER can set it",
      '["music", "genre-picks"]' in SRV and "mastore.load_genres()" in SRV   # register 451: one store helper
      and "mastore.save_genres(" in SRV
      and SRV.count("installer access required") >= 2)
check("genres are served (read + curator write) through Core",
      '["music", "genres"]' in SRV and "_ma.genre(" in SRV
      and "_ma.GENRE_READS" in SRV and "_ma.GENRE_WRITES" in SRV)
check("genre curator writes are INSTALLER-gated (homeowner only reads)",
      SRV.count('unknown genre action') >= 1 and 'installer access required' in SRV)

# The heart of it: no new music route may swallow a failure. Every added
# handler answers with the engine's reason, exactly like recommendations.
check("a failing mirror route reports the engine's reason, never a silent empty page",
      SRV.count('"error": str(e)') >= 5)
check("the why is written where the next editor will read it",
      "only music API" in SRV or "the only music API" in SRV)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
