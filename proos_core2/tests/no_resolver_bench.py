"""The resolver is GONE. A moment's music is a PROVEN SCRIPT, not a
phrase resolved at tap time.
Run: python3 tests/no_resolver_bench.py

WHY THIS BENCH EXISTS (16 Aug 2026). Dave asked for a scene that plays
Triple M 80s at low volume. Yesterday I "fixed" it by adding a resolver:
match the asked-for station against each committed speaker's
source_list, then select_source. Then I read his actual box:

    media_player.office_office  source_list = ["Line-in", "TV"]
    media_title = "Triple M 80s"
    media_content_id = "x-sonosapi-hls:scatriplem_svc_380s?sid=259&..."

The station is NOT in source_list — it is a content id. MY RESOLVER
COULD NEVER HAVE FIRED ON HIS BOX. And its bench passed only because I
wrote the fake speaker myself and put "Triple M 80s" in its
source_list: I invented the world my rule needed and tested the rule
against it. A rule, a wrong one, and a check that could not fail.

WHAT ACTUALLY WORKED, done by hand through the platform's own tools in
four steps: read the speaker → write a script (volume_set,
play_media with the real content id, media_play) → RUN it → read the
speaker back (still paused: not done) → fix → run → read: playing at
15%. That is the whole method, and Assist holds the same tools.

SO: the resolver is deleted, and the doctrine says to do what was done
by hand. Nothing here resolves anything.

 1. the resolver's functions are GONE from the module
 2. no scene path calls select_source on a guess
 3. a scene's ACTIVITY companion — the proven script — is what fires
 4. with no engine, the answer says plainly it was not played, and
    points at the proven-script way
 5. the engine keeps its own lane when it is linked
 6. create still refuses to call an unplayed thing tested
 7. the doctrine says: build it, RUN it, read it back, fix it, and
    never call a saved thing tested
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
_DATA = tempfile.mkdtemp(prefix="proos_nr_")
os.environ["PROOS_DATA_DIR"] = _DATA

from proos import assist as _assist                              # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# 1 · the functions are gone
check("the resolver's functions are GONE from the module",
      [n for n in ("speaker_source_match", "scene_music_plan", "room_speakers")
       if hasattr(_assist, n)], [])


class FakeClient:
    def __init__(self):
        self.calls = []

    def _req(self, method, path, payload=None):
        self.calls.append((method, path, dict(payload or {})))
        return {}

    def snapshot(self, ids):
        return {e: {"state": "paused", "missing": False,
                    "attributes": {"source_list": ["Line-in", "TV"]}}
                for e in ids}


class FakeProject:
    def load(self, *a, **k):
        return {"areas": {"office": {"committed": True, "area_id": "office",
                                     "audio": ["media_player.office_office"]}}}


def apply_with(client, ma=None, rec=None):
    with open(os.path.join(_DATA, "assist_scene_music.json"), "w",
              encoding="utf-8") as fh:
        json.dump({"scene.work": rec or {}}, fh)
    return _assist.apply_scene(client, None, FakeProject(), ma, "scene.work",
                               {"id": "o", "is_owner": True})


# 2-4 · a music phrase with no engine: no guess, and the honest way named
c = FakeClient()
res = apply_with(c, rec={"query": "Triple M 80s", "volume": 15,
                         "area_id": "office"})
check("no scene path fires select_source on a guess",
      [k for k in c.calls if k[1].endswith("select_source")], [])
blob = str(res.get("music", "")).lower()
check("with no engine it says plainly it was NOT played",
      "not played" in blob, True)
check("  …and points at the proven-script way",
      "script" in blob and "run it" in blob, True)

# 3 · the proven script IS what fires
c = FakeClient()
apply_with(c, rec={"activity_script": "script.proos_work_office"})
fired = [k for k in c.calls if k[1] == "/api/services/script/turn_on"]
check("a scene's ACTIVITY companion — the proven script — is what fires",
      (len(fired), (fired[0][2] if fired else {}).get("entity_id")),
      (1, "script.proos_work_office"))


# 5 · the engine keeps its lane
class FakeMa:
    def __init__(self):
        self.searched = []

    def search(self, q, **kw):
        self.searched.append(q)
        return {"playlists": [{"uri": "ma://p1"}]}


ma = FakeMa()
apply_with(FakeClient(), ma=ma, rec={"query": "Triple M 80s",
                                     "area_id": "office"})
check("the engine keeps its own lane when it IS linked",
      ma.searched, ["Triple M 80s"])

# 6 · create never calls an unplayed thing tested
r = object.__new__(_assist.ToolRunner)
r.actions, r.trace, r.ma, r._mcp_cache, r.mcp = [], [], None, None, None
r.client, r.project, r.ws_call = FakeClient(), FakeProject(), None
r.user = {"id": "o", "is_owner": True}
out = r.t_scene_create({"name": "Work", "states": [],
                        "music": {"query": "Triple M 80s", "area_id": "office"}})
check("create marks the music unproven",
      out.get("music_proven"), False)
check("  …and names the build-run-read-back way",
      "run it" in str(out.get("music_note", "")).lower()
      and "read the speaker back" in str(out.get("music_note", "")).lower(),
      True)

# 7 · the doctrine
doc = _assist._system_doctrine({"id": "o", "is_owner": True}, "Home").lower()
check("the doctrine says BUILD IT, RUN IT, READ IT BACK, FIX IT",
      ("build it" in doc and "run it" in doc and "read the devices back" in doc
       and "run it again" in doc), True)
check("  …and that a saved thing you haven't run is NOT tested",
      "is not tested" in doc, True)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
