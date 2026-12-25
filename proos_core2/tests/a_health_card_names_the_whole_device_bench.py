"""REGISTER 1996 — A HEALTH CARD NAMES THE WHOLE DEVICE (Dave 17 Dec 2026 18:23, IMG_4494: "I don't even know what the speaker is";
18:29 "Yes").
READ ON THE BOX: the card said "Speaker" — media_player.front_door_speaker and media_player.office_speaker (UniFi Protect) have no
name of their own; their registry original_name is "Speaker" and the platform names them from their device ("Main Door - Entry
Speaker", "Cleo Cam Speaker"). The card took only the entity's part. Now it is named the platform's way: device + entity part.
DRIVEN on the room-card that remains (a committed room renamed or rebuilt)."""
import os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_fullname_"))
from proos import netmap as _nm  # noqa: E402
from proos import healthmon as hm  # noqa: E402
fails = 0
def check(name, got, want):
    global fails
    ok = got == want
    if not ok: fails += 1
    print(("  ok    " if ok else "  FAIL  ") + name + ("" if ok else "  got %r want %r" % (got, want)))
class _T:
    now = 3_000_000.0
    @staticmethod
    def time(): return _T.now
hm.time = _T
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(), "st.json")
hm.CLIENT = object()
class Proj:
    @staticmethod
    def load(): return {"areas": {"old_home": {"committed": True, "name": "Home", "area_id": "old_home",
                                               "display": None, "sources": [], "audio": ["media_player.front_door_speaker"]}}}
    @staticmethod
    def _area_members(rec): return list(rec.get("audio") or [])
def run(ent, dev):
    _nm.load_registries = lambda *a, **k: ([], [dev], [ent])
    _nm.load_areas = lambda *a, **k: {"home": "Home"}
    hm._first_bad.clear(); hm._open.clear()
    for _ in range(2):
        seen = set(); hm.membership_drift_check(_T.now, seen, Proj); hm._sweep_clears(seen); _T.now += hm.DRIFT_SECS + 1
    return [i["title"] for i in hm.incidents() if i["kind"] == "membership_drift"]
E = {"entity_id": "media_player.front_door_speaker", "name": None, "original_name": "Speaker", "device_id": "d1", "area_id": None}
D = {"id": "d1", "name": "Main Door - Entry", "name_by_user": None, "area_id": "home"}
t = run(E, D)
check("no name of its own: the device's name leads", t[:1] and t[0].startswith("Main Door - Entry Speaker"), True)
t = run(E, dict(D, name_by_user="Front Door Bell"))
check("the device's name as the installer set it wins", t[:1] and t[0].startswith("Front Door Bell Speaker"), True)
t = run(dict(E, name="Doorbell Speaker"), D)
check("an entity named by the installer keeps its own name", t[:1] and t[0].startswith("Doorbell Speaker"), True)
t = run(dict(E, original_name=None), D)
check("the device's main entity is the device's name", t[:1] and t[0].startswith("Main Door - Entry"), True)
print("\n%d failed" % fails); sys.exit(1 if fails else 0)
