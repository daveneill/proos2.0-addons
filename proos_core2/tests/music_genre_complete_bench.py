"""A genre page answers from the WHOLE library — or says it was cut.
Run: python3 tests/music_genre_complete_bench.py

STAGE 3 REMAINDER, BUILD 2 (16 Aug 2026). The audit: "the genre pages are
manufactured: built by ProOS from the first 300 rows per type of the
library and presented as complete." Measured still true — genre_content
read ONE page of `limit` rows per type, filtered it, and returned the
result with nothing saying most of the library was never looked at. A
1,200-track library lost every match past row 300, silently. A failed
read returned [] wearing the same face as "this genre is empty".

THE RULE: the scan WALKS the engine's own pages to the end (one
connection for the whole walk, not one per page); `limit` caps only the
MATCHES returned; and `coverage` reports scanned / total / matched /
complete per type — a cut is SAID, never silent, whether it came from
the runaway-library cap or a failed page.

DRIVEN — the real genre_content against a fake engine:
 1. matches BEYOND the first 300 rows are found (rows 0, 450 and 1100 of
    a 1,200-track library)
 2. an ambiguous alias still cannot decide a genre (existing law, guard)
 3. the walk pages through the engine's own offsets to the end
 4. coverage says scanned=1200 total=1200 complete=true matched=3
 5. ONE connection serves the whole walk
 6. a runaway library stops at the cap AND SAYS complete=false
 7. a failed page keeps the matches already found and says complete=false
    — partial truth said, never [] wearing an empty-genre face
 8. `limit` caps the returned matches while `matched` counts them all —
    the result cut is visible too
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_mgc_"))
from proos import ma as _ma                                      # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


TAXONOMY = [
    {"name": "Rock", "genre_aliases": ["classic rock", "electronic"]},
    {"name": "Dance", "genre_aliases": ["electronic"]},
]


def track(i, *genres):
    return {"item_id": i, "metadata": {"genres": list(genres)}}


def library(n, matches):
    """n tracks; `matches` maps index -> genre words carried."""
    return [track(i, *matches.get(i, ("Jazz",))) for i in range(n)]


class FakeClient:
    def __init__(self, owner):
        self.owner = owner

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def command(self, cmd, **args):
        self.owner.calls.append((cmd, dict(args)))
        if cmd == "music/genres/library_items":
            return TAXONOMY
        for mt in ("tracks", "albums", "artists"):
            if cmd == "music/%s/count" % mt:
                return len(self.owner.lib.get(mt, []))
            if cmd == "music/%s/library_items" % mt:
                if self.owner.fail_at is not None and \
                        args.get("offset", 0) >= self.owner.fail_at:
                    raise RuntimeError("connection lost")
                rows = self.owner.lib.get(mt, [])
                off, lim = int(args.get("offset", 0)), int(args.get("limit", 500))
                return rows[off:off + lim]
        raise RuntimeError("unexpected command " + cmd)


class Harness:
    def __init__(self, lib, fail_at=None):
        self.lib, self.calls, self.clients, self.fail_at = lib, [], 0, fail_at
        self.ma = _ma.MaCommissioner(lambda: ("h", 1, "t"))
        self.ma._client = self._mk

    def _mk(self):
        self.clients += 1
        return FakeClient(self)


# 1-5 · the full walk
LIB = {"tracks": library(1200, {0: ("Rock",), 450: ("Classic Rock",),
                                700: ("Electronic",), 1100: ("rock",)}),
       "albums": library(10, {3: ("Rock",)}),
       "artists": []}
h = Harness(LIB)
out = h.ma.genre_content("Rock")
ids = [t["item_id"] for t in out.get("tracks", [])]
check("matches BEYOND the first 300 rows are found", ids, [0, 450, 1100])
check("an ambiguous alias still cannot decide a genre (row 700 excluded)",
      700 in ids, False)
offsets = [a.get("offset", 0) for c, a in h.calls
           if c == "music/tracks/library_items"]
check("the walk pages through the engine's own offsets to the end",
      offsets, [0, 500, 1000])
cov = (out.get("coverage") or {}).get("tracks") or {}
check("coverage says scanned/total/matched/complete",
      (cov.get("scanned"), cov.get("total"), cov.get("matched"),
       cov.get("complete")), (1200, 1200, 3, True))
check("ONE connection serves the whole walk", h.clients, 1)

# 6 · the runaway cap is SAID (getattr: the cap not existing IS the old
# defect — the bench must run red on the old file, not crash)
_CAP = getattr(_ma, "GENRE_SCAN_CAP", 10000)
big = Harness({"tracks": library(_CAP + 500, {0: ("Rock",)}),
               "albums": [], "artists": []})
cov6 = (big.ma.genre_content("Rock").get("coverage") or {}).get("tracks") or {}
check("a runaway library stops at the cap AND says complete=false",
      (cov6.get("scanned"), cov6.get("complete")), (_CAP, False))

# 7 · a failed page is a SAID cut, not an empty face
part = Harness(LIB, fail_at=1000)
out7 = part.ma.genre_content("Rock")
cov7 = (out7.get("coverage") or {}).get("tracks") or {}
check("a failed page keeps the matches already found and says complete=false",
      ([t["item_id"] for t in out7.get("tracks", [])], cov7.get("complete")),
      ([0, 450], False))

# 8 · the result cut is visible
h8 = Harness(LIB)
out8 = h8.ma.genre_content("Rock", limit=2)
cov8 = (out8.get("coverage") or {}).get("tracks") or {}
check("limit caps the returned matches while matched counts them all",
      (len(out8.get("tracks", [])), cov8.get("matched")), (2, 3))

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
