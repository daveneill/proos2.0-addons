"""Since-when rides with every reading — plan item 4, register 647, G-40.
Run: python3 tests/since_when_rides_with_every_reading_bench.py

"Off for twenty seconds" and "off for a day" are different facts; Assist was only ever
told "off" (get_states stripped last_changed; device_liveness dropped the watcher's
`since`), and the missed-activity card could not say what the NETWORK saw. BEHAVIOUR:
 1. Assist's state shaper carries the platform's own last_changed as `since`
 2. device_liveness carries the watcher's `since` and the witness entity
 3. the missed-activity card quotes the network's own reading when the display's
    witness says GONE, with since-when from that witness's last_changed
 4. a witness that is present, or no witness, adds nothing — never a guess
"""
import os, sys, time
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", "/tmp/proos_bench_since")
os.makedirs(os.environ["PROOS_DATA_DIR"], exist_ok=True)
from proos import assist as A      # noqa: E402
from proos import healthmon as H   # noqa: E402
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


s = A._slim_state({"state": "off", "attributes": {}, "last_changed": "2026-09-28T04:50:41+00:00"})
check("1 · the state shaper carries since", s.get("since"), "2026-09-28T04:50:41+00:00")


class R:
    awareness = {"watchers": lambda: {"items": [{"name": "Family Room TV", "entity": "media_player.fr_tv",
                                                 "area": "Family Room", "reachable": False, "has_signal": True,
                                                 "witness_sensor": "device_tracker.fr_tv", "since": "2026-09-28T04:50:41+00:00",
                                                 "verdict": "ok", "state": "off"}]}}


out = A.ToolRunner.t_device_liveness(R(), {})
d = out["devices"][0]
check("2 · device_liveness carries since and the witness entity", (d.get("since"), d.get("witness_entity")),
      ("2026-09-28T04:50:41+00:00", "device_tracker.fr_tv"))

now = time.time()
iso = lambda t: datetime.fromtimestamp(t, timezone.utc).isoformat()
S = {"sensor.proos_activity_family_room": {"state": "off", "attributes": {"area": "Family Room", "missed_activity": {
        "key": "watch_apple_tv", "label": "Watch Apple TV", "fired_at": now - 100, "display": "media_player.fr_tv"}}},
     "media_player.fr_tv": {"state": "off", "last_changed": iso(now - 25 * 3600), "attributes": {"friendly_name": "Family Room TV"}},
     "device_tracker.fr_tv": {"state": "not_home", "last_changed": iso(now - 25 * 3600), "attributes": {}}}
H.WATCHERS = R.awareness["watchers"]
seen = set(); H._missed_check(S, seen)
c = [i for i in H.incidents() if i["kind"] == "activity_missed"][0]
check("3 · the card quotes the network's own reading, with how long", "The network has not seen it for 25 hours." in c["cause"])
H.WATCHERS = lambda: {"items": [dict(R.awareness["watchers"]()["items"][0], reachable=True)]}
seen = set(); H._missed_check(S, seen)
c = [i for i in H.incidents() if i["kind"] == "activity_missed"][0]
check("4 · a witness that sees it adds nothing", "network" in c["cause"], False)
H.WATCHERS = None
seen = set(); H._missed_check(S, seen)
c = [i for i in H.incidents() if i["kind"] == "activity_missed"][0]
check("4 · no witness hook adds nothing", "network" in c["cause"], False)
print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
