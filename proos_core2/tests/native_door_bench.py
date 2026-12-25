"""A4 — THE NATIVE DOOR LEADS TO ProOS. Core converges it on every boot.
Run: python3 tests/native_door_bench.py

24 Aug 2026, register 278; Dave's GO on the corrected A4 proposal
(docs/ProOS_A4_Native_Door_Proposal_2026-08-24.md; scope fixed by reg
274 — HOMEOWNER-FACING ONLY, installers untouched). The ruled law,
built from the platform's own read contract (websocket source read
24 Aug: lovelace/__init__.py collection commands; frontend storage.py
+ frontend.ts system-data commands and the core.default_panel key):

  - a "proos" dashboard exists (title ProOS, in the sidebar, NOT
    admin-only), its page a full-screen frame of the ProOS Dashboard
    app on HA's own origin (/local/dashboard.html — the design-correct
    door, regs 271-272);
  - it is the INSTALLATION DEFAULT via frontend system data
    (core.default_panel) — written as a MERGE, never clobbering the
    other keys the platform keeps there (onboarded_version etc.);
    the built-in Overview then leaves the sidebar BY THE PLATFORM'S
    OWN DESIGN (documented; nothing to hide);
  - every OTHER created dashboard is require_admin — a homeowner's
    sidebar shows ProOS and nothing else; admins (installer included,
    per 274) see everything exactly as before;
  - converge, don't clobber: only what differs is written; an
    already-right box gets ZERO writes; every change is journaled
    (site/native_door), a no-change boot journals nothing; per-step
    best-effort — a failure is recorded and never blocks boot.

DRIVEN — the real ensure_native_door, a scripted recording ws_call:
 1. FRESH BOX: door created + page saved + default set + the other
    dashboard flipped admin-only; ONE journal event
 2. MERGE LAW: the system-data write PRESERVES the platform's other
    core keys while setting default_panel
 3. CURRENT BOX: everything right -> ZERO writes, NOTHING journaled
 4. DRIFTED PAGE: only lovelace/config/save fires — settings and
    default untouched
 5. DOOR MADE ADMIN-ONLY by hand -> flipped back (the door must never
    be admin-only; it is the homeowners' door)
 6. A NEW STRANGER DASHBOARD -> flipped admin-only; an already-admin
    one untouched
 7. WS FAILURE on one step -> error recorded, later steps still run,
    nothing raises
RULES PINNED (source, comments stripped — spelling tests, named so):
 8. boot wires ensure_native_door (server.py)
"""
import os
import re
import sys
import inspect
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_nd_"))

from proos import provision as pv                                # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


class WS:
    """Scripted ws_call: records every call; answers from the script."""

    def __init__(self, boards=None, door_cfg=None, core_data=None,
                 fail_types=()):
        self.calls = []
        self.boards = boards if boards is not None else []
        self.door_cfg = door_cfg          # None -> config read errors (fresh)
        self.core_data = core_data if core_data is not None else {}
        self.fail_types = set(fail_types)

    def __call__(self, msg_type, **fields):
        self.calls.append((msg_type, fields))
        if msg_type in self.fail_types:
            raise RuntimeError("scripted failure: " + msg_type)
        if msg_type == "lovelace/dashboards/list":
            return list(self.boards)
        if msg_type == "lovelace/config":
            if self.door_cfg is None:
                raise RuntimeError("config_not_found")
            return self.door_cfg
        if msg_type == "frontend/get_system_data":
            return {"value": dict(self.core_data)}
        if msg_type == "lovelace/dashboards/create":
            # THE PLATFORM'S OWN RULE (register 763, read off Dave's box: "Url path needs to contain a
            # hyphen (-)"). The stand-in refuses exactly as the platform does — a stand-in that accepted
            # anything let "proos" pass this bench for seven weeks while the box refused it every boot.
            if "-" not in str(fields.get("url_path") or ""):
                raise RuntimeError("invalid_format: Url path needs to contain a hyphen (-)")
            return {"id": "new_door", **fields}
        return {}


class _Rec:
    def __init__(self):
        self.events = []

    def emit(self, room, etype, data=None):
        self.events.append((room, etype, dict(data or {})))


_rec = _Rec()
_saved_journal = getattr(pv, "_journal", None)
pv._journal = _rec

MAP = {"id": "map_id", "url_path": "map", "title": "Map",
       "require_admin": False, "show_in_sidebar": True}
DOOR_RIGHT = {"id": "door_id", "url_path": pv.DOOR_URL_PATH, "title": "ProOS",
              "require_admin": False, "show_in_sidebar": True}


def types(ws):
    return [t for t, _ in ws.calls]


def writes(ws):
    return [(t, f) for t, f in ws.calls
            if t not in ("lovelace/dashboards/list", "lovelace/config",
                         "frontend/get_system_data")]


# ── 1 · fresh box ──────────────────────────────────────────────────────────
_rec.events[:] = []
ws = WS(boards=[dict(MAP)], door_cfg=None,
        core_data={"onboarded_version": 3})
r = pv.ensure_native_door(ws)
w = writes(ws)
check("FRESH BOX: the door is created",
      any(t == "lovelace/dashboards/create"
          and f.get("url_path") == pv.DOOR_URL_PATH and f.get("title") == "ProOS"
          and f.get("require_admin") is False
          and f.get("show_in_sidebar") is True for t, f in w))
check("  ...its page saved — a full-screen frame of the homeowner app "
      "on HA's own origin",
      any(t == "lovelace/config/save" and f.get("url_path") == pv.DOOR_URL_PATH
          and "/local/dashboard.html" in str(f.get("config"))
          for t, f in w))
check("  ...set as the INSTALLATION default (core.default_panel)",
      any(t == "frontend/set_system_data" and f.get("key") == "core"
          and (f.get("value") or {}).get("default_panel") == pv.DOOR_URL_PATH
          for t, f in w))
check("  ...and the other dashboard flips admin-only",
      any(t == "lovelace/dashboards/update"
          and f.get("dashboard_id") == "map_id"
          and f.get("require_admin") is True for t, f in w))
check("  ...ONE journal event records it",
      [(e[0], e[1]) for e in _rec.events], [("site", "native_door")])

# ── 2 · the merge law ──────────────────────────────────────────────────────
sysw = [f for t, f in w if t == "frontend/set_system_data"]
check("MERGE LAW: the platform's other core keys survive the write",
      (sysw[0]["value"].get("onboarded_version") if sysw else None), 3)

# ── 3 · an already-right box writes NOTHING ────────────────────────────────
_rec.events[:] = []
door_cfg = pv.DOOR_CONFIG
ws = WS(boards=[dict(MAP, require_admin=True), dict(DOOR_RIGHT)],
        door_cfg=door_cfg, core_data={"default_panel": pv.DOOR_URL_PATH})
r = pv.ensure_native_door(ws)
check("CURRENT BOX: zero writes", writes(ws), [])
check("  ...nothing journaled", _rec.events, [])
check("  ...and the report says all current",
      (r.get("changed"), bool(r.get("current"))), ([], True))

# ── 4 · only the drifted piece is rewritten ────────────────────────────────
ws = WS(boards=[dict(MAP, require_admin=True), dict(DOOR_RIGHT)],
        door_cfg={"views": [{"cards": []}]},
        core_data={"default_panel": pv.DOOR_URL_PATH})
pv.ensure_native_door(ws)
w = writes(ws)
check("DRIFTED PAGE: only the page is rewritten",
      [t for t, _ in w], ["lovelace/config/save"])

# ── 5 · the door itself must never be admin-only ───────────────────────────
ws = WS(boards=[dict(MAP, require_admin=True),
                dict(DOOR_RIGHT, require_admin=True)],
        door_cfg=door_cfg, core_data={"default_panel": pv.DOOR_URL_PATH})
pv.ensure_native_door(ws)
check("A DOOR MADE ADMIN-ONLY BY HAND is flipped back — it is the "
      "homeowners' door",
      any(t == "lovelace/dashboards/update"
          and f.get("dashboard_id") == "door_id"
          and f.get("require_admin") is False for t, f in writes(ws)))

# ── 6 · strangers flip; already-admin untouched ────────────────────────────
ws = WS(boards=[dict(MAP, require_admin=True), dict(DOOR_RIGHT),
                {"id": "new_id", "url_path": "holiday", "title": "Holiday",
                 "require_admin": False, "show_in_sidebar": True}],
        door_cfg=door_cfg, core_data={"default_panel": pv.DOOR_URL_PATH})
pv.ensure_native_door(ws)
w = writes(ws)
check("A NEW DASHBOARD flips admin-only",
      any(t == "lovelace/dashboards/update"
          and f.get("dashboard_id") == "new_id"
          and f.get("require_admin") is True for t, f in w))
check("  ...the already-admin one untouched",
      not any(f.get("dashboard_id") == "map_id" for _, f in w))

# ── 7 · best-effort per step ───────────────────────────────────────────────
_rec.events[:] = []
ws = WS(boards=[dict(MAP)], door_cfg=None, core_data={},
        fail_types={"lovelace/config/save"})
r = pv.ensure_native_door(ws)
check("WS FAILURE on one step is an ERROR, not an exception",
      bool(r.get("errors")))
check("  ...and the later steps still ran (default still set)",
      any(t == "frontend/set_system_data" for t, _ in writes(ws)))

# ── 7b · REGISTER 763: the platform's own rule, and never a default that points nowhere ──
check("THE DOOR'S ADDRESS CARRIES A HYPHEN (the platform refuses a dashboard address without one)",
      "-" in pv.DOOR_URL_PATH)
_saved_path = pv.DOOR_URL_PATH
pv.DOOR_URL_PATH = "proos"                     # what shipped 24 Aug–12 Oct
ws = WS(boards=[dict(MAP)], door_cfg=None, core_data={})
r = pv.ensure_native_door(ws)
check("  ...the 24 Aug address is refused by the stand-in exactly as the box refused it",
      any("hyphen" in e for e in r.get("errors") or []))
check("  ...and with no door, the installation default is NOT pointed at it (the box's seven-week fault)",
      any(t == "frontend/set_system_data" for t, _ in writes(ws)), False)
pv.DOOR_URL_PATH = _saved_path
ws = WS(boards=[dict(MAP)], door_cfg=None, core_data={"default_panel": "proos"})
pv.ensure_native_door(ws)
check("  ...a box left pointing at the old, never-made 'proos' is moved to the real door",
      any(t == "frontend/set_system_data" and (f.get("value") or {}).get("default_panel") == pv.DOOR_URL_PATH
          for t, f in writes(ws)))

# ── 8 · boot wiring (source pin, spelling test named so) ───────────────────
SERVER = re.sub(r"#[^\n]*", "",
                open(os.path.join(HERE, "..", "server.py"),
                     encoding="utf-8", errors="replace").read())
check("PIN: boot wires ensure_native_door (server.py)",
      "provision.ensure_native_door(" in SERVER)

pv._journal = _saved_journal
print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
