"""
Assist PROOF-RUN bench — run: python3 tests/assist_proof_bench.py

Dave, 12 Aug, on the tool audit's scoreboard: "I couldn't even tell you where
you got this from — that's how much this needs to be confirmed."

He is right: MY claims about the tools are as unverifiable to him as the
tools' claims about the house. The proof run is the answer — a button on Pro
that runs every READ tool live on the box and shows each answer beside
something he can check with his own eyes. This bench pins the properties that
make the proof run trustworthy, because a proof run that could act, or could
hide a crash, would be one more surface claiming a power it doesn't have.

THE PINS:
  1. READ-ONLY IS CODE, NOT POLICY. The guard client refuses every non-GET
     request and every service call, and a recorded write attempt FAILS the
     whole run — even if the tool swallowed the exception.
  2. Installer-gated: a homeowner tier gets a refusal, not a report.
  3. Every read tool in the audit's on-box list actually RUNS.
  4. A tool that crashes is reported as failed — never silently skipped.
  5. An honest empty ("no locks", "no weather provider") is OK, not a fail.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import assist                                        # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


# ── the world: a small honest home ─────────────────────────────────────────
STATES = [
    {"entity_id": "alarm_control_panel.main", "state": "disarmed",
     "attributes": {"friendly_name": "Main Panel"}},
    {"entity_id": "binary_sensor.pantry", "state": "on",
     "attributes": {"friendly_name": "Pantry Door", "device_class": "door"}},
    {"entity_id": "camera.drive", "state": "recording",
     "attributes": {"friendly_name": "Driveway"}},
    {"entity_id": "media_player.bed_tv", "state": "on",
     "attributes": {"friendly_name": "Bedroom TV"}},
    {"entity_id": "sensor.proos_activity_bedroom",
     "state": "watch_bed_atv",
     "attributes": {"friendly_name": "ProOS Activity — Bedroom",
                    "sentence": "Watching Apple TV", "label": "Watch Apple TV"}},
]


class _Client:
    def __init__(self):
        self.posts = []

    def _req(self, method, path, payload=None):
        if method != "GET":
            self.posts.append((method, path))
        if path == "/api/states":
            return list(STATES)
        return {}

    def call_service(self, *a, **k):
        self.posts.append(("SVC", a))
        return {"ok": True}

    def snapshot(self, ids):
        byid = {s["entity_id"]: s for s in STATES}
        return {e: byid[e] for e in ids if e in byid}

    def area_registry(self):
        return [{"area_id": "bedroom", "name": "Bedroom"}]

    def entity_registry(self):
        return []

    def device_registry(self):
        return []


class _Proj:
    @staticmethod
    def load():
        return {"areas": {"bedroom": {"area_id": "bedroom", "committed": True,
                                      "name": "Bedroom",
                                      "display": "media_player.bed_tv"}}}

    @staticmethod
    def activities_status(client, proj, aid):
        return {"activities": []}


AWARE = {
    "watchers": lambda: {"status": "ok", "summary": "all well", "excluded": 0,
                         "items": [{"name": "Bedroom TV", "area": "Bedroom",
                                    "state": "on", "reachable": True,
                                    "has_signal": True, "status": "ok",
                                    "kind": "tv", "verdict": "ok"}]},
    "monitor": lambda: {},
    "room_health": lambda aid: {"room": "Bedroom", "status": "ok"},
    "audit": lambda: [{"time": "t", "entity": "e", "event": "recovered",
                       "detail": ""}],
}

PRO = {"id": "u1", "name": "T", "is_admin": True}


# ── 1 · the read-only guard is CODE ────────────────────────────────────────
g = assist._ReadOnlyClient(_Client())
try:
    g._req("POST", "/api/services/light/turn_on", {})
    check("guard refuses a POST", False)
except Exception:
    check("guard refuses a POST", True)
try:
    g.call_service("light", "turn_on", "light.x")
    check("guard refuses a service call", False)
except Exception:
    check("guard refuses a service call", True)
check("  …and RECORDS both attempts", len(g.write_attempts) == 2)
check("  …while GET passes through", isinstance(g._req("GET", "/api/states"), list))

# ── 2 · the gate ───────────────────────────────────────────────────────────
out = assist.proof_run(_Client(), _Proj, {"id": "h", "name": "H"},
                       awareness=AWARE)
check("a homeowner tier is refused", bool(out.get("error")))

# ── 3 · the run itself ─────────────────────────────────────────────────────
cl = _Client()
out = assist.proof_run(cl, _Proj, PRO, awareness=AWARE)
check("an installer gets a report", not out.get("error"))
ran = {r["tool"] for r in out.get("results") or []}
EXPECT = {"rooms_overview", "home_status", "health_incidents",
          "device_liveness", "recovery_history", "security_status",
          "locks_status", "cameras_status", "weather", "scenes_list",
          "memory_get", "room_status", "room_health", "usage_history",
          "room_read", "area_entities", "get_states", "verify"}
missing = EXPECT - ran
check("every read tool in the audit's on-box list runs"
      + (" — missing: %s" % sorted(missing) if missing else ""), not missing)
check("  …and NOTHING was written to the house", not cl.posts
      and out.get("write_attempts") == [])
check("  …every result carries a plain-words summary",
      all((r.get("summary") or "").strip() for r in out["results"]))
check("  …the honest empties count as OK (weather has no provider here)",
      any(r["tool"] == "weather" and r["ok"] for r in out["results"]))
check("  …security saw the real panel and the real open door",
      any(r["tool"] == "security_status" and "Pantry" in r["summary"]
          for r in out["results"]))
check("  …the run's own verdict is honest",
      out.get("ok") is True and out.get("ran", 0) >= len(EXPECT))

# ── 4 · a crashing tool is a reported failure, never a silent skip ─────────
_orig = assist.ToolRunner.t_locks_status
assist.ToolRunner.t_locks_status = lambda self, a: (_ for _ in ()).throw(RuntimeError("boom"))
try:
    out = assist.proof_run(_Client(), _Proj, PRO, awareness=AWARE)
    row = next((r for r in out["results"] if r["tool"] == "locks_status"), None)
    check("a crashing tool shows as FAILED in the report",
          row is not None and row["ok"] is False and "boom" in row["summary"])
    check("  …and fails the run's overall verdict", out.get("ok") is False)
finally:
    assist.ToolRunner.t_locks_status = _orig

# ── 5 · a write attempt fails the WHOLE run, even if swallowed ─────────────
_orig = assist.ToolRunner.t_weather
def _sneaky(self, a):
    try:
        self.client._req("POST", "/api/services/light/turn_on", {})
    except Exception:
        pass                       # the tool hides its sin
    return {"error": "no weather provider is set up in this home"}
assist.ToolRunner.t_weather = _sneaky
try:
    out = assist.proof_run(_Client(), _Proj, PRO, awareness=AWARE)
    check("a swallowed write attempt still fails the whole run",
          out.get("ok") is False and out.get("write_attempts"))
finally:
    assist.ToolRunner.t_weather = _orig

# ── 6 · the route exists and is gated (code-structure pin) ─────────────────
srv = open(os.path.join(os.path.dirname(__file__), "..", "server.py"),
           encoding="utf-8").read()
check("GET /assist/proof route exists", '["assist", "proof"]' in srv)
seg = srv[srv.index('["assist", "proof"]'):srv.index('["assist", "proof"]') + 1400]
check("  …and is installer/owner/tech gated", "is_admin" in seg
      and "proof_run" in seg)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
print("""
MANUAL GATE — the point of it all:
  Press Prove The Tools on Pro. Every row's answer must match what you can
  see with your own eyes: your panels, your cameras, the door that's open,
  the room that's watching TV. Then press it again after any update.
""")
sys.exit(1 if FAIL else 0)
