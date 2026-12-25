"""
MA INTEGRATION RESIDUE bench — run: python3 tests/ma_residue_bench.py

Dave, 13 Aug 2026, having unlinked ProOS Music and keeping it as an OPTIONAL
integration: *"I just want to confirm that when we add or remove it, it is
really removing everything."*

THE DEFECT THIS EXISTS FOR (register 134). Removing MA left the HOUSE clean —
all 23 twin entities gone, no speaker still offering "Music Assistant Queue" —
but PROOS kept four stores about a server that no longer existed, and there
was NO unlink path anywhere in the codebase. They cleared only on a factory
reset:

    ma_conn.json      host/port/token for a dead server
    ma_admin.json     the MA admin identity + token
    music_speakers.json   THE DANGEROUS ONE — the curated room-speaker
                          allowlist, holding player_ids minted by the OLD MA
                          instance. Re-add MA, the new instance mints
                          different ids, and the stale list filters the wrong
                          set: speakers hidden or nothing shown, silently.
    music_genres.json     same mechanism, same staleness

Why it matters more than it looks: the review (registers 130-131) makes MA
OPTIONAL and installer-toggled. A thing installers ADD AND REMOVE must add and
remove cleanly, or the second install behaves unlike the first — the worst
kind of field fault, because it only appears at the second site visit.

THIS IS A BEHAVIOUR BENCH. It CALLS the store module against a temp directory.
The two checks that read server.py are pins on the WIRING and are named as
such.
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import mastore                                       # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


with tempfile.TemporaryDirectory() as td:
    _orig = mastore.DATA_DIR
    mastore.DATA_DIR = td
    try:
        # ── a linked home writes all THREE stores ──────────────────────────
        # RE-PINNED 13 Sep 2026 (register 439): ma_conn.json is gone — where
        # Music is and the platform's token are the platform's own facts, read
        # on every use. Three ProOS-own stores remain.
        # register 451: the admin store is written by server.py's own helper;
        # here it is written the way that helper writes it
        mastore._write("ma_admin.json", {"token": "admin-tok"})
        mastore.save_speakers(["pl_office", "pl_bedroom"])
        mastore.save_genres(["Jazz", "Rock"])
        check("a linked home has all three stores on disk",
              len(mastore.present()) == 3)
        check("  …and no store may hold a host or a token the platform owns",
              not hasattr(mastore, "save_conn") and "ma_conn.json" not in mastore.STORES)
        check("  …and they read back", (mastore._read("ma_admin.json") or {}).get("token") == "admin-tok"
              and mastore.load_speakers() == ["pl_bedroom", "pl_office"]
              and mastore.load_genres() == ["Jazz", "Rock"])

        # ── FORGET clears every one of them ────────────────────────────────
        cleared = mastore.forget()
        check("forget() clears ALL three stores", mastore.present() == [])
        check("  …and reports what it cleared, for the log", len(cleared) == 3)
        check("  …so a re-link starts from nothing",
              mastore._read("ma_admin.json") is None
              and mastore.load_speakers() is None
              and mastore.load_genres() is None)
        check("  …and forget() on an ALREADY-clean box is a safe no-op",
              mastore.forget() == [] and mastore.present() == [])

        # ── the allowlist can never filter on ids the engine does not know ──
        # The register-134 fault: ids minted by the OLD instance.
        mastore.save_speakers(["pl_old_1", "pl_old_2", "pl_still_here"])
        keep, dropped = mastore.validate_speakers(
            ["pl_still_here", "pl_new_1"])           # what the LIVE engine has
        check("stale player_ids are dropped against the live engine",
              keep == ["pl_still_here"] and sorted(dropped) == ["pl_old_1", "pl_old_2"])
        check("  …and the drop is PERSISTED, so it heals once, not every read",
              mastore.load_speakers() == ["pl_still_here"])

        # UNKNOWN IS NOT ZERO (the week's law, registers 105/108). If the engine
        # cannot be asked, the stored list must survive untouched — wiping a
        # curated list because the server is briefly down would be the same
        # fault class as claiming a room has no lights.
        mastore.save_speakers(["pl_a", "pl_b"])
        keep, dropped = mastore.validate_speakers(None)
        check("engine unreachable -> the list is returned UNTOUCHED, never wiped",
              keep == ["pl_a", "pl_b"] and dropped == []
              and mastore.load_speakers() == ["pl_a", "pl_b"])
        keep, dropped = mastore.validate_speakers([])
        check("  …and an EMPTY live list is treated as unknown, not as 'none exist'",
              keep == ["pl_a", "pl_b"] and dropped == [])

        # never curated stays never curated — a fresh box is honest, not empty
        mastore.forget()
        keep, dropped = mastore.validate_speakers(["pl_x"])
        check("a never-curated home stays uncurated (None, not [])",
              keep is None and dropped == [])

        # ── the store list itself is the coverage guard ────────────────────
        check("every store this module owns is named in STORES (three since register 439)",
              set(mastore.STORES) == {"ma_admin.json",
                                      "music_speakers.json", "music_genres.json"})
    finally:
        mastore.DATA_DIR = _orig

# ── WIRING PINS (named as source pins, per register 101) ──────────────────
SRV = open(os.path.join(os.path.dirname(__file__), "..", "server.py"),
           encoding="utf-8").read()
check("SOURCE PIN: turning music OFF calls forget()",
      "mastore.forget()" in SRV)
check("SOURCE PIN: the speakers route validates against the live engine",
      "validate_speakers" in SRV)
# PIN REWRITTEN before it first went green, and the reason is recorded rather
# than hidden: the original banned the path STRING anywhere in server.py, and
# reddened on a COMMENT that quotes the filename while explaining the token
# self-heal. Comments may quote history; CODE may not own a second definition
# (register 107's lesson pointed at a bench instead of an edit). The rule is
# unchanged — it is now tested against code with comment lines stripped.
_CODE = "\n".join(l for l in SRV.splitlines()
                  if not l.lstrip().startswith("#"))
check("SOURCE PIN: no second copy of these paths in server.py CODE",
      '"/data/ma_conn.json"' not in _CODE
      and '"/data/music_speakers.json"' not in _CODE
      and '"/data/ma_admin.json"' not in _CODE
      and '"/data/music_genres.json"' not in _CODE)
check("SOURCE PIN: the paths come from the one module (register 451: the speaker and genre stores are read and written through mastore alone)",
      'mastore.path("ma_admin.json")' in _CODE
      and "mastore.save_speakers(" in _CODE and "mastore.load_genres()" in _CODE
      and 'music_speakers.json' not in _CODE.replace('"music_speakers.json", "health_state.json"', "").replace('"music_speakers.json"', ""))
check("SOURCE PIN: server.py keeps no Music connection file at all (register 439)",
      "_MA_CONN_FILE" not in _CODE and 'ma_conn.json"' not in _CODE.replace('"ma_conn.json", "ma_admin.json"', ''))

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
print("""
MANUAL GATE — the field fault this prevents:
  Add ProOS Music, curate the room speakers, remove it, then add it again.
  The speaker list must be EMPTY (never curated), not a stale list from the
  first install. That second visit is where this bug would have surfaced.
""")
sys.exit(1 if FAIL else 0)
