"""A MUSIC SERVICE THAT FAILED HAS NOT "FOUND NOTHING" — register 1645 (Dave 2 Dec 2026 18:56, a picture of a search for Adele
on the Office speaker with Spotify chosen and no Spotify results: "Seems to get nothing from Spotify").
READ ON HIS BOX: the same words through the same speaker gave Spotify 25 results at 18:52 and 0 at 18:57, the 0 answered in
12 ms (kept); asked of Spotify alone a minute later it gave 8 in every category. So Spotify had FAILED once inside the
every-service search, the failure was recorded as "nothing found", and that was kept for ten minutes.
WHY: the service module catches each category's failure and hands back that category empty with its reason; search_all read
only the items. Run: python3 tests/a_music_service_that_failed_is_not_nothing_bench.py
DRIVEN: musicsearch.search_all with the services stood in.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))

from proos import musicsearch as M  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


SV = (None, None, None, [(12, 1, "Spotify"), (204, 2, "Apple Music")])
GOOD = [{"category": "artists", "items": [{"id": "a1", "title": "Adele"}]}]
BROKEN = [{"category": "artists", "items": [], "error": "HTTPSConnectionPool: read timed out"},
          {"category": "tracks", "items": [], "error": "HTTPSConnectionPool: read timed out"}]
EMPTY = [{"category": "artists", "items": []}, {"category": "tracks", "items": []}]
PART = [{"category": "artists", "items": [{"id": "a1", "title": "Adele"}]}, {"category": "tracks", "items": [], "error": "timed out"}]
clock = [1000.0]


def by(M_, name):
    return [s for s in M_["services"] if s["name"] == name][0]


def run(words, spotify, calls=None):
    def searcher(mod, sp, sid, w, acct, tz, count):
        if sid != 12:
            return GOOD
        if calls is not None:
            calls.append(1)
        r = spotify[min(len(calls) - 1, len(spotify) - 1)] if calls is not None else spotify[0]
        if isinstance(r, Exception):
            raise r
        return r
    return M.search_all(None, "media_player.office", words, budget_s=5, searcher=searcher, services=SV, now=lambda: clock[0])


# every category failed, twice: it failed — it did not find nothing
c = []
r = run("one", [BROKEN, BROKEN], c)
check("every category failed: the service is marked as having FAILED, not as having found nothing", bool(by(r, "Spotify").get("error")))
check("…in plain words, never the machine's own", by(r, "Spotify").get("error"), "didn\u2019t answer")
check("…and it was asked a second time before giving up", len(c), 2)
check("…the others are untouched", bool(by(r, "Apple Music")["kinds"]) and not by(r, "Apple Music").get("error"))
# failed once, then answered: the answer is what is given
c = []
r = run("two", [BROKEN, GOOD], c)
check("failed once and answered the second time: its results, and no failure said", (bool(by(r, "Spotify")["kinds"]), by(r, "Spotify").get("error")), (True, None))
# it answered and truly found nothing
c = []
r = run("three", [EMPTY], c)
check("answered, and truly found nothing: no failure is invented, and it is not asked again", (by(r, "Spotify").get("error"), len(c)), (None, 1))
# some categories failed, some answered
c = []
r = run("four", [PART], c)
check("some categories answered: what they found is given, and no failure said", (bool(by(r, "Spotify")["kinds"]), by(r, "Spotify").get("error"), len(c)), (True, None, 1))
# a failure is not kept ten minutes
c = []
run("five", [BROKEN, BROKEN, GOOD], c)
clock[0] += M.FAILED_KEPT_S + 1
r = run("five", [BROKEN, BROKEN, GOOD], c)
check("a search in which a service failed is kept only briefly: the same words a little later ASK again", (len(c), bool(by(r, "Spotify")["kinds"])), (3, True))
check("…briefly means well under the ten minutes a good answer is kept", M.FAILED_KEPT_S <= 30 and M.KEPT_S >= 300)
c = []
run("six", [GOOD], c)
clock[0] += M.FAILED_KEPT_S + 1
run("six", [GOOD], c)
check("a search that went well is still kept (the same words again cost nothing)", len(c), 1)

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
