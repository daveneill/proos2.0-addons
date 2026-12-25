"""ONE HEALTH ANSWER — Dave's rulings of 5 Oct 2026, driven through the real code.
(The sweep headline as a checklist is pinned in the_full_sweep_confirms_not_assumes_bench.py.)
Run: python3 tests/health_one_answer_bench.py

BEHAVIOUR:
 1. the header says what the page lists: open incidents over a calm watcher → "N Things Need Attention", with
    the watcher's words kept underneath; zero alarms → the watcher's own calm stands
 2. an alarm list that cannot be read is never calm: "Health Can't Be Read Right Now"
 3. a network controller that cannot be read is BLIND: gear already down stays down,
    and Health raises "Can't See the Network Gear" — it is never read as "no gear down"
 4. with no controller configured at all, nothing is claimed either way
 5. an old log error becomes an alarm only if a live check of that integration's devices
    fails NOW; a device reporting now turns it into "OK now", with no card
"""
import importlib.util
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_oneanswer_")
_spec = importlib.util.spec_from_file_location("proserver_one", os.path.join(HERE, "..", "server.py"))
srv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(srv)
from proos import healthmon as HM  # noqa: E402
from proos import sweep as SW  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


CALM = {"items": [{"entity": "x"}], "hero": {"headline": "All Systems Normal", "tone": "calm", "sub": "1 device watched"}}


class FakeHM:
    def __init__(self, incs):
        self.incs = incs

    def incidents(self):
        if isinstance(self.incs, Exception):
            raise self.incs
        return self.incs


# 1 · REGISTER 689 (Dave, 6 Oct 2026): the header is the WATCHER'S answer — each device's
# state read from the platform. ProOS's incident list no longer overrides it ("it even says
# 1 Open Alarm then you go to it and it says all is okay"). Replaces the 5 Oct fold (680).
# RE-PINNED WITH CAUSE, 16 Oct 2026 (register 897; Dave 12:31 "A"): Pro's Home lists these incidents under Needs
# Attention again (stage 3, the approved catalogue), and the box showed "All Systems Normal" directly above a critical
# card — the header and the page disagreeing, which is 689's complaint turned round. The rule kept: the header says
# what the page under it shows. Open incidents over a calm watcher → "N Things Need Attention"; none → calm stands.
class _HMA(FakeHM):
    AUD_HOME = "home"

    def for_audience(self, incs, aud):
        return [i for i in incs if i.get("audience") == "home"]


srv._healthmon_mod = _HMA([{"id": "a"}, {"id": "b"}])
r = srv._one_answer(CALM)
check("1 · open incidents over a calm watcher: the header says them, never 'All Systems Normal' above them (897)",
      (r["hero"]["headline"], r["hero"]["tone"], r["hero"].get("watcher_headline")),
      ("2 Things Need Attention", "attention", "All Systems Normal"))
check("1 · …the count is in the payload", r["open_alarms"], 2)
srv._healthmon_mod = _HMA([{"id": "a"}])
check("1 · one incident: '1 Thing Needs Attention'", srv._one_answer(CALM)["hero"]["headline"], "1 Thing Needs Attention")
srv._healthmon_mod = _HMA([{"id": "a"}, {"id": "b", "audience": "home"}])
check("1 · a homeowner's header counts only what the homeowner is shown",
      srv._one_answer(CALM, home_only=True)["hero"]["headline"], "1 Thing Needs Attention")
srv._healthmon_mod = _HMA([])
check("1 · no incidents: the watcher's calm stands", srv._one_answer(CALM)["hero"]["headline"], "All Systems Normal")
srv._healthmon_mod = FakeHM([{"id": "a"}, {"id": "b"}])
FAULTY = {"items": [{"entity": "x"}], "hero": {"headline": "Office TV — needs attention", "tone": "attention", "sub": "1 device watched"}}
h = srv._one_answer(FAULTY)["hero"]
check("1 · a device the watcher reads as faulty is the header, in its own words",
      (h["headline"], h["tone"]), ("Office TV — needs attention", "attention"))

# 2 · an unreadable incident list changes nothing the watcher read; it is not counted
srv._healthmon_mod = FakeHM(RuntimeError("store unreadable"))
r = srv._one_answer(CALM)
check("2 · an unreadable incident list: the watcher's answer stands, the count is unknown (None)",
      (r["hero"]["headline"], r["open_alarms"]), ("All Systems Normal", None))

# 3
HM.STATE_PATH = os.path.join(os.environ["PROOS_DATA_DIR"], "health_state.json")
HM._loaded = True
HM._open.clear()
down_id = HM._iid("infra_down", "network", "gear_aa")
HM._open[down_id] = {"id": down_id, "kind": "infra_down", "title": "Network gear offline — Rack Switch"}
HM._gear_down = ["Rack Switch"]
HM.NET_CLIENT = None
HM.GEAR_FN = lambda: None
seen = set()
HM._infra_check(time.time(), {}, seen)
blind_id = HM._iid("network_blind", "network", "controller")
check("3 · a blind controller keeps the switch that was down, down", down_id in seen)
check("3 · …and the down list is not wiped", HM._gear_down, ["Rack Switch"])
check("3 · …and Health says it can't see the network gear",
      (blind_id in seen, (HM._open.get(blind_id) or {}).get("title")), (True, "Can't See the Network Gear"))


def _raise():
    raise RuntimeError("controller timeout")


HM.GEAR_FN = _raise
seen = set()
HM._infra_check(time.time(), {}, seen)
check("3 · a controller that raises is blind too", blind_id in seen and down_id in seen)

# 4
HM.GEAR_FN = None
seen = set()
HM._infra_check(time.time(), {}, seen)
check("4 · no controller configured: nothing claimed, no blind card", (blind_id in seen, HM._gear_down), (False, []))

# 4b · REGISTER 688 (Dave, 6 Oct 2026): the server always wires GEAR_FN, and it
# answers None both when the controller is silent AND when the home has no network
# integration at all. Only the first is blindness. A home with no network
# integration gets no card — and a card left from before the integration was
# removed is closed.
HM._open[blind_id] = {"id": blind_id, "kind": "network_blind", "title": "Can't See the Network Gear"}
HM.GEAR_FN = lambda: None
HM.GEAR_CONFIGURED_FN = lambda: False
seen = set()
HM._infra_check(time.time(), {}, seen)
check("4b · no network integration: no blind card, and the old one is closed",
      (blind_id in seen, blind_id in HM._open, HM._gear_down), (False, False, []))
HM.GEAR_CONFIGURED_FN = lambda: True
seen = set()
HM._infra_check(time.time(), {}, seen)
check("4b · a network integration that does not answer is still blind (5 Oct ruling)", blind_id in seen)
HM.GEAR_CONFIGURED_FN = None

# 5
NOW = time.time()
ENTRIES = [{"entry_id": "ce_tv", "domain": "samsungtv_smart", "title": "Family Room TV", "state": "loaded"}]
REGS = [{"entry_id": "ce_tv", "data": {"host": "192.168.8.160"}}]
MEMBERS = [("Family Room", "family_room", "media_player.fr_tv", "display")]
ENT_DEV = {"media_player.fr_tv": "d_tv"}
DEV_ENTRIES = {"d_tv": ["ce_tv"]}
LOG = [{"name": "custom_components.samsungtv_smart.media_player", "level": "ERROR",
        "message": ["[192.168.8.160] Unable to send commands"], "timestamp": NOW - 3600, "count": 15}]


class R:
    def __init__(self, states, entries=ENTRIES):
        self._s, self._e = states, entries

    def config_entries(self):
        return self._e

    def system_log(self):
        return LOG

    def states(self):
        return self._s


SW.ACTED_PATH = os.path.join(os.environ["PROOS_DATA_DIR"], "acted.json")
ok = SW.check_log_words(R({"media_player.fr_tv": {"state": "off"}}), NOW, MEMBERS, ENT_DEV, DEV_ENTRIES, REGS)
check("5 · last night's error, device reporting now: confirmed 'OK now', no card",
      [(i["answer"], i["card"], "OK now" in i["words"]) for i in ok], [("confirmed", False, True)])
bad = SW.check_log_words(R({"media_player.fr_tv": {"state": "unavailable"}}), NOW, MEMBERS, ENT_DEV, DEV_ENTRIES, REGS)
check("5 · the same error with the device failing now: an alarm card",
      [(i["answer"], i["card"]) for i in bad], [("problem", True)])
ret = SW.check_log_words(R({"media_player.fr_tv": {"state": "on"}},
                           [dict(ENTRIES[0], state="setup_retry")]), NOW, MEMBERS, ENT_DEV, DEV_ENTRIES, REGS)
check("5 · an integration the platform reports as not loaded is failing now",
      [(i["answer"], i["card"], "setup_retry" in i["words"]) for i in ret], [("problem", True, True)])

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
