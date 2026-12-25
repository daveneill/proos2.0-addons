"""
Discover-from-the-engine bench — run: python3 tests/music_recommendations_bench.py

Dave, 9 Aug 2026, looking at the engine's Discover next to ours:
"WHY DOES THIS EVEN HAVE DIFFERENT CONTENT" — and, on ours, tapping a tile
did nothing at all.

Both faults had ONE cause: ProOS built its Discover page BY HAND out of
library queries (`get_library` × 4) instead of asking the engine what it
recommends. So:
  * the content could never match the engine's own Discover (Stations For
    You, Discovery Station, Random Albums, New Albums, Recently Played …);
  * the tiles carried `library://…` rows, and a library row stops being
    playable the moment its service is re-linked and the row loses its
    provider mapping. Home Assistant then raises "No playable items found"
    BEFORE the engine is asked — which is why the engine log was empty
    every time it was searched, and why the tap looked like nothing.

RULE (doctrine: one mechanism per question): the engine owns Discover.
ProOS renders it; ProOS does not invent it.

PINNED HERE:
 1. ma.recommendations() asks the engine for its OWN feed — the same
    `music/recommendations` command its Discover page uses.
 2. It goes through the normal short-lived client, like every other read.
 3. An empty feed is an empty feed, never an error (a fresh box has none).
 4. The route hands back the folders untouched — ProOS renders the engine's
    answer, it does not re-shape or re-title it.
 5. A FAILING feed fails SOFT, WITH ITS REASON. Never an empty page that
    looks fine and does nothing when tapped — that is exactly the failure
    that cost Dave a day.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_rec_"))
from proos import ma as ma_mod                                   # noqa: E402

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


FOLDERS = [
    {"item_id": "stations-for-you", "name": "Stations For You",
     "provider": "apple_music--5YbenZ9Q",
     "items": [{"media_type": "playlist", "name": "Discovery Station",
                "uri": "apple_music--5YbenZ9Q://playlist/pl.u-abc"}]},
    {"item_id": "new-albums", "name": "New Albums", "provider": "spotify--kU9YXn5A",
     "items": [{"media_type": "album", "name": "If You Wanna",
                "uri": "spotify--kU9YXn5A://album/123"}]},
]


class _MA(ma_mod.MA if hasattr(ma_mod, "MA") else object):
    pass


# Build a bare instance without touching the network: the class under test only
# needs _client() replaced, exactly as the live object would provide it.
inst = ma_mod.__dict__.get("MA") or ma_mod.__dict__.get("Ma")
target = None
for _name, _obj in vars(ma_mod).items():
    if isinstance(_obj, type) and hasattr(_obj, "recommendations"):
        target = _obj
        break
check("the recommendations reader exists on the music client", target is not None)

obj = object.__new__(target)
obj._client = lambda: _FakeClient()                              # noqa: SLF001

# ── 1/2 · it asks the ENGINE for its own feed ──────────────────────────────
_FakeClient.scripted = FOLDERS
out = obj.recommendations()
check("asks the engine for ITS OWN Discover feed",
      CALLS == [("music/recommendations", {})])
check("  hands the folders back untouched (ProOS renders, never invents)",
      out == FOLDERS)
check("  the engine's own titles survive — not ProOS-invented shelves",
      [f["name"] for f in out] == ["Stations For You", "New Albums"])
check("  items keep PROVIDER-native uris (the ones that actually play)",
      all("://" in i["uri"] and not i["uri"].startswith("library://")
          for f in out for i in f["items"]))

# ── 3 · an empty feed is empty, not broken ─────────────────────────────────
CALLS.clear()
_FakeClient.scripted = None
check("a fresh box with no recommendations returns an empty list, no error",
      obj.recommendations() == [])

# ── 5 · a failing feed must carry its reason ───────────────────────────────
CALLS.clear()
_FakeClient.scripted = None
_FakeClient.raises = RuntimeError("Music server unreachable")
raised = None
try:
    obj.recommendations()
except Exception as e:                                           # noqa: BLE001
    raised = e
check("a failing feed RAISES so the route can report the reason",
      isinstance(raised, RuntimeError) and "unreachable" in str(raised))
_FakeClient.raises = None

# ── 4/5 · the route contract, read off the server source ───────────────────
SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("the route is served",
      '["music", "recommendations"]' in SRV)
check("  it returns the engine's folders under 'folders'",
      '{"folders": _ma.recommendations()}' in SRV)
check("  a failure answers 502 WITH the reason and an empty list",
      '{"folders": [], "error": str(e)}' in SRV)
check("the why is written where the next editor will read it",
      "hand-roll" in SRV or "hand-rolled" in SRV)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
