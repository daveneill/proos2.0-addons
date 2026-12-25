"""
Dismiss means acknowledged: the card stays listed, quiet, until its reading changes; it clears only when the fault is gone.
run: python3 tests/acknowledged_stays_quiet_until_it_changes_bench.py

REGISTER 926 item 5 (Dave, 17 Oct 2026, 13:53: "we need to address the dismiss as if a home was having a unit replaced or
something then dismiss should mean acknowledged and … if nothing changes then dismissed is cleared as if it was going to be
removed permanently then it would be deleted from UniFi Controller and then there should be no incidents"). Read on the
box before (1.0.971): POST /health/dismiss → 200, the card gone, back within 35 s — the scan re-opened it.
DRIVEN: healthmon.dismiss / _ensure / _sweep_clears on the box's own gear card, then server._one_answer with the incident
store stood in (as awareness_card_names_what_it_counts does). Fails on 1.0.975 (dismiss removes the card).
"""
import importlib.util
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_ack_")
from proos import netmap as _nm                                  # noqa: E402
_nm.load_registries = lambda *a, **k: ([], [], [])
from proos import healthmon as hm                                # noqa: E402

hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_ack2_"), "st.json")
PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


CID = "hm-d0aa2d1363"
GEAR = {"kind": "infra_down", "room": "Network", "slug": "network", "severity": "critical",
        "title": "Network gear offline — US 24 PoE 250W",
        "cause": "US 24 PoE 250W … has been offline to the network controller since 4:16 pm Tue 13 Oct (3 days, 23 hours, "
                 "from the platform's own history).", "subject": "gear_74:83:c2:0c:0d:65", "actions": []}


def mine():
    return [i for i in hm.incidents() if i.get("id") == CID]


hm._ensure(CID, dict(GEAR), quiet=True)
since = mine()[0]["since"]
got = hm.dismiss(CID)
check("Acknowledge keeps the card (it is still a fault, still listed)", len(mine()) == 1)
check("…marked acknowledged, with when", bool(mine()[0].get("acknowledged", {}).get("at")))
check("…and no longer counted as needing attention", hm.needs_attention(hm.incidents()) == [])

# the scan finds the same fault, its age words moving on: still acknowledged, same card, same open time
hm._ensure(CID, dict(GEAR, cause=GEAR["cause"].replace("3 days, 23 hours", "4 days")), quiet=True)
check("the same fault next scan (only its age words moved): STILL acknowledged",
      mine()[0].get("acknowledged") is not None and mine()[0]["since"] == since)
check("a scan that sees it keeps it (nothing clears an acknowledged fault but the fault going)",
      (hm._sweep_clears({CID}) or True) and len(mine()) == 1)

# something changes in the card's own reading → it asks again
hm._ensure(CID, dict(GEAR, severity="warning"), quiet=True)
check("its severity changes → the acknowledgement is lifted (something new)", mine()[0].get("acknowledged") is None)
hm.dismiss(CID)
hm._ensure(CID, dict(GEAR, severity="warning", title="Network gear offline — US 24 PoE 250W (and 2 more)"), quiet=True)
check("its title changes → lifted too", mine()[0].get("acknowledged") is None)

# the fault goes (switch back, or deleted from the UniFi controller) → the card clears, acknowledgement with it
hm.dismiss(CID)
hm._sweep_clears(set())
check("the fault is gone → the card clears", mine() == [])
hm._ensure(CID, dict(GEAR), quiet=True)
check("…and if it ever comes back it is a fresh card, asking for attention", mine()[0].get("acknowledged") is None)
check("an unknown id is a clean no-op", hm.dismiss("ghost") is None)

# the headline counts what still asks; acknowledged faults are named, never "All Systems Normal"
_spec = importlib.util.spec_from_file_location("proserver_ack", os.path.join(HERE, "..", "server.py"))
srv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(srv)


class HM:
    AUD_HOME = "home"

    def __init__(self, incs):
        self.incs = incs

    def incidents(self):
        return self.incs

    def for_audience(self, incs, aud):
        return [i for i in incs if i.get("audience") == "home"]


CALM = {"items": [{"entity": "x"}], "hero": {"headline": "All Systems Normal", "tone": "calm", "sub": "29 devices watched"},
        "summary": "All Systems Normal"}
ACKED = dict(GEAR, id=CID, acknowledged={"at": 1.0, "title": GEAR["title"], "severity": "critical"})
PUSH = {"id": "hm-404947887e", "title": "Phone Alerts Aren't Getting Through", "severity": "warning"}

srv._healthmon_mod = HM([ACKED, PUSH])
rep = srv._one_answer(CALM)
check("one acknowledged + one not → '1 Thing Needs Attention', naming only the one that asks",
      rep["hero"]["headline"] == "1 Thing Needs Attention" and rep["hero"]["things"] == [PUSH["title"]])
check("…the acknowledged one named separately", rep["hero"].get("acknowledged") == [GEAR["title"]])
check("…and the alarm total still counts both (nothing hidden)", rep.get("open_alarms") == 2)

srv._healthmon_mod = HM([ACKED])
rep = srv._one_answer(CALM)
check("only acknowledged faults → '1 Acknowledged Fault', amber — never 'All Systems Normal'",
      rep["hero"]["headline"] == "1 Acknowledged Fault" and rep["hero"]["tone"] == "noticing"
      and rep["summary"] == "1 Acknowledged Fault")
check("…naming it ('Seen: …')", rep["hero"].get("sub") == "Seen: " + GEAR["title"])

srv._healthmon_mod = HM([])
check("nothing open → the watcher's own calm words stand", srv._one_answer(CALM)["hero"]["headline"] == "All Systems Normal")

pro = open(os.path.join(HERE, "..", "apps", "pro.html"), encoding="utf-8").read()
check("Pro: the button reads Acknowledge, and an acknowledged card shows when instead of a button",
      ">Acknowledge</button>" in pro and ">Acknowledged '+esc(new Date(" in pro and ">Dismiss</button>" not in pro)
check("Pro: acknowledged cards are listed under Seen, below the ones that ask",
      "Seen — Quiet Until Something Changes" in pro and "ih.innerHTML=_attn.map(_hltCard).join('')" in pro)
check("Pro: Home's Needs Attention and the badge leave acknowledged cards out",
      "(_hltInc||[]).filter(i=>!i.acknowledged)" in pro and "const _attn=inc.filter(i=>!i.acknowledged);" in pro)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
