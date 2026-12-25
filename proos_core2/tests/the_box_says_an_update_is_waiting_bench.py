"""The box says when a newer ProOS Core is waiting — plan item 2, T8c, register 642.
Run: python3 tests/the_box_says_an_update_is_waiting_bench.py

On 29 Sep the drive held 1.0.800 and the box ran 1.0.798; nothing said so except a
Tech Tools pull. The platform's Supervisor ALREADY publishes update.<add-on> with
installed/latest versions (mirror ruling: use it). BEHAVIOUR, driven:
 1. this add-on's update entity is found by IDENTITY ("hassio", slug) — not by name;
    a second ProOS add-on with a similar name is never mistaken for it
 2. state "on" → a warning card in the Supervisor's own versions, verbatim
 3. auto-update on → the words say it will install itself; in progress → "installing"
 4. state "off" → no card; and the card clears on the next scan
 5. no entity found → no card, never a guess
 6. register 681 (Dave's box, 5 Oct): Core itself already runs the latest while the
    platform's record still says the old version → no card; Core older → the card stands;
    Core's version unreadable ("dev") → the platform's record stands
 7. the sweep's version line agrees with Health in that same window
"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", "/tmp/proos_bench_update")
os.makedirs(os.environ["PROOS_DATA_DIR"], exist_ok=True)
from proos import healthmon as H  # noqa: E402
H.STATE_PATH = os.path.join(os.environ["PROOS_DATA_DIR"], "health_state.json")
if os.path.exists(H.STATE_PATH):
    os.remove(H.STATE_PATH)
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1; print("PASS  " + name)
    else:
        FAIL.append(name); print("FAIL  " + name + "  wanted %r got %r" % (want, got))


devices = [{"id": "d1", "identifiers": [["hassio", "b333b432_proos_core"]]},
           {"id": "d2", "identifiers": [["hassio", "b333b432_proos_music"]]}]
entities = [{"entity_id": "update.proos_music_update", "device_id": "d2"},
            {"entity_id": "sensor.proos_core_version", "device_id": "d1"},
            {"entity_id": "update.proos_core_update", "device_id": "d1"}]
check("1 · found by identity", H.find_self_update(devices, entities, "b333b432_proos_core"), "update.proos_core_update")
check("1 · the music add-on is never mistaken for it", H.find_self_update(devices, entities, "b333b432_proos_music"), "update.proos_music_update")
check("1 · no slug, no guess", H.find_self_update(devices, entities, None), None)
check("5 · no device, no guess", H.find_self_update([], entities, "b333b432_proos_core"), None)


def scan(state, **attrs):
    H.SELF_UPDATE_FN = lambda: "update.proos_core_update"
    a = {"installed_version": "1.0.800", "latest_version": "1.0.801", "auto_update": True, "in_progress": False}
    a.update(attrs)
    seen = set()
    H._update_check({"update.proos_core_update": {"state": state, "attributes": a}}, seen)
    H._sweep_clears(seen)
    return [i for i in H.incidents() if i.get("kind") == "update_pending"]


c = scan("on")
check("2 · an update waiting is a card", len(c), 1)
check("2 · …in the Supervisor's own versions", ("1.0.801" in c[0]["title"], "1.0.800" in c[0]["cause"]), (True, True))
check("2 · …a warning for the installer", (c[0]["severity"], c[0].get("audience", H.AUD_INSTALLER)), ("warning", H.AUD_INSTALLER))
check("3 · auto-update on: it says it will install itself", "install itself" in c[0]["cause"])
c = scan("on", in_progress=True)
check("3 · in progress: it says installing", "installing" in c[0]["title"])
c = scan("off", installed_version="1.0.801")
check("4 · up to date: the card clears", c, [])
H.SELF_UPDATE_FN = lambda: None
seen = set(); H._update_check({}, seen)
check("5 · no entity: no card", seen, set())

# 6 · the exact reading from Dave's box at 14:26: platform says 1.0.825 installed, 1.0.826
# latest, auto on — while Core 1.0.826 was running.
H.RUNNING_VERSION = "1.0.826"
c = scan("on", installed_version="1.0.825", latest_version="1.0.826")
check("6 · Core already runs the latest: no false 'available' card", c, [])
H.RUNNING_VERSION = "1.0.825"
c = scan("on", installed_version="1.0.825", latest_version="1.0.826")
check("6 · Core genuinely older: the card stands", len(c), 1)
H.RUNNING_VERSION = "dev"
c = scan("on", installed_version="1.0.825", latest_version="1.0.826")
check("6 · Core's version unreadable: the platform's record stands", len(c), 1)
H.RUNNING_VERSION = "1.0.826"
c = scan("on", installed_version="1.0.825", latest_version="1.0.900")
check("6 · a real newer release still raises the card", len(c), 1)
check("6 · versions compared as numbers (1.0.826 vs 1.0.90)", H.running_is_latest("1.0.90", "1.0.826"), True)
H.RUNNING_VERSION = None

# 7 · the sweep's line in the same window — driven through check_proos itself
from proos import sweep as SW  # noqa: E402
class _R:
    def __init__(s, u): s.u = u
    def self_update(s): return s.u
    def __getattr__(s, n):
        def _no(*a, **k): raise RuntimeError("not in this bench")
        return _no
def line(**u):
    items = SW.check_proos(_R(dict({"installed_version": "1.0.825", "latest_version": "1.0.826"}, **u)), time.time())
    return next(x for x in items if x.get("check") == "1b")
L = line(running="1.0.826")
check("7 · sweep: Core runs the latest → confirmed, naming the running version",
      (L.get("answer"), "1.0.826" in str(L.get("words"))), (SW.CONFIRMED, True))
L = line(running="1.0.825")
check("7 · sweep: Core genuinely older → a problem", L.get("answer"), SW.PROBLEM)
L = line()
check("7 · sweep: no running version given → the platform's record stands", L.get("answer"), SW.PROBLEM)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
