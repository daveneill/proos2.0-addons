"""
One-tap witness bind bench — run: python3 tests/witness_bind_bench.py

Stage 9b (Dave's ruling, 5 Aug): a Health incident must resolve in one tap, not a
guide. The `missing_witness` incident declared a "Bind witness" action but it only
NAVIGATED to a manual picker. Now one tap commits the SUGGESTED traffic sensors —
the installer's tap IS the commit (the doctrine keeps name-tokens at the
suggestion boundary; the runtime verdict never name-matches, so we do NOT
auto-bind silently).

Pins: the suggestion helper, the rate-sensor filter, and that resolve_action
'witness' commits the binding (so the alarm clears next scan) — and stays honest
when UniFi offers no matching sensor (never invents one).
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import healthmon, netevidence                        # noqa: E402

# redirect both persistent stores to throwaway temp files
netevidence._DATA = os.path.join(tempfile.mkdtemp(), "net_witnesses.json")
healthmon.STATE_PATH = os.path.join(tempfile.mkdtemp(), "health.json")

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


SRC = "media_player.family_room_shield_2"
RATE = ["sensor.shield_family_room_data_rate_2",
        "sensor.shield_family_room_data_rate_3",
        "sensor.apple_tv_bedroom_data_rate_2"]
ALL_IDS = RATE + ["light.family_room", "sensor.family_room_temperature",
                  "device_tracker.shield_family_room"]

# 1. the suggestion + filter
check("rate_sensor_ids keeps only data-rate sensors",
      set(netevidence.rate_sensor_ids(ALL_IDS)) == set(RATE))
check("suggests the source's OWN rate sensors (token match)",
      set(netevidence.suggest_sensors(SRC, RATE))
      == {"sensor.shield_family_room_data_rate_2",
          "sensor.shield_family_room_data_rate_3"})
check("a source with no matching sensor gets no suggestion (never invents)",
      netevidence.suggest_sensors("media_player.zzz_qqq", RATE) == [])

# 2. one tap binds the witness
healthmon._ensure("wcid", {
    "kind": "missing_witness", "room": "Family Room", "slug": "family_room",
    "severity": "info", "title": "Family Room — source has no network witness",
    "cause": "...", "subject": SRC,
    "actions": [{"kind": "witness", "room": "family_room",
                 "label": "Bind witness"}]}, quiet=True)


class FakeClient:
    def __init__(self, ids):
        self._ids = ids

    def _req(self, method, path, payload=None):
        if method == "GET" and path == "/api/states":
            return [{"entity_id": e} for e in self._ids]
        return {}


res = healthmon.resolve_action(FakeClient(ALL_IDS), "wcid", "witness")
check("one tap reports the witness bound", res.get("ok") and res.get("did") == "witness_bound")
check("  it committed the source's own shield sensors",
      set(res.get("sensors") or []) == {"sensor.shield_family_room_data_rate_2",
                                        "sensor.shield_family_room_data_rate_3"})
check("the binding is persisted",
      bool(netevidence.load_witnesses().get(SRC)))   # re-pinned reg 453: no option arg
check("the incident clears IMMEDIATELY on the definitive fix (not next scan)",
      res.get("cleared") is True and healthmon.get("wcid") is None)

# 3. honest when UniFi offers nothing — never invents a witness
healthmon._ensure("wcid2", {
    "kind": "missing_witness", "room": "Study", "slug": "study",
    "severity": "info", "title": "Study — source has no network witness",
    "cause": "...", "subject": "media_player.study_shield",
    "actions": [{"kind": "witness", "room": "study", "label": "Bind witness"}]},
    quiet=True)
res2 = healthmon.resolve_action(FakeClient(["light.x", "sensor.temp"]), "wcid2", "witness")
check("no matching sensor -> an honest error, not a fake binding",
      "error" in res2 and "media_player.study_shield" not in netevidence.load_witnesses())

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
