"""THE WITNESS RUNG IS OPTIONAL — no controller, no accusation; and the
binding lives in ONE place.
Run: python3 tests/witness_rung_optional_bench.py

14 Sep 2026, register 453. Dave, on a box he had just factory reset and put
nothing in yet: "why am I seeing this incident?" — "Traffic witnesses are
not working", naming three Shields and three Apple TVs. He had committed
nothing; the reset had wiped Core's own store.

CAUSE, read from the box: the bindings came from the ADD-ON OPTION
`traffic_witnesses`, typed in months ago and kept as a "bootstrap/legacy
path". A factory reset wipes Core's store; it cannot reach the add-on's
options. So the option put six ghost bindings back on every boot, naming
UniFi data-rate sensors that the restored baseline (no UniFi integration)
does not have. Core's own clean-up could not win either: it writes a
tombstone into the file the reset had just wiped, and the option returned
the next boot. A second copy of an installer fact — the mirror ruling's own
class (13 Sep) — and a bin that could not be emptied (14 Sep).

Dave's rule, stated: traffic witnesses are an OPTION, not a requirement —
"auto linked upon a network controller like UniFi or later TP-Link Omada".
With no controller in the home ProOS must not say anything needs linking.

RULES DRIVEN (the real modules, the platform faked):
 1. there is no bootstrap option: load_witnesses takes no option argument,
    no module reads `traffic_witnesses`, and ctlbridge's parser for that
    string is gone — the committed file is the only source of a binding
 2. the committed file still rules: save, read back, tombstone
 3. certified_present: the platform's own word — a certified provider's
    config entry → True; none → False; unreadable → None (never a guess),
    and a PLANNED provider (Omada today) is not "present"
 4. no certified provider → NO witness card. The rung does not apply, so
    nothing "needs linking"
 5. a provider IS present and a binding's sensors are gone → the card
    still opens, word for word as before
 6. unknown (no platform in hand) is not "absent" — the card behaves as it
    always did
 7. no false pass either way: a binding whose sensors do not exist is
    never counted as real, controller or no controller
"""
from __future__ import annotations

import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_wro_"))

PASS = 0
FAIL = []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s  wanted %r got %r" % (name, want, got))


def bare(src):
    return "\n".join(l for l in src.splitlines() if not l.lstrip().startswith("#"))


def read(*p):
    return open(os.path.join(ROOT, *p), encoding="utf-8").read()


from proos import netevidence as ne                               # noqa: E402

# 1 · the bootstrap option is gone, everywhere
import inspect as _isp                                            # noqa: E402

check("load_witnesses takes no option string — the committed file is the source",
      list(_isp.signature(ne.load_witnesses).parameters), [])
check("  …nor do autobind and inspect carry one",
      ("option_raw" in _isp.signature(ne.autobind).parameters,
       "option_raw" in _isp.signature(ne.inspect).parameters), (False, False))
SRC = {n: bare(read("proos", n + ".py"))
       for n in ("netevidence", "ctlbridge", "healthmon")}
SRC["server"] = bare(read("server.py"))
# The retired option is NAMED in netevidence's docstring on purpose — that is
# the lesson (the same way live_ha names the dead REST index it must not call).
# What must be gone is every READ of it.
for n, s in SRC.items():
    check("  …no module reads the add-on option: %s.py" % n,
          '_opt("traffic_witnesses"' in s or "option_raw" in s, False)
check("  …the string parser for it is gone from ctlbridge",
      ("def parse_witnesses" in SRC["ctlbridge"],
       "parse_witnesses" in SRC["server"]), (False, False))
CFG = read("config.yaml")
check("  …and the add-on no longer offers the option at all "
      "(named in a comment as history, offered nowhere)",
      [l for l in CFG.splitlines()
       if l.startswith("  traffic_witnesses")], [])

# 2 · the committed file is still the record
ne._DATA = os.path.join(tempfile.mkdtemp(prefix="proos_w_"), "w.json")
ne.save_witness("media_player.study_atv", ["sensor.atv_study_data_rate_2"], 0.3)
w = ne.load_witnesses()
check("a binding committed through Pro is kept and read back",
      (w.get("media_player.study_atv") or {}).get("sensors"),
      ["sensor.atv_study_data_rate_2"])
ne.save_witness("media_player.study_atv", None, None)
check("  …and a cleared one is gone", "media_player.study_atv" in ne.load_witnesses(), False)


# 3 · certified_present — the platform's own word
class C:
    def __init__(self, entries=(), raise_it=False):
        self.entries = [{"domain": d, "entry_id": e} for d, e in entries]
        self.raise_it = raise_it

    def config_entries(self, domain=None):
        if self.raise_it:
            raise RuntimeError("platform not answering")
        return [e for e in self.entries if domain is None or e["domain"] == domain]


check("a certified provider's config entry on the platform → present",
      ne.certified_present(C((("unifi", "E1"),))), True)
check("  …no entry at all → absent, stated as a fact",
      ne.certified_present(C()), False)
check("  …unreadable → None: never a guess either way",
      (ne.certified_present(C(raise_it=True)), ne.certified_present(None)), (None, None))
check("  …a PLANNED provider is not a present one (Omada, until it is certified)",
      ne.certified_present(C((("omada", "E9"),))), False)
check("  …and a provider that carries no traffic witnesses does not answer for them",
      ne.certified_present(C((("unifiprotect", "E2"),))), False)

# 4-6 · the card
from proos import healthmon as hm                                 # noqa: E402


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
SNAP = {"media_player.br_shield": {"state": "off",
                                   "attributes": {"friendly_name": "Bedroom Shield"}}}
WIT = {"media_player.br_shield": {"sensors": ["sensor.gone"], "min": 0.25}}


def cards(client, witnesses=WIT, srcs=None):
    hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_wro_hm_"), "st.json")
    hm._open.clear()
    hm.CLIENT = client
    hm._witness_integrity(set(), SNAP, witnesses, srcs)
    return [i for i in hm.incidents() if i["kind"] == "witness_broken"]


check("NO certified provider → no card: nothing needs linking in a home "
      "with no network controller", cards(C()), [])
c1 = cards(C((("unifi", "E1"),)))
check("a provider IS present and the sensors are gone → the card still opens",
      len(c1), 1)
# Register 2021 (Dave, 18 Dec 2026: no courtroom words): the title now reads "Traffic checks".
check("  …with the same words", c1[0]["title"], "Traffic checks are not working")
check("  …naming the device in the home's own words, never an id",
      ("Bedroom Shield" in c1[0]["cause"], "media_player." in c1[0]["cause"]), (True, False))
check("unknown (no platform in hand) is not absent — the card behaves as it did",
      len(cards(None)), 1)
check("  …and an unreadable platform likewise accuses nothing new, nor excuses",
      len(cards(C(raise_it=True))), 1)

# 7 · no false pass, either way
check("a binding whose sensors do not exist is NEVER counted as real — "
      "with a controller or without one",
      (ne.classify(WIT, SNAP.keys(), None)["real"],
       list(ne.classify(WIT, SNAP.keys(), None)["broken"])),
      ({}, ["media_player.br_shield"]))

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
