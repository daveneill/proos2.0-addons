"""Committing re-reads the home before it writes — a re-commit can now
actually clear a record-side drift.
Run: python3 tests/commit_reconcile_bench.py

STAGE 1 of "commit keeps only what HA can't know" (23 Aug 2026, register
254, Dave's go). Six identical Commits sat on his Master Log at 09:59 with
the drift incident still open at 10:00: the Commit button posted the record
it already held — dead room identity included — and healthmon compared the
same two facts again. The button was never wired to fix the fault its own
incident names.

DRIVEN — the real reconcile_area_ids, pure:
 1. a committed room whose stored area_id no longer exists, all members
    together in ONE live area -> re-keyed to that area, name refreshed from
    the registry, committed flag and roles carried verbatim
 2. members scattered across TWO live areas -> untouched (a guess is not a
    repair; the incident names it)
 3. the target key already holds a COMMITTED record -> untouched
 4. stored id still live -> untouched, even if members drifted (that is
    device drift, the incident's job — never a silent rewrite)
 5. an uncommitted room -> never touched
 6. empty/unreadable registry -> nothing moves (blind is not broken)
STAGE 1b (23 Aug 2026, register 255, Dave's go — after his commit of the
LIVE Bec's Office was refused as a duplicate): HA's own pattern is to clean
references at the moment an identity dies, and never to hold two records
for one room. So:
 8. a GHOST — a committed record whose identity is dead and whose every
    device is already held by the committed LIVE room — is retired, and
    the live room (with the installer's fresh roles) survives
 9. a dead record holding a device the live room LACKS is NOT a ghost —
    untouched, and the duplicate refusal stands and names it
SOURCE PIN:
 7. POST /project runs the reconciler BEFORE the duplicate check and the
    save, fail-open — the cleaned project is what gets judged, and an
    unreadable registry only skips the refresh
"""
import os
import re
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_cr_"))
# The route drive saves/loads through project.DEFAULT_PATH, which honours
# PROOS_PROJECT_PATH and otherwise writes /data — present in the add-on and
# (by coincidence) in the build container, ABSENT on Dave's Mac. His gate
# caught exactly that: a bench green here and red there. Point it at a temp
# file BEFORE the import binds the default.
os.environ.setdefault("PROOS_PROJECT_PATH", os.path.join(
    tempfile.mkdtemp(prefix="proos_cr2_"), "project.json"))

from proos import project                                        # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


AREAS = [{"area_id": "bec_s_office", "name": "Bec's Office"},
         {"area_id": "study", "name": "Study"}]
ENTS = [{"entity_id": "media_player.tv", "area_id": "bec_s_office",
         "device_id": None},
        {"entity_id": "media_player.sonos", "area_id": None,
         "device_id": "d1"}]
DEVS = [{"id": "d1", "area_id": "bec_s_office"}]


def proj(area_id="becs_office", committed=True, extra=None):
    p = {"areas": {area_id: {
        "committed": committed, "name": "Bec's Office", "area_id": area_id,
        "display": "media_player.tv", "sources": ["media_player.sonos"],
        "audio": [], "roles": {"media_player.tv": "display"}}}}
    if extra:
        p["areas"].update(extra)
    return p


fn = getattr(project, "reconcile_area_ids", None)
check("project.reconcile_area_ids exists", fn is not None)
if fn is None:
    print("\n%d checks passed, %d failed  (function missing — red first)"
          % (PASS, len(FAIL) + 1))
    sys.exit(1)

# 1 · dead id, members together -> re-keyed, name refreshed, nothing lost
p = proj()
moved = fn(p, AREAS, ENTS, DEVS)
rec = p["areas"].get("bec_s_office")
check("dead identity, members together -> record re-keyed to the live area",
      rec is not None and "becs_office" not in p["areas"])
check("  ...the stored area_id now matches the live area",
      (rec or {}).get("area_id"), "bec_s_office")
check("  ...the name follows the registry", (rec or {}).get("name"),
      "Bec's Office")
check("  ...committed flag and roles carried verbatim",
      bool((rec or {}).get("committed"))
      and (rec or {}).get("roles") == {"media_player.tv": "display"})
check("  ...the move is reported for the record",
      moved, [{"from": "becs_office", "to": "bec_s_office",
               "name": "Bec's Office"}])

# 2 · members scattered -> untouched
p = proj()
ents2 = [dict(ENTS[0]), dict(ENTS[1], area_id="study", device_id=None)]
moved = fn(p, AREAS, ents2, DEVS)
check("members scattered across two live areas -> untouched, reported empty",
      "becs_office" in p["areas"] and moved == [])

# 3 · target already committed -> untouched
p = proj(extra={"bec_s_office": {"committed": True, "name": "Bec's Office",
                                 "area_id": "bec_s_office"}})
moved = fn(p, AREAS, ENTS, DEVS)
check("committed target that LACKS the record's devices -> untouched "
      "(two real rooms, never merged)",
      "becs_office" in p["areas"] and moved == [])

# 4 · stored id still live -> untouched even with drifted members
p = proj(area_id="study")
p["areas"]["study"]["name"] = "Study"
moved = fn(p, AREAS, ENTS, DEVS)
check("live identity with drifted members -> untouched (that is the "
      "incident's job, never a silent rewrite)",
      "study" in p["areas"] and moved == [])

# 5 · uncommitted -> never touched
p = proj(committed=False)
moved = fn(p, AREAS, ENTS, DEVS)
check("an uncommitted room is never touched",
      "becs_office" in p["areas"] and moved == [])

# 6 · blind is not broken
p = proj()
moved = fn(p, [], [], [])
check("empty registry -> nothing moves", "becs_office" in p["areas"]
      and moved == [])

# 8 · THE GHOST (Dave's exact 23 Aug shape): live room committed with his
#     fresh role, same device held via SPEAKERS ONLY on both sides — the
#     harvest must be the broad one (display/tvaudio/sources/audio/
#     speakers), or a speakers-only ghost is invisible.
p = {"areas": {
    "becs_office": {"committed": True, "name": "Bec\u2019s Office",
                    "area_id": "becs_office", "display": None,
                    "sources": [], "audio": ["media_player.tv"],
                    "speakers": ["media_player.tv"]},
    "bec_s_office": {"committed": True, "name": "Bec's Office",
                     "area_id": "bec_s_office", "display": None,
                     "sources": [], "audio": [],
                     "speakers": ["media_player.tv"],
                     "roles": {"media_player.tv": "speaker"}}}}
moved = fn(p, AREAS, ENTS, DEVS)
check("a GHOST is retired: dead identity, every device already in the "
      "committed live room", "becs_office" not in p["areas"])
tgt = p["areas"].get("bec_s_office")
check("  ...the LIVE room survives with the installer's fresh roles",
      bool(tgt and tgt.get("committed"))
      and (tgt or {}).get("roles") == {"media_player.tv": "speaker"})
check("  ...and the retirement is reported for the record",
      moved, [{"from": "becs_office", "to": "bec_s_office",
               "name": "Bec's Office", "retired": True}])

# 9 · not a ghost: the dead record holds a device the live room lacks
p = {"areas": {
    "becs_office": {"committed": True, "name": "Bec\u2019s Office",
                    "area_id": "becs_office", "display": None,
                    "sources": [], "audio": ["media_player.tv",
                                             "media_player.sonos"],
                    "speakers": []},
    "bec_s_office": {"committed": True, "name": "Bec's Office",
                     "area_id": "bec_s_office", "display": None,
                     "sources": [], "audio": [],
                     "speakers": ["media_player.tv"]}}}
moved = fn(p, AREAS, ENTS, DEVS)
check("a dead record holding a device the live room LACKS is untouched — "
      "the duplicate refusal stands and names it",
      "becs_office" in p["areas"] and moved == [])

# 10 · 2c (23 Aug 2026, register 260): POST /project/adopt — the one-tap
#      repair for a room whose identity died BETWEEN commits. Driven
#      against the real do_POST: it runs the SAME reconciler, saves only
#      when something moved, and an unreadable registry changes NOTHING
#      and says so plainly.
import io as _io
import json as _json
import server as srv


class _AClient:
    def __init__(self, areas, ents, devs, broken=False):
        self._areas, self._ents, self._devs = areas, ents, devs
        self.broken = broken

    def area_registry(self):
        if self.broken:
            raise RuntimeError("down")
        return self._areas

    def entity_registry(self):
        return self._ents

    def device_registry(self):
        return self._devs


def _adopt(client):
    from proos import netmap as _nm
    _nm.load_registries = lambda *a, **k: ([], client._devs, client._ents)
    srv._client = client
    h = object.__new__(srv.Handler)
    h.path = "/project/adopt"
    h.headers = {"Content-Length": "2"}
    h.rfile = _io.BytesIO(b"{}")
    resp = {}
    h._send = lambda code, obj=None, **k: resp.update(code=code, obj=obj)
    h._auth = lambda: True
    # project writes are tech/owner — the same gate every commit passes;
    # the adopt tap inherits it (the tap is the consent, at the right tier)
    h._user = {"id": "own", "is_owner": True}
    h.do_POST()
    return resp


project.save(proj())                     # seed the store: dead-id record
r = _adopt(_AClient(AREAS, ENTS, DEVS))
check("POST /project/adopt re-keys the dead identity and reports it",
      (r.get("code"), (r.get("obj") or {}).get("rekeyed")),
      (200, [{"from": "becs_office", "to": "bec_s_office",
              "name": "Bec's Office"}]))
check("  ...and the repair is SAVED",
      "bec_s_office" in (project.load().get("areas") or {})
      and "becs_office" not in (project.load().get("areas") or {}))

_stamp = project.load().get("updated")
r = _adopt(_AClient(AREAS, ENTS, DEVS))
check("a second tap has nothing to adopt and says so, changing nothing",
      (r.get("code"), (r.get("obj") or {}).get("rekeyed")), (200, []))
check("  ...and NOTHING was written — the record's own stamp is untouched "
      "(a first mutation survived by saving anyway)",
      project.load().get("updated"), _stamp)

project.save(proj())                     # dead again
r = _adopt(_AClient(AREAS, ENTS, DEVS, broken=True))
check("an unreadable registry -> 503, plain words, NOTHING changed",
      (r.get("code"),
       "becs_office" in (project.load().get("areas") or {})), (503, True))
srv._client = None

# 7 · SOURCE PIN — the route runs the reconciler BEFORE the duplicate check
src = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
m = re.search(r"reconcile_area_ids.*?duplicate_members.*?project\.save\(",
              src, re.S)
check("POST /project: reconcile FIRST, then the duplicate check, then save",
      bool(m))

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
