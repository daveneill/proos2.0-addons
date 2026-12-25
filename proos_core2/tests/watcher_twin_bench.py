"""One physical device, two integrations = ONE watch.
Run: python3 tests/watcher_twin_bench.py

MOTIVATING FAILURE (Dave, 4 Aug 2026, live, mid-commission): the homeowner
dashboard said "Marantz SR5014 needs a look" and the Pro aura stayed red
while the AVR was plainly fine — on the network, its denonavr connection
witness ON, its media_player simply "off" because nobody was using it.

Read off the box:
    denonavr  device: connections []   identifiers [["denonavr",
                      "Marantz SR5014-BHL36191003541"]]
    heos      device: connections []   serial_number "BHL36191003541"

The twin-collapse rule existed for EXACTLY this pair — its comment names a
"Denon/Marantz AVR that shows as both denonavr and heos" — but it keyed on
a MAC from device.connections, and NEITHER device has one. So both twins
were watched. The denonavr watch is power-aware (off is a resting state);
the HEOS watch is not, and its ProOS connection witness goes off when the
AVR powers down — so the HEOS twin raised an offline fault for a healthy,
switched-off AVR.

RULES PINNED
------------
* twins collapse on HARDWARE ID — a MAC match, or one device's SERIAL
  appearing inside the other's identifiers. Ids only, never names/models.
* the richer control path survives (the AVR beats the streaming twin) and
  inherits the loser's second signal
* devices with no shared hardware id are NEVER collapsed (two real AVRs of
  the same model stay two watches)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos import watcher                                    # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


# The live Marantz pair, verbatim from the box
DENON = {"id": "40b3ac8463a133221ad6e40e4cfc939c", "connections": [],
         "identifiers": [["denonavr", "Marantz SR5014-BHL36191003541"]],
         "serial_number": None}
HEOS = {"id": "8cef24612092c37b827a6176dc441054", "connections": [],
        "identifiers": [["heos", "594006191"]],
        "serial_number": "BHL36191003541"}
# A genuinely separate device: same model, different serial
OTHER = {"id": "dev_other", "connections": [],
         "identifiers": [["denonavr", "Marantz SR5014-ZZZ99999999999"]],
         "serial_number": None}
# A pair that DOES carry MACs (the path that already worked)
MAC_A = {"id": "dev_a", "connections": [["mac", "48:B0:2D:00:70:06"]],
         "identifiers": [], "serial_number": None}
MAC_B = {"id": "dev_b", "connections": [["mac", "48-b0-2d-00-70-06"]],
         "identifiers": [], "serial_number": None}

_src = open(os.path.join(os.path.dirname(__file__), "..", "proos",
                         "watcher.py"), encoding="utf-8").read()

# The collapse lives inside build_watches; exercise its helpers directly by
# rebuilding them from source in a tiny namespace (pure, no HA).
_start = _src.index("    def _hw_keys(d):")
_end = _src.index("    def _rank(w):")
# (Register 912, 16 Oct 2026: _hw_keys now reads the ONE definition, discovery.hw_keys, which the room setup's twin
# match shares — so the namespace carries the module. The rule under test is unchanged.)
import sys as _sys
_sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import discovery as _discovery  # noqa: E402
_ns = {"devices": [DENON, HEOS, OTHER, MAC_A, MAC_B], "discovery": _discovery}
exec("\n".join(l[4:] if l.startswith("    ") else l
               for l in _src[_start:_end].split("\n")), _ns)      # noqa: S102
same = _ns["_same_device"]

check("the live Marantz pair IS one device (serial inside the identifier)",
      same(DENON["id"], HEOS["id"]), True)
check("…and symmetrically", same(HEOS["id"], DENON["id"]), True)
check("a different serial is NOT the same device",
      same(HEOS["id"], OTHER["id"]), False)
check("two same-model AVRs stay separate",
      same(DENON["id"], OTHER["id"]), False)
check("the MAC path still works, case/format insensitive",
      same(MAC_A["id"], MAC_B["id"]), True)
check("a MAC device and a serial device don't collide",
      same(MAC_A["id"], HEOS["id"]), False)
check("unknown ids never collapse", same("nope", HEOS["id"]), False)
check("a device is itself", same(HEOS["id"], HEOS["id"]), True)
check("empty input is safe", same(None, HEOS["id"]), False)

# a SHORT serial must never be used — too collision-prone
SHORT = {"id": "dev_short", "connections": [], "identifiers": [["x", "abc"]],
         "serial_number": "12345"}
SHORT2 = {"id": "dev_short2", "connections": [],
          "identifiers": [["y", "prefix-12345-suffix"]], "serial_number": None}
_ns2 = {"devices": [SHORT, SHORT2], "discovery": _discovery}
exec("\n".join(l[4:] if l.startswith("    ") else l
               for l in _src[_start:_end].split("\n")), _ns2)     # noqa: S102
check("a short serial is ignored (8-character floor)",
      _ns2["_same_device"](SHORT["id"], SHORT2["id"]), False)

# ── source pins ───────────────────────────────────────────────────────────
check("the collapse no longer requires a MAC to fire",
      "if not mac:" in _src, False)
check("the winner still inherits the loser's second signal",
      'if "reach" not in w and prev.get("reach")' in _src, True)
check("the rank rule (richer control path wins) is unchanged",
      "CERTIFIED_CAPABILITIES.get(w.get(\"platform\")" in _src, True)
# (912: the keys live in ONE place now — discovery.hw_keys, which this block calls — so both are read together.)
_dsrc = open(os.path.join(os.path.dirname(__file__), "..", "proos", "discovery.py"), encoding="utf-8").read()
_blk = _src[_start:_end] + _dsrc[_dsrc.index("def hw_keys("):_dsrc.index("def same_hardware(")]
check("no name/model/manufacturer FIELD is ever read (ids only)",
      ('d.get("name")' in _blk or 'd.get("model")' in _blk
       or 'd.get("manufacturer")' in _blk or 'default_name' in _blk), False)
check("the keys are exactly connections, identifiers and serial_number",
      ('d.get("connections")' in _blk and 'd.get("identifiers")' in _blk
       and 'd.get("serial_number")' in _blk), True)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
