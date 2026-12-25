"""Witness self-heal bench — run: python3 tests/witness_selfheal_bench.py

Dave, 14 Aug 2026 (register 147): **"I said the UniFi is supposed to be auto
enabled for Allow bandwidth sensors."**

He is right and it is written down. `prepare.py`'s own docstring lists the three
settings a factory reset silently drops, and the third is this one:

    "UniFi allow_bandwidth_sensors — absent means False, zero data-rate sensors
     existed, and every committed source raised 'no network witness'."

The writer that sets it — `prepare.apply_recommended` — was FIRST PROVEN on this
very option, live on his box on 5 Aug. The register even says "Same writer covers
UniFi for a future one-tap." It was never wired. So the product predicted the
failure in writing, held the tool to prevent it, and still put a card on screen
telling him to go and do it by hand — on a page with no such control.

THE RULE PINNED HERE: **ProOS turns its own evidence back on.**

 1. OBSERVATION FIRST — if traffic sensors already exist, touch nothing. A
    working home is never "repaired".
 2. NO PROVIDER, NO ACTION — with no certified network integration configured,
    ProOS does nothing and says so. Blind is not broken.
 3. ONE OPTION, THE CERTIFIED ONE — the write goes through the same options-flow
    writer as every other recommended setting, so it can only ever set fields
    the form actually renders.
 4. SELF-HEALING IS JOURNALLED — it happened to the installer's home; it is in
    the record, never silent.
 5. FAILURE IS REPORTED, NOT SWALLOWED — if the write fails, ProOS says it could
    not, and the honest card stays.
 6. THEN IT REBINDS — every committed source with no working witness is bound to
    its suggested sensors automatically. Dave's ruling; recorded as a doctrine
    amendment in register 147: name-token matching may be applied at
    COMMISSIONING because the binding is displayed and removable in Systems ›
    Network. The runtime verdict still never name-matches.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_sh_"))

from proos import netevidence as ne                              # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# ── harness ────────────────────────────────────────────────────────────────
class _Client:
    """A box with a UniFi entry whose bandwidth sensors are OFF."""

    def __init__(self, ids, entries=(("unifi", "E1"),), fail=False):
        self.ids = list(ids)
        self.entries = [{"domain": d, "entry_id": e} for d, e in entries]
        self.reloaded = []
        self.fail = fail

    def _req(self, method, path, data=None):
        if path == "/api/states":
            return [{"entity_id": i} for i in self.ids]
        return []

    def config_entries(self, domain=None):
        return [e for e in self.entries
                if domain is None or e["domain"] == domain]

    def reload_integration(self, entry_id):
        self.reloaded.append(entry_id)


class _Prep:
    """Stands in for prepare.apply_recommended — records what was asked for."""
    applied = []
    raise_it = False

    @classmethod
    def apply_recommended(cls, client, entry_id, want):
        if cls.raise_it:
            raise RuntimeError("HA did not save")
        cls.applied.append((entry_id, dict(want)))
        return dict(want)


NO_SENSORS = ["media_player.lr_shield_2", "device_tracker.shield_living_room"]
WITH_SENSORS = NO_SENSORS + ["sensor.shield_living_room_data_rate_2",
                             "sensor.shield_living_room_data_rate_3"]

# ── 1 · it turns them on ───────────────────────────────────────────────────
_Prep.applied = []
c = _Client(NO_SENSORS)
r = ne.ensure_traffic_sensors(c, _Prep)
check("with a provider present and no traffic sensors, ProOS enables them",
      r.get("did"), "enabled")
check("  …through the certified option, by name", _Prep.applied,
      [("E1", {"allow_bandwidth_sensors": True})])
check("  …and reloads the integration so the sensors appear",
      c.reloaded, ["E1"])

# ── 2 · a working home is never touched ────────────────────────────────────
_Prep.applied = []
c2 = _Client(WITH_SENSORS)
r2 = ne.ensure_traffic_sensors(c2, _Prep)
check("traffic sensors already exist -> nothing is changed",
      r2.get("did"), "already_on")
check("  …no options were written", _Prep.applied, [])
check("  …and nothing was reloaded", c2.reloaded, [])

# ── 3 · blind is not broken ────────────────────────────────────────────────
_Prep.applied = []
c3 = _Client(NO_SENSORS, entries=())
r3 = ne.ensure_traffic_sensors(c3, _Prep)
check("no certified provider -> ProOS does nothing", r3.get("did"), "no_provider")
check("  …and does not pretend it succeeded", r3.get("ok"), False)
check("  …nothing written", _Prep.applied, [])

# ── 4 · a failed write is REPORTED ─────────────────────────────────────────
_Prep.applied, _Prep.raise_it = [], True
c4 = _Client(NO_SENSORS)
r4 = ne.ensure_traffic_sensors(c4, _Prep)
_Prep.raise_it = False
check("a write that fails is reported, never swallowed", r4.get("ok"), False)
check("  …with the reason carried", "did not save" in (r4.get("why") or ""))
check("  …and the integration is NOT reloaded on failure", c4.reloaded, [])

# ── 5 · then it rebinds every uncovered source ─────────────────────────────
class _Proj:
    @staticmethod
    def load():
        return {"areas": {"living_room": {
            "committed": True, "name": "Living Room",
            "sources": [{"entity": "media_player.living_room_shield_2"},
                        {"entity": "media_player.no_match_here"}]}}}


# PINS REWRITTEN 16 Aug 2026 (Stage 3 build 5, Core 1.0.447), not weakened.
# Binding used to happen on NAME TOKENS; under Dave's law it now happens on
# IDENTITY — the rate sensor's HA device carries the tracker with the SAME
# ip the source resolves to (the Witness Binding Reference's own "joined by
# IP"). The harness below supplies that identity, so every assertion here
# still drives a real automatic bind; a token-only match is now a
# SUGGESTION and stays uncovered (driven in netevidence_identity_bind_bench).
ne._DATA = os.path.join(tempfile.mkdtemp(prefix="proos_w_"), "w.json")


class _C5(_Client):
    def _req(self, method, path, data=None):
        if path == "/api/states":
            out = [{"entity_id": i} for i in self.ids]
            out.append({"entity_id": "device_tracker.shield_lr",
                        "state": "home",
                        "attributes": {"ip": "192.168.1.60"}})
            return out
        return []

    def entity_registry(self):
        return [
            {"entity_id": "sensor.shield_living_room_data_rate_2",
             "device_id": "dev_shield"},
            {"entity_id": "sensor.shield_living_room_data_rate_3",
             "device_id": "dev_shield"},
            {"entity_id": "device_tracker.shield_lr",
             "device_id": "dev_shield"},
        ]


from proos import netmap as _nm5                                 # noqa: E402
_nm5.harvest = lambda *a, **k: {
    "media_player.living_room_shield_2": {"ip": "192.168.1.60"}}
c5 = _C5(["media_player.living_room_shield_2",
          "sensor.shield_living_room_data_rate_2",
          "sensor.shield_living_room_data_rate_3"])
b = ne.autobind(c5, _Proj)
check("a source with IDENTITY-matched traffic sensors is bound automatically",
      "media_player.living_room_shield_2" in (b.get("bound") or {}))
check("  …to the sensors that actually exist",
      sorted((b.get("bound") or {}).get("media_player.living_room_shield_2", [])),
      ["sensor.shield_living_room_data_rate_2",
       "sensor.shield_living_room_data_rate_3"])
check("a source with NO matching sensor is left alone, never invented",
      "media_player.no_match_here" in (b.get("bound") or {}), False)
check("  …and is named as still uncovered",
      b.get("uncovered"), ["media_player.no_match_here"])

# it is durable, and it does not re-bind what is already real
again = ne.autobind(c5, _Proj)
check("running twice binds nothing new (already real)", again.get("bound"), {})
check("  …and the first binding survived",
      "media_player.living_room_shield_2" in ne.load_witnesses())

# ── 6 · the lookup that made it silent (register 148) ──────────────────────
# ensure_traffic_sensors reported "no_provider" on a box whose UniFi entry was
# loaded, because client.config_entries() asked the REST index, which no longer
# answers a Supervisor-token caller and returns an EMPTY LIST instead of an
# error. Absence-of-evidence was read as evidence-of-absence. Pinned where it
# belongs: the reader must use the WebSocket, like every other registry read.
import os as _os
LIVE = open(_os.path.join(HERE, "..", "proos", "live_ha.py"),
            encoding="utf-8").read()
_fn = LIVE[LIVE.index("def config_entries"):LIVE.index("def flow_progress")]
check("config entries are read over the WebSocket, not the REST index",
      ("ws_command" in _fn) and ("config_entries/get" in _fn))
# The docstring NAMES the dead endpoint on purpose (that is the lesson); what
# must be gone is the CALL to it.
check("  …and it no longer CALLS the dead REST index",
      '_req("GET", "/api/config/config_entries/entry")' in _fn, False)

SRV = open(_os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
_sh = SRV[SRV.index("def ensure_witness_evidence"):SRV.index("def apply_auto_reachability")]
check("the self-heal reports what it did EVERY time, never silently",
      _sh.count("[witness] self-heal (") >= 1)

# ── 7 · ONE DEFINITION OF SOURCE, and ProOS cleans its own config (reg 150) ─
# Dave, 14 Aug: "I'm very concerned what you are actually changing." He was
# right to be. autobind bound seven witnesses from the RECORD; the integrity
# card judged them against the ACTIVITY set, which the controller clears for an
# AVR-routed room — so ProOS bound them and then accused itself. Both sides now
# read _committed_sources(). And a binding that can never testify is CLEARED,
# not nagged about forever: the tombstone kills the bootstrap-option entry too.
class _Proj2:
    @staticmethod
    def load():
        return {"areas": {"living_room": {
            "committed": True, "name": "Living Room",
            "sources": [{"entity": "media_player.living_room_shield_2"}]}}}


ne._DATA = _os.path.join(tempfile.mkdtemp(prefix="proos_w2_"), "w.json")
c6 = _Client(["media_player.living_room_shield_2",
              "media_player.living_room_shield",          # the Cast twin
              "sensor.shield_living_room_data_rate_2"])
# RE-PINNED 14 Sep 2026 (register 453), not weakened. The twin used to arrive
# through the add-on's bootstrap OPTION; that option is retired — it survived a
# factory reset that wiped Core's store, so it put ghost bindings back on every
# boot and this very tombstone could never stick. The twin is now committed the
# only way a binding can be, and the rule below is unchanged: a binding on a
# non-source is cleared, not nagged about for ever.
ne.save_witness("media_player.living_room_shield",
                ["sensor.shield_living_room_data_rate_2"], 0.25)
b2 = ne.autobind(c6, _Proj2)
check("a binding on a non-source is CLEARED, not reported forever",
      b2.get("cleared"), ["media_player.living_room_shield"])
check("  …and the tombstone sticks — it is written where the binding lives",
      "media_player.living_room_shield" in ne.load_witnesses(), False)
# PIN REWRITTEN (Stage 3 build 5): this harness supplies no identity for
# the real source, so under the new law it is OFFERED as a suggestion and
# stays honestly uncovered — never name-bound. The tombstone behaviour this
# section exists to pin is unchanged above.
check("  …while the real source, lacking identity here, is offered as a "
      "suggestion and stays honestly uncovered",
      "media_player.living_room_shield_2" in (b2.get("suggested") or {})
      and b2.get("uncovered") == ["media_player.living_room_shield_2"])

# the two sides now ask the same question of the same list
HM = open(_os.path.join(HERE, "..", "proos", "healthmon.py"),
          encoding="utf-8").read()
check("the integrity card judges sources by the RECORD, not the activity set",
      "_committed_sources(project_mod)" in HM)

# ── 8 · A-5 · AN EMPTY COMMISSION IS *UNKNOWN*, NOT "NOTHING IS A SOURCE" ──
# Found by the 15 Aug audit, before it reached Dave's box. classify() already
# refuses to judge when it has no snapshot to judge against ("blind is not
# broken"). It did NOT apply the same guard to the source list — so after a
# factory reset, when no room is committed yet, every existing binding was
# judged not_a_source and autobind() tombstoned the lot.
#
# Same shape as register 148: an EMPTY answer read as a REAL answer. The guard
# belongs on both arguments or neither.
EMPTY_PROJ = type("P", (), {"load": staticmethod(lambda: {"areas": {}})})

ne._DATA = _os.path.join(tempfile.mkdtemp(prefix="proos_w3_"), "w.json")
ne.save_witness("media_player.bedroom_bedroom_apple_tv",
                ["sensor.shield_living_room_data_rate_2"], 0.25)   # re-pinned reg 453
c7 = _Client(["media_player.bedroom_bedroom_apple_tv",
              "sensor.shield_living_room_data_rate_2"])
cl_empty = ne.classify(ne.load_witnesses(),
                       ["media_player.bedroom_bedroom_apple_tv",
                        "sensor.shield_living_room_data_rate_2"],
                       [])                       # <- no committed rooms
check("no committed rooms -> sourcehood is NOT judged",
      "media_player.bedroom_bedroom_apple_tv" in cl_empty["broken"], False)
check("  …the binding is left alone, not condemned",
      "media_player.bedroom_bedroom_apple_tv" in cl_empty["real"])

b3 = ne.autobind(c7, EMPTY_PROJ)
check("  …and autobind tombstones NOTHING on a fresh box",
      b3.get("cleared"), [])
check("  …exactly as it already refuses to judge with no snapshot",
      ne.classify({"x": {"sensors": ["s.a"], "min": 0.25}}, [], None)["broken"],
      {})

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
import sys as _s3; _s3.exit(1 if FAIL else 0)