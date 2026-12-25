"""
THE ENGINE WEARS OUR NAME ON THE NETWORK.
Run: python3 tests/the_engine_wears_our_name_bench.py

Register 557, 21 Sep 2026.

MOTIVATING FAILURE (Dave, in his own words)
-------------------------------------------
    "I cant have Music Assistant show in native client apps"

MEASURED ON THE BOX BEFORE WRITING A LINE OF THIS. The engine's own
unauthenticated /info answered:

    {"server_version": "2.9.5", "schema_version": 31,
     "homeassistant_addon": true, "name": null}

`name` is what the engine calls itself on the network, and it had NEVER BEEN
SET. So every client that asks gets the engine's built-in name instead of the
product's, and it shows up in apps ProOS does not own.

WHY COMMISSIONING AND NOT A SCREEN
----------------------------------
ma.py's own docstring says what it is for: "so ProOS can commission the engine
-- list/enable/disable providers and players, run a provider's setup form --
without anyone opening its web UI. This is what makes 'all of it in ProCore'
possible." A white-label product cannot depend on a dealer remembering to type
the product's own name into a screen it is trying to keep them out of.

THE RULES BEING PINNED
----------------------
1. The name comes from the ONE mapping that already decides the product's
   names (register 348, assist.product_words), never a fresh literal, so a
   rename moves the network name with everything else.
2. EVERY OTHER KEY GOES BACK UNTOUCHED. The engine's save takes the whole
   webserver block; sending only our key would wipe its own address, port and
   certificates. This is the one way this build could break a working system.
3. The key is FOUND in what the engine actually holds, never written blind.
   An engine too old to have the setting is REPORTED and nothing is changed.
4. Success is claimed from the ENGINE'S READ-BACK, not from the write being
   accepted -- the register 445 lesson, applied again.
5. A value may arrive bare or wrapped in an entry. Both shapes are handled,
   because this runs against an engine the build cannot interrogate first and
   guessing which one would be a coin toss on a live system.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos.ma import MaCommissioner, _product_name                # noqa: E402
from proos.assist import (product_words, MUSIC_PRODUCT_NAME,      # noqa: E402
                          _PRODUCT_WORDS)

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(f"{name}: wanted {want!r} got {got!r}")
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


WEB_KEYS = {"base_url": "http://192.168.8.240:8095", "bind_port": 8095,
            "enable_ssl": False, "ssl_certificate": "/ssl/full.pem",
            "bind_ip": "0.0.0.0", "log_level": "GLOBAL"}


class Fake(MaCommissioner):
    """The engine, answering. Records every command it is given."""

    def __init__(self, values, info_name="ProOS Music", rows=None):
        super().__init__(lambda: ("h", 8095, "t"))
        self._values = dict(values)
        self._info_name = info_name
        self._rows = rows if rows is not None else [
            {"domain": "tasks", "values": {}},
            {"domain": "webserver", "values": dict(values)},
            {"domain": "streams", "values": {"bind_port": 8097}},
        ]
        self.sent = []

    def _admin_command(self, command, **args):
        self.sent.append((command, args))
        if command == "config/core":
            return self._rows
        if command == "config/core/save":
            return {"ok": True}
        raise AssertionError("unexpected command " + command)

    def server_info(self, timeout=6.0):
        return {"name": self._info_name}


# ── 1 · THE NAME IS THE PRODUCT'S, FROM THE ONE MAPPING ─────────────────────
check("the network name is the product's name", _product_name(), "ProOS Music")
check("  ...and it comes from the mapping, not a fresh literal",
      _product_name(), MUSIC_PRODUCT_NAME)
check("    ...the mapping being the one that renames the supplier everywhere",
      MUSIC_PRODUCT_NAME, _PRODUCT_WORDS[0][1])
# If the product is ever renamed, this moves with it rather than being missed.
check("      ...so a rename of the product would move it",
      product_words(_PRODUCT_WORDS[0][0]), _product_name())
# AND ma.py MUST NOT SPELL THE SUPPLIER'S NAME TO ASK FOR OURS. The first cut
# called product_words("<supplier>") in ma.py and platform_words_bench went
# red: that is a served string carrying the supplier's brand. The name is
# imported instead. This check keeps it imported.
# SAME TWO EXCLUSIONS AS platform_words_bench, DELIBERATELY: a docstring and a
# print are RECORDS of what this module talks to, not words ProOS serves. My
# first cut of this check harvested every string constant and went red on
# ma.py's own module docstring -- which is exactly the distinction the platform
# bench already draws, and a check that cannot draw it would teach the next
# reader to delete a true description of the file.
import ast as _ast                                                # noqa: E402
import proos.ma as _ma_mod                                        # noqa: E402
_tree = _ast.parse(open(_ma_mod.__file__, encoding="utf-8").read())
_skip = set()
for _n in _ast.walk(_tree):
    if isinstance(_n, (_ast.Module, _ast.ClassDef,
                       _ast.FunctionDef, _ast.AsyncFunctionDef)):
        _b = getattr(_n, "body", None) or []
        if _b and isinstance(_b[0], _ast.Expr) and isinstance(_b[0].value, _ast.Constant) \
                and isinstance(_b[0].value.value, str):
            _skip.add(id(_b[0].value))
    if isinstance(_n, _ast.Call) and getattr(_n.func, "id", "") == "print":
        for _a in _ast.walk(_n):
            if isinstance(_a, _ast.Constant):
                _skip.add(id(_a))
_served = [n.value for n in _ast.walk(_tree)
           if isinstance(n, _ast.Constant) and isinstance(n.value, str)
           and id(n) not in _skip]
check("        ...and the commissioning module never SERVES the supplier's name",
      [l for l in _served if _PRODUCT_WORDS[0][0] in l], [])

# ── 2 · EVERY OTHER KEY GOES BACK UNTOUCHED ─────────────────────────────────
vals = dict(WEB_KEYS, server_name=None)
f = Fake(vals)
r = f.set_server_name()
saved = [a for (c, a) in f.sent if c == "config/core/save"]
check("the engine is asked to save exactly once", len(saved), 1)
sent_values = saved[0]["values"] if saved else {}
check("  ...into the webserver block",
      saved[0]["domain"] if saved else None, "webserver")
check("    ...carrying the engine's own address back unchanged",
      sent_values.get("base_url"), WEB_KEYS["base_url"])
check("    ...and its port, certificate and bind address",
      (sent_values.get("bind_port"), sent_values.get("ssl_certificate"),
       sent_values.get("bind_ip")),
      (WEB_KEYS["bind_port"], WEB_KEYS["ssl_certificate"], WEB_KEYS["bind_ip"]))
check("      ...no key is dropped",
      sorted(sent_values.keys()), sorted(vals.keys()))
check("  ...and our key now holds the product's name",
      sent_values.get("server_name"), "ProOS Music")

# ── 3 · SUCCESS COMES FROM THE ENGINE, NOT FROM THE WRITE ───────────────────
check("the engine having agreed, the answer is named", r.get("state"), "named")
check("  ...and the name reported is the one the ENGINE read back",
      r.get("name"), "ProOS Music")
# The engine accepted the write and still calls itself nothing.
f2 = Fake(dict(WEB_KEYS, server_name=None), info_name=None)
r2 = f2.set_server_name()
check("a write the engine accepted but did not apply is NOT success",
      (r2.get("ok"), r2.get("state")), (False, "name_not_taken"))

# ── 4 · AN ENGINE WITHOUT THE SETTING IS REPORTED, NOT GUESSED AT ───────────
f3 = Fake(dict(WEB_KEYS))          # no server_name, no name — an older engine
r3 = f3.set_server_name()
check("an engine with no such setting says so",
      r3.get("state"), "engine_has_no_name_setting")
check("  ...and NOTHING is written to it",
      [c for (c, _a) in f3.sent if c == "config/core/save"], [])
check("    ...while naming the keys it does hold, so the finding is readable",
      "base_url" in (r3.get("keys") or []), True)
# A block that isn't there at all is also a finding, not a crash.
f4 = Fake({}, rows=[{"domain": "tasks", "values": {}}])
check("an engine with no webserver block says so too",
      f4.set_server_name().get("state"), "no_webserver_config")

# ── 5 · BOTH VALUE SHAPES, AND THE SECOND KEY NAME ──────────────────────────
f5 = Fake({"base_url": "x", "name": {"value": None, "type": "string"}})
r5 = f5.set_server_name()
sent5 = [a for (c, a) in f5.sent if c == "config/core/save"][0]["values"]
check("a value wrapped in an entry is written back in the same shape",
      sent5["name"], {"value": "ProOS Music", "type": "string"})
check("  ...and the other key name is found just as well", r5.get("key"), "name")
check("    ...with the rest of the block still intact", sent5.get("base_url"), "x")

# ── 6 · AN ENGINE ALREADY WEARING THE NAME IS LEFT ALONE ───────────────────
# Commissioning runs on every boot. Rewriting an unchanged value would reload
# the engine's webserver for nothing, every restart, forever.
f6 = Fake(dict(WEB_KEYS, server_name="ProOS Music"))
r6 = f6.set_server_name()
check("an engine already wearing the name is not written to again",
      (r6.get("ok"), r6.get("state")), (True, "already_named"))
check("  ...and truly nothing is sent",
      [c for (c, _a) in f6.sent if c == "config/core/save"], [])

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
for f in FAIL:
    print("  FAIL", f)
sys.exit(1 if FAIL else 0)
