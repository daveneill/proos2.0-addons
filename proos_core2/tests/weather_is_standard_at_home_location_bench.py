"""WEATHER IS STANDARD, AT THE HOME'S LOCATION (register 970a, 21 Oct 2026).
Run: python3 core/tests/weather_is_standard_at_home_location_bench.py

Dave, 16:28: "yes weather needs to be standard based on location set in location in Pro". The G-Flip had no weather
service at all. DRIVEN: proos.weatherstd.ensure against a fake platform (its websocket and its setup/options flows).
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_wx_")
from proos import weatherstd                                        # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class Box:
    def __init__(self, lat=-37.66045, lon=144.57944, elev=200, entries=None, options_ok=True):
        self.cfg = {"latitude": lat, "longitude": lon, "elevation": elev}
        self.entries = list(entries or [])
        self.options_ok = options_ok
        self.writes = []
        self.n = 0

    def ws(self, t, **f):
        if t == "get_config":
            return dict(self.cfg)
        if t == "config_entries/get":
            return [e for e in self.entries if e["domain"] == f.get("domain")]
        raise AssertionError(t)

    def req(self, method, path, body=None):
        self.writes.append((method, path, body))
        if path == "/api/config/config_entries/flow":
            return {"type": "form", "flow_id": "f1", "step_id": "user"}
        if path == "/api/config/config_entries/flow/f1":
            self.n += 1
            eid = "met%d" % self.n
            self.entries.append({"domain": "met", "entry_id": eid, "title": body["name"], "data": dict(body)})
            return {"type": "create_entry", "result": {"entry_id": eid}}
        if path == "/api/config/config_entries/options/flow":
            return {"type": "form", "flow_id": "o1"} if self.options_ok else {"type": "abort", "reason": "no options"}
        if path == "/api/config/config_entries/options/flow/o1":
            return {"type": "create_entry"}
        raise AssertionError(path)


def fresh():
    try:
        os.remove(weatherstd.STORE)
    except FileNotFoundError:
        pass


# 1. a box with no weather service (the G-Flip) gets one, at the home's location, through the platform's own flow
fresh()
b = Box()
r = weatherstd.ensure(b.ws, b.req)
check("no weather service: one is set up", r.get("created"))
check("set up through the platform's own setup flow for Met.no", b.writes[0][2].get("handler"), "met")
form = b.writes[1][2]
check("at the home's latitude", form["latitude"], -37.66045)
check("at the home's longitude", form["longitude"], 144.57944)
check("at the home's elevation", form["elevation"], 200)

# 2. a right box gets no writes
b.writes.clear()
r = weatherstd.ensure(b.ws, b.req)
check("a right box: current", r.get("current"))
check("a right box gets no writes", b.writes, [])

# 3. the home moves in Pro › Location: the service is moved through its own options
b.cfg.update({"latitude": -33.86882, "longitude": 151.20929, "elevation": 10})
r = weatherstd.ensure(b.ws, b.req)
check("home moved: the service is moved", r.get("moved"))
check("moved through its options flow", b.writes[0][1], "/api/config/config_entries/options/flow")
check("moved to the new latitude", b.writes[1][2]["latitude"], -33.86882)
b.writes.clear()
check("after the move: current", weatherstd.ensure(b.ws, b.req).get("current"))
check("after the move no writes", b.writes, [])

# 4. if the platform cannot move it, nothing is removed and the reading says so
fresh()
b = Box(options_ok=False)
weatherstd.ensure(b.ws, b.req)
b.cfg["latitude"] = -27.4698
b.writes.clear()
r = weatherstd.ensure(b.ws, b.req)
check("cannot move: says so", "could not be moved" in (r.get("error") or ""))
check("cannot move: nothing deleted", [w for w in b.writes if w[0] == "DELETE"], [])
check("cannot move: the service is still there", len(b.entries), 1)

# 5. a weather service ProOS did not set up is left alone
fresh()
b = Box(entries=[{"domain": "met", "entry_id": "home1", "title": "Home", "data": {"track_home": True}}])
r = weatherstd.ensure(b.ws, b.req)
check("one already set up another way: left alone", b.writes, [])
check("and the reading says one is there", "already set up" in str(r.get("current")))

# 6. no location set yet: nothing is guessed
fresh()
b = Box(lat=0, lon=0)
r = weatherstd.ensure(b.ws, b.req)
check("no location: skipped, not guessed", "no location" in (r.get("skipped") or ""))
check("no location: no writes", b.writes, [])

# 7. the platform refuses the setup: its own words come back, nothing kept
fresh()
b = Box()
b.req = lambda m, p, body=None: {"type": "form", "flow_id": "f1", "errors": {"base": "already_configured"}} \
    if p.endswith("/f1") else {"type": "form", "flow_id": "f1"}
r = weatherstd.ensure(b.ws, b.req)
check("refused: the platform's words come back", "already_configured" in (r.get("error") or ""))
check("refused: nothing remembered", os.path.exists(weatherstd.STORE), False)

# 8. never raises
r = weatherstd.ensure(lambda *a, **k: (_ for _ in ()).throw(RuntimeError("down")), b.req)
check("platform down: an error reading, no exception", "down" in (r.get("error") or ""))

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
