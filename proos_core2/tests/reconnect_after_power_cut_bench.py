"""AN INTEGRATION STUCK AFTER A POWER CUT IS RELOADED ONCE ITS DEVICE ANSWERS — register 798.
Run: python3 tests/reconnect_after_power_cut_bench.py

Read on the box (796/797, 12 Oct 2026): after the power returned, the UniFi Network integration sat in "setup_error"
(the console answered before its site was listed, and the platform does not retry that error) until Dave reloaded it;
every Sonos room lost its address. Dave 18:06: "go on both". DRIVEN: the real reconnect.check, and Core's own
_reconnect_once lifted from server.py and run with the platform stood in. A real power cut is a MANUAL GATE.
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)

from proos import reconnect as R  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


def reset():
    R._TRIED.clear()
    R._SAID_NO_HOST.clear()


UNIFI = {"entry_id": "u1", "domain": "unifi", "title": "UniFi Network", "state": "setup_error"}
DATA = {"u1": {"host": "192.168.8.1", "port": 443, "site": "default"}}
up = {"192.168.8.1"}


def connect(addr, timeout):
    if addr[0] in up:
        class S:
            def close(self):
                pass
        return S()
    raise OSError("refused")


reloads, logs = [], []
rel = reloads.append
log = logs.append
t = 1000.0

# 1 · reading the address
check("1 · the address is read from the entry's own data (host + port)", R.target(DATA["u1"]), ("192.168.8.1", [443]))
check("1 · a url gives host and its scheme's port", R.target({"url": "https://10.0.0.5"}), ("10.0.0.5", [443]))
check("1 · no port named → https then http", R.target({"host": "10.0.0.6"}), ("10.0.0.6", [443, 80]))
check("1 · no address → nothing to ask", R.target({"site": "x"}), (None, []))

# 2 · device silent → no reload
reset(); up.clear()
out = R.check([UNIFI], DATA.get, rel, log, now=t, connect=connect)
check("2 · stuck but its device does not answer → left, said why, NOT reloaded",
      [out[0]["did"], reloads, logs], ["device_silent", [], []])

# 3 · device answers → one reload, logged
up.add("192.168.8.1")
out = R.check([UNIFI], DATA.get, rel, log, now=t + 1, connect=connect)
check("3 · its device answers → reloaded through the platform, once", [out[0]["did"], reloads], ["reloaded", ["u1"]])
check("3 · the Master Log says what was measured", [logs[-1]["action"], logs[-1]["host"], logs[-1]["try"], logs[-1]["ok"]],
      ["reload_integration", "192.168.8.1", 1, True])

# 4 · gap between tries
R.check([UNIFI], DATA.get, rel, log, now=t + 60, connect=connect)
check("4 · still stuck a minute later → no second reload inside the gap", reloads, ["u1"])
R.check([UNIFI], DATA.get, rel, log, now=t + 1 + R.RETRY_GAP_S, connect=connect)
check("4 · after the gap → the second try", reloads, ["u1", "u1"])

# 5 · gives up after MAX_TRIES
R.check([UNIFI], DATA.get, rel, log, now=t + 2 + 2 * R.RETRY_GAP_S, connect=connect)
out = R.check([UNIFI], DATA.get, rel, log, now=t + 3 + 3 * R.RETRY_GAP_S, connect=connect)
check("5 · at most %d tries per stuck spell, then left for a person" % R.MAX_TRIES,
      [len(reloads), out[0]["did"]], [R.MAX_TRIES, "gave_up"])

# 6 · loaded again ends the spell
R.check([dict(UNIFI, state="loaded")], DATA.get, rel, log, now=t + 4000, connect=connect)
check("6 · once the platform reports it loaded, the spell is over", R._TRIED, {})
R.check([UNIFI], DATA.get, rel, log, now=t + 5000, connect=connect)
check("6 · the NEXT power cut gets its own tries", len(reloads), R.MAX_TRIES + 1)

# 7 · never touch what is not stuck
reset(); reloads.clear()
R.check([dict(UNIFI, state="loaded"), dict(UNIFI, entry_id="u2", state="setup_retry"),
         dict(UNIFI, entry_id="u3", state="not_loaded"), dict(UNIFI, entry_id="u4", disabled_by="user")],
        lambda e: DATA["u1"], rel, log, now=t, connect=connect)
check("7 · loaded, retrying by itself, not loaded, or disabled by a person → never reloaded", reloads, [])

# 8 · no address
reset()
out = R.check([dict(UNIFI, entry_id="u9")], lambda e: {}, rel, log, now=t, connect=connect)
check("8 · stuck with no address in its entry → left for a person, not reloaded", [out[0]["did"], reloads], ["no_address", []])

# 9 · a failing reload is recorded as failed, not as done
reset(); logs.clear()


def bad(eid):
    raise RuntimeError("platform said no")


out = R.check([UNIFI], DATA.get, bad, log, now=t, connect=connect)
check("9 · a reload the platform refuses is logged as failed with its words", [out[0]["ok"], logs[-1]["ok"], "platform said no" in logs[-1]["error"]],
      [False, False, True])

# 10 · Core's own look, lifted from server.py and run: gated on auto_heal, platform's reload, Master Log
src = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
a = src.index("def _reconnect_once():")
b = src.index("def _reconnect_loop():")
ns = {}
emitted, reloaded = [], []


class Client:
    def config_entries(self):
        return [UNIFI]

    def reload_integration(self, eid):
        reloaded.append(eid)


class Journal:
    @staticmethod
    def emit(room, kind, ev):
        emitted.append((room, kind, ev["action"]))


import types  # noqa: E402
pe = types.ModuleType("proos.platform_entries")
pe.by_id = lambda eid: {"entry_id": eid, "data": DATA.get(eid)}
sys.modules["proos.platform_entries"] = pe
import proos  # noqa: E402
proos.platform_entries = pe
R.answers = (lambda real: (lambda h, p, c=None: real(h, p, connect)))(R.answers)
opts = {"auto_heal": False}
ns.update({"_opt": lambda k, d=None: opts.get(k, d), "_client": Client(), "_journal_mod": Journal})
exec(src[a:b], ns)
reset()
check("10 · auto_heal off → Core does nothing at all", [ns["_reconnect_once"](), reloaded], [[], []])
opts["auto_heal"] = True
reset()
ns["_reconnect_once"]()
check("10 · auto_heal on → the stuck entry is reloaded and the Master Log has it",
      [reloaded, emitted], [["u1"], [("site", "auto_heal", "reload_integration")]])
check("10 · Core starts the look at boot", "target=_reconnect_loop" in src)

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
