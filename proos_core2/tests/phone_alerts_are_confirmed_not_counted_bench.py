"""Phone alerts are confirmed by what happened, not by counting phones — plan B1 (3 Oct 2026).
Run: python3 tests/phone_alerts_are_confirmed_not_counted_bench.py

On Dave's box no alert had ever reached a phone: Core dropped every one at "no Apple push key
loaded", the platform logged 12 errors, and the sweep said "3 phones can receive alerts —
confirmed". Nothing on Health said a word.

BEHAVIOUR, driven:
 1. a phone whose last alert failed opens a critical Health card naming the phone and the reason
 2. two phones failing are one card naming both
 3. the next alert getting through clears the card on the next scan
 4. phones with no failures open nothing
"""
import os
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_pa_"))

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


class _J:
    @staticmethod
    def emit(*a, **k):
        pass

    @staticmethod
    def broadcast(*a, **k):
        pass


hm.journal = _J
hm.STATE_PATH = os.path.join(tempfile.mkdtemp(prefix="proos_pa2_"), "st.json")
ST = {}
hm.PUSH_STATUS_FN = lambda: ST


def scan():
    seen = set()
    hm.push_check(seen)
    hm._sweep_clears(seen)
    return [i for i in hm.incidents() if i["kind"] == "push_failing"]


ST["iPhone"] = {"ok": False, "words": "no Apple push key is loaded in ProOS Core", "at": 1_790_000_000}
c = scan()
check("1 · a failed alert opens one card", len(c), 1)
check("1 · …critical", c[0]["severity"] if c else None, "critical")
check("1 · …naming the phone and the reason", bool(c) and "iPhone" in c[0]["cause"] and "no Apple push key" in c[0]["cause"])
ST["iPad"] = {"ok": False, "words": "no Apple push key is loaded in ProOS Core", "at": 1_790_000_010}
c = scan()
check("2 · two phones failing are one card naming both", (len(c), "iPad" in c[0]["cause"] and "iPhone" in c[0]["cause"]), (1, True))
ST["iPhone"] = {"ok": True, "words": "delivered to Apple", "at": 1_790_000_100}
ST["iPad"] = {"ok": True, "words": "delivered to Apple", "at": 1_790_000_100}
check("3 · the next alerts getting through clear it", scan(), [])
ST.clear()
check("4 · nothing failing opens nothing", scan(), [])

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
