"""THE PANEL'S WAKE WORD STAYS WHAT A PERSON SET; THE PANEL'S MIC IS ITS OWN — one list 10.18 and 10.11, register 980.
Run: python3 tests/panel_wake_word_and_own_mic_bench.py

Measured on Dave's box 25 Oct (980): the panel's satellite saves "off" as [null, null] and at its next start falls back
to its start-up wake word — off cannot survive a restart in the platform's satellite. And wall-panel set-up took the
FIRST ESPHome satellite as the panel's own — with Office Voice (an ESPHome room mic) added, that could be the room mic.
DRIVEN (the real modules; the platform's registry and service call stood in with the shapes read on the box):
 1. a person's choice for the panel's wake word is remembered
 2. the panel itself reporting something else (no person, no automation behind it — what its satellite says when it
    starts again; on the box the select went STRAIGHT from no_wake_word to Hey Jarvis, never through unavailable) →
    the person's choice is put back through the platform's own select
 3. an automation's change is left alone; the panel reporting the choice already → nothing written
 4. no choice ever made → nothing is ever written
 5. a room mic's wake word (Office Voice) is never the panel's: not remembered, never put back
 6. the panel's own mic is found by its device (the name set-up gives it), not by being first in the list
"""
from __future__ import annotations

import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_panelwake_")
from proos import panelwake as pw   # noqa: E402
from proos import panelsetup as ps  # noqa: E402

pw.STORE = os.path.join(os.environ["PROOS_DATA_DIR"], "panel_wake.json")
PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s\n      wanted %r\n      got    %r" % (name, want, got))


# the registry as read on the box, 25 Oct: Office Voice (ESPHome) listed BEFORE the panel
DEVS = [{"id": "officedev", "name": "Satellite1 cfeacc", "name_by_user": "Office Voice"},
        {"id": "addondev", "name": "Assist Satellite"},
        {"id": "paneldev", "name": "ProOS Panel"}]
ENTS = [{"entity_id": "assist_satellite.satellite1_cfeacc_assist_satellite", "platform": "esphome", "device_id": "officedev"},
        {"entity_id": "select.satellite1_cfeacc_wake_word", "platform": "esphome", "device_id": "officedev"},
        {"entity_id": "assist_satellite.proos_panel_assist_satellite", "platform": "esphome", "device_id": "paneldev"},
        {"entity_id": "select.proos_panel_wake_word", "platform": "esphome", "device_id": "paneldev"},
        {"entity_id": "select.proos_panel_wake_word_2", "platform": "esphome", "device_id": "paneldev"},
        {"entity_id": "select.proos_panel_assistant", "platform": "esphome", "device_id": "paneldev"}]


def ws(kind, **k):
    return {"config/device_registry/list": DEVS, "config/entity_registry/list": ENTS}[kind]


CALLS = []


def call(d, s, b):
    CALLS.append((d, s, b))


def change(eid, old, new, user=None, parent=None):
    return {"entity_id": eid, "old_state": None if old is None else {"state": old},
            "new_state": {"state": new, "context": {"user_id": user, "parent_id": parent}}}


SEL = lambda: ps.wake_selects(ws)   # noqa: E731

# ── 6 first: the panel's own mic ─────────────────────────────────────────────
check("6 · the panel's mic is its own device, not the first satellite listed", ps.satellite_entity(ws),
      "assist_satellite.proos_panel_assist_satellite")
check("  …its wake-word controls are the panel's only", sorted(SEL()),
      ["select.proos_panel_wake_word", "select.proos_panel_wake_word_2"])
check("  …no panel device → nothing guessed", ps.satellite_entity(lambda kind, **k: {"config/device_registry/list": DEVS[:2],
      "config/entity_registry/list": ENTS}[kind]), None)

# ── 4 · nothing chosen yet ───────────────────────────────────────────────────
r = pw.heard(change("select.proos_panel_wake_word", "unavailable", "Hey Jarvis"), SEL, call)
check("4 · no choice ever made: the panel coming back is left as it is", (r, CALLS), ({}, []))

# ── 1 · a person chooses off ─────────────────────────────────────────────────
r = pw.heard(change("select.proos_panel_wake_word", "Hey Jarvis", "no_wake_word", user="dave"), SEL, call)
check("1 · a person's choice is remembered", (r.get("remembered"), pw.choices()),
      ("no_wake_word", {"select.proos_panel_wake_word": "no_wake_word"}))

# ── 2 · the satellite restarts and forgets ───────────────────────────────────
r = pw.heard(change("select.proos_panel_wake_word", "no_wake_word", "Hey Jarvis"), SEL, call)   # as read on the box
check("2 · the panel restarts and reports Hey Jarvis (straight, as seen on the box): the person's off is put back",
      CALLS, [("select", "select_option", {"entity_id": "select.proos_panel_wake_word", "option": "no_wake_word"})])
check("  …and says what it did", (r.get("put_back"), r.get("was")), ("no_wake_word", "Hey Jarvis"))
CALLS.clear()
pw.heard(change("select.proos_panel_wake_word", "unavailable", "no_wake_word"), SEL, call)
check("3 · coming back already right: nothing written", CALLS, [])
pw.heard(change("select.proos_panel_wake_word", "no_wake_word", "Okay Nabu", parent="automation-run"), SEL, call)
check("  …an automation's change (its trigger as parent): left alone", CALLS, [])
check("  …and not taken as the person's choice", pw.choices()["select.proos_panel_wake_word"], "no_wake_word")

# ── 5 · a room mic is not the panel ──────────────────────────────────────────
pw.heard(change("select.satellite1_cfeacc_wake_word", "Hey Jarvis", "no_wake_word", user="dave"), SEL, call)
pw.heard(change("select.satellite1_cfeacc_wake_word", "unavailable", "Hey Jarvis"), SEL, call)
check("5 · Office Voice's wake word: never remembered, never put back",
      ("select.satellite1_cfeacc_wake_word" in pw.choices(), CALLS), (False, []))
check("  …nor any select that is not a wake word", pw.heard(change("select.proos_panel_assistant", "unavailable", "x"), SEL, call), {})

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
