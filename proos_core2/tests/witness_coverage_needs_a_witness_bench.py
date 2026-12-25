"""
WITNESS COVERAGE IS NEVER A PASS WITH NO WITNESS — register 931a.
run: python3 tests/witness_coverage_needs_a_witness_bench.py

The audit Dave asked for (17 Oct 2026 22:29, "confirm … there are no other issues when not having a network
controller") read sweep.check_witnesses: with no network controller no device has a second signal, so no witness
fault can ever be raised — and the sweep answered CONFIRMED "every bound witness has testified". A pass earned by
having nothing to fail. Dave, 22:45: "Okay go". Silence must be earned (tenet 13).

DRIVEN: sweep.check_witnesses with a stand-in reader (Health's incidents and the device watch list, as
watcher.report gives it: items carrying "witness_sensor" when a second signal is bound). Fails on 1.0.980.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_wit_"))
from proos import sweep as SW                                    # noqa: E402

PASS, FAIL = 0, []
NOW = 1792240000.0


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


class R:
    def __init__(self, items=None, incs=None, watch_fails=False):
        self.items, self.incs, self.watch_fails = items or [], incs or [], watch_fails

    def incidents(self):
        return self.incs

    def watchers(self):
        if self.watch_fails:
            raise RuntimeError("watcher not running")
        return {"items": self.items}


def one(r):
    out = SW.check_witnesses(r, NOW)
    return out[0] if len(out) == 1 else out


ALONE = [{"entity": "media_player.study_tv", "name": "Study TV", "witness_sensor": None},
         {"entity": "media_player.office", "name": "Office", "witness_sensor": None}]
x = one(R(items=ALONE))
check("no network controller (no device has a second signal) → UNKNOWN, never confirmed",
      x["answer"] == SW.UNKNOWN and x["subject"] == "Witness coverage")
check("…saying why, with the count", "none of the 2 watched devices has a second signal" in x["words"])
x = one(R(items=[]))
check("nothing watched yet → UNKNOWN", x["answer"] == SW.UNKNOWN and "no devices are watched" in x["words"])
x = one(R(watch_fails=True))
check("the watch list unreadable → UNKNOWN with the reason", x["answer"] == SW.UNKNOWN and "watcher not running" in x["words"])
MIX = [{"entity": "media_player.fr_tv", "name": "Family Room TV", "witness_sensor": "device_tracker.tv"},
       {"entity": "remote.fr_atv", "name": "Family Room Apple TV", "witness_sensor": "device_tracker.atv"},
       {"entity": "media_player.office", "name": "Office", "witness_sensor": None}]
x = one(R(items=MIX))
check("witnesses bound and none faulted (Dave's house box) → CONFIRMED, as before",
      x["answer"] == SW.CONFIRMED and "every bound witness has testified" in x["words"])
check("…now saying how many are covered and how many are on state alone",
      "2 of 3 devices have a second signal" in x["words"] and "1 on state alone" in x["words"])
x = one(R(items=MIX[:2]))
check("all covered → no 'on state alone' tail", x["answer"] == SW.CONFIRMED and "on state alone" not in x["words"])
out = SW.check_witnesses(R(items=MIX, incs=[{"kind": "missing_witness", "subject": "Office", "title": "Office has no witness"}]), NOW)
check("a witness fault on Health is still a PROBLEM, unchanged", [i["answer"] for i in out] == [SW.PROBLEM])

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
