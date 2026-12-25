"""Witness integrity bench — run: python3 tests/witness_integrity_bench.py

MOTIVATING FAILURE (Dave, 14 Aug 2026, the morning after a factory reset).
Health showed three cards — "Living Room / Family Room / Bedroom — source has
no network witness" — and he read the entity id on them, `..._shield_2`, as the
Google Cast twin coming back: "I thought we sorted this with the shield showing
separate google cast."

Measured on his box, the cards were about the RIGHT device (the Cast twin took
the clean entity id first, so the real committed Android TV source is the `_2`
one). The defect was the other three rooms — the SILENT ones:

  * the traffic-witness list bound three Apple TVs to `sensor.*_data_rate_*`
    entities that DO NOT EXIST in Home Assistant (UniFi's bandwidth sensors are
    switched off), and
  * it bound the three Shields by the CAST twin's entity id, which is not a
    source in any committed room.

Six bindings, not one of which could ever testify. Three rooms said so
honestly; three rooms were counted as covered and said nothing. A surface
claiming a power it does not have — the fault class this product exists to
kill, and the worse half of it, because a false PASS is silent.

THE RULE PINNED HERE: **a binding that cannot testify is not a witness.**
  1. sensors that do not exist  -> not a witness
  2. a key that is not a source -> not a witness
  3. never counted as coverage, on any surface
  4. when NOTHING can testify, the home does not get one nagging card per
     source — it gets ONE card naming the real fault (and the per-source
     coverage gap keeps working when SOME witnesses are genuinely live)
  5. blind is not broken: with no snapshot to judge against, ProOS accuses
     nothing
  6. the new card speaks the home's words — friendly names, no entity ids
     (register 123), since an entity id on the glass is what made this
     unreadable in the first place
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))

os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_wit_"))

from proos import netevidence as ne                              # noqa: E402
from proos import netmap as _nm                                  # noqa: E402
_nm.load_registries = lambda *a, **k: ([], [], [])
from proos import healthmon as hm                                # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# ── 1 · classify: the four verdicts, called ────────────────────────────────
LIVE_IDS = ["media_player.lr_shield_2", "sensor.shield_lr_data_rate_2",
            "media_player.lr_shield", "media_player.br_atv"]
SRCS = ["media_player.lr_shield_2", "media_player.br_atv"]

W = {
    # good: sensor exists AND the key is a source
    "media_player.br_atv": {"sensors": ["sensor.shield_lr_data_rate_2"],
                            "min": 0.25},
    # the Apple TV case: bound to sensors that are not in HA
    "media_player.lr_shield_2": {"sensors": ["sensor.gone_1", "sensor.gone_2"],
                                 "min": 0.25},
    # the Cast twin case: a real entity, but not a source in any room
    "media_player.lr_shield": {"sensors": ["sensor.shield_lr_data_rate_2"],
                               "min": 0.25},
}
cl = ne.classify(W, LIVE_IDS, SRCS)

check("a binding with a live sensor on a real source IS a witness",
      "media_player.br_atv" in cl["real"])
check("a binding whose sensors are not in HA is NOT a witness",
      "media_player.lr_shield_2" in cl["broken"])
check("  …and the reason is recorded, not guessed",
      cl["broken"]["media_player.lr_shield_2"]["reasons"], ["sensors_missing"])
check("a binding on an entity that is not a source is NOT a witness",
      "media_player.lr_shield" in cl["broken"])
check("  …named as such (the Google Cast twin case)",
      cl["broken"]["media_player.lr_shield"]["reasons"], ["not_a_source"])
check("real + broken accounts for every binding, none invented",
      len(cl["real"]) + len(cl["broken"]), len(W))

# one sensor of two surviving still measures traffic — still a witness
cl2 = ne.classify({"media_player.br_atv":
                   {"sensors": ["sensor.shield_lr_data_rate_2", "sensor.gone"],
                    "min": 0.25}}, LIVE_IDS, SRCS)
check("a binding keeps testifying while ONE of its sensors survives",
      "media_player.br_atv" in cl2["real"])
check("  …and the missing one is still recorded for the record",
      cl2["real"]["media_player.br_atv"].get("missing"), ["sensor.gone"])

# a binding with no sensors at all is not a witness either
check("a binding with no sensors at all is not a witness",
      "media_player.br_atv" in ne.classify(
          {"media_player.br_atv": {"sensors": [], "min": 0.25}},
          LIVE_IDS, SRCS)["broken"])

# BLIND IS NOT BROKEN — no snapshot means no accusation
blind = ne.classify(W, [], None)
check("with nothing to judge against, no binding is called broken",
      blind["broken"], {})
check("  …and nothing is quietly promoted either — all still counted",
      len(blind["real"]), len(W))
# sourcehood is only judged when the source list is supplied
check("sourcehood is not judged when the source list is unknown",
      "media_player.lr_shield" in ne.classify(W, LIVE_IDS, None)["real"])


# ── 2 · the sweep: what Health actually shows ──────────────────────────────
class _T:
    now = 1_000_000.0

    @staticmethod
    def time():
        return _T.now


class _J:
    @staticmethod
    def emit(*a, **k):
        pass

    @staticmethod
    def broadcast(*a, **k):
        pass


hm.time = _T
hm.journal = _J
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_hmw_"), "st.json")


class _Act:
    def __init__(self, key, src):
        self.key = key
        self.source_eid = src
        self.targets = []
        self.provisional = False


class _Ctrl:
    _record_fault = None

    def __init__(self, acts):
        self.activities = acts


ROOMS = {"living_room": {"committed": True, "name": "Living Room",
                         "area_id": "living_room"},
         "bedroom": {"committed": True, "name": "Bedroom",
                     "area_id": "bedroom"}}
ACTS = {"Living Room": _Ctrl({"watch_shield":
                              _Act("watch_shield",
                                   "media_player.lr_shield_2")}),
        "Bedroom": _Ctrl({"watch_atv":
                          _Act("watch_atv", "media_player.br_atv")})}


class _Proj:
    @staticmethod
    def load():
        return {"areas": ROOMS}


def snap(with_rate=False):
    s = {
        "media_player.lr_shield_2": {"state": "off",
                                     "attributes": {"friendly_name":
                                                    "Living Room Shield"}},
        "media_player.lr_shield": {"state": "off",
                                   "attributes": {"friendly_name":
                                                  "Living Room Shield"}},
        "media_player.br_atv": {"state": "off",
                                "attributes": {"friendly_name":
                                               "Bedroom Apple TV"}},
    }
    if with_rate:
        s["sensor.shield_lr_data_rate_2"] = {"state": "0.0", "attributes": {}}
    return s


def sweep(witnesses, with_rate=False):
    hm.scan(snap(with_rate), _Proj, lambda r: ACTS[r], witnesses)


def kinds(k):
    return [i for i in hm.incidents() if i["kind"] == k]


# THE LIVE BOX, 14 Aug: every binding broken — sensors gone, and the Shield
# bound by the twin's id.
BROKEN_MAP = {
    "media_player.br_atv": {"sensors": ["sensor.gone_a"], "min": 0.25},
    "media_player.lr_shield": {"sensors": ["sensor.gone_b"], "min": 0.25},
}
sweep(BROKEN_MAP)
check("nothing can testify -> ONE honest card, not one nag per source",
      len(kinds("witness_broken")), 1)
check("  …and the per-source coverage nag does not fire at all",
      len(kinds("missing_witness")), 0)

inc = kinds("witness_broken")[0]
check("  …it is a warning: a claimed power that was silently absent",
      inc["severity"], "warning")
blob = (inc.get("title") or "") + " " + (inc.get("cause") or "")
check("  …it speaks the home's words — the devices are NAMED",
      ("Living Room Shield" in blob) and ("Bedroom Apple TV" in blob))
check("  …and no entity id ever reaches the glass (register 123)",
      ("media_player." in blob) or ("sensor." in blob) or ("_2" in blob),
      False)
# PIN REWRITTEN 14 Aug (register 147), stated not weakened: this asserted the
# card said "no longer in Home Assistant" — words that must never reach a
# screen in a white-label product, and my own break of rule 13. The CHECK is
# unchanged (the card must say the sensors are gone); only the words it looks
# for are now the home's own. core_card_words_bench.py enforces the rule itself.
check("  …it says the sensors are gone",
      "no longer exist" in blob)
check("  …and it says the other binding points at something that is not a "
      "source", "not a source" in blob)
check("  …no button that cannot work (register 126) — it offers no repair",
      inc.get("actions"), [])

# SOME witnesses genuinely live -> the coverage gap goes back to work.
MIXED = {"media_player.br_atv": {"sensors": ["sensor.shield_lr_data_rate_2"],
                                 "min": 0.25}}
sweep(MIXED, with_rate=True)
check("with a real witness present, an unbound source is a coverage gap "
      "again", len(kinds("missing_witness")), 1)
check("  …and the integrity card is gone, because nothing is broken",
      len(kinds("witness_broken")), 0)
check("  …the witnessed source is NOT accused",
      [i for i in kinds("missing_witness")
       if "Bedroom" in (i.get("title") or "")], [])

# and the card clears itself when the sensors come back
sweep(BROKEN_MAP)
check("the card re-opens while the fault is real",
      len(kinds("witness_broken")), 1)
sweep({})
check("no bindings at all -> nothing to be broken, the card clears",
      len(kinds("witness_broken")), 0)


# ── 3 · coverage counts only what can testify ──────────────────────────────
class _FakeClient:
    @staticmethod
    def _req(method, path, *a, **k):
        return [{"entity_id": "media_player.lr_shield_2"},
                {"entity_id": "media_player.br_atv"}]


class _P2:
    @staticmethod
    def load():
        return {"areas": {"living_room": {
            "committed": True, "name": "Living Room",
            "sources": [{"entity": "media_player.lr_shield_2"}]}}}


ne._DATA = os.path.join(tempfile.mkdtemp(prefix="proos_nev_"), "w.json")
# RE-PINNED 14 Sep 2026 (register 453), not weakened: the broken binding is
# COMMITTED as Pro commits it, instead of arriving through the add-on option
# string that no longer exists. The rule driven below is untouched — a
# binding whose sensor is not on the platform is not coverage.
ne.save_witness("media_player.lr_shield_2", ["sensor.gone_x"], 0.25)
rep = ne.inspect(_FakeClient, _P2)
check("a source bound to a sensor that does not exist is NOT covered",
      rep["coverage"]["covered"], 0)
check("  …and Pro is told the binding is broken, not that it is missing",
      len(rep.get("broken") or {}), 1)
check("  …the source row does not claim a witness",
      rep["sources"][0]["witness"], None)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
