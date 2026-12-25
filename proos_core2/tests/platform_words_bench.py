"""The Developer sees everything the platform logs; tech and installer
never hear its name.
Run: python3 tests/platform_words_bench.py

STAGE 7 BUILD 3 (16 Aug 2026). Dave's ruling on the Master Log scope:
"On developer everything HA logs, tech and installer watched and
committed AV — also the names Home Assistant and HA need to be filtered
out, as we don't reference this in tech or installer."

Two halves, one ruling:

A · THE EVERYTHING-VIEW — GET /journal/everything proxies the platform's
    OWN logbook, readings straight through, and is gated to the
    Developer (owner) tier. Driven against the real do_GET:
     1. anonymous → 403
     2. an installer (admin, not owner) → 403
     3. a tech (not owner) → 403
     4. the Developer (owner) → 200, rows mapped {ts,name,entity,state,
        message}, newest first, read from the platform's logbook API
     5. no state client → 503, said plainly (no platform name)

B · THE WHITE-LABEL SWEEP — machine-checked, not promised:
     6. the served-word modules (healthmon, monitor, prepare, live_ha,
        watcher, netevidence, journal, ctlbridge) contain NO working
        string literal naming 'Home Assistant' or bare 'HA'. Docstrings
        and comments are records, not served words — excluded. Print
        logs are the box's own diagnostic stream (a Developer surface) —
        excluded by construction (print() calls), NOT by allow-listing
        the words.
     7. server.py: the same scan, with the same two exclusions.
     8. the six old server error spellings are gone by name — options
        flow, add-on availability, client-not-started.
"""
import ast
import glob
import io
import os
import re
import sys
import tempfile

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("PROOS_DATA_DIR", tempfile.mkdtemp(prefix="proos_pw_"))

import server as srv                                             # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


# ── A · the everything-view route ───────────────────────────────────────────
class FakeClient:
    def __init__(self, rows):
        self.rows, self.paths = rows, []

    def _req(self, method, path, payload=None):
        self.paths.append((method, path))
        return self.rows


ROWS = [
    {"when": "2026-08-16T10:00:00+00:00", "name": "Bedroom TV",
     "entity_id": "media_player.bedroom_tv", "state": "off"},
    {"when": "2026-08-16T11:00:00+00:00", "name": "Morning lights",
     "message": "has been triggered"},
]


def get_everything(user, client="default"):
    srv._client = FakeClient(ROWS) if client == "default" else client
    h = object.__new__(srv.Handler)
    h.path = "/journal/everything?hours=3"
    h.headers = {}
    h.rfile = io.BytesIO(b"")
    resp = {}
    h._send = lambda code, obj=None, **k: resp.update(code=code, obj=obj)
    h._auth = lambda: True
    h._user = user
    h.do_GET()
    return resp, srv._client


r, _ = get_everything(None)
check("anonymous → 403", r.get("code"), 403)
r, _ = get_everything({"id": "i1", "is_admin": True})
check("an INSTALLER is refused — this window is the Developer's",
      r.get("code"), 403)
r, _ = get_everything({"id": "t1", "tech": True})
check("a TECH is refused too", r.get("code"), 403)

r, c = get_everything({"id": "own", "is_owner": True})
check("the Developer (owner) gets the platform's own logbook",
      r.get("code"), 200)
evs = (r.get("obj") or {}).get("events") or []
check("  …rows mapped and NEWEST FIRST",
      [(e.get("name"), e.get("state") or e.get("message")) for e in evs],
      [("Morning lights", "has been triggered"), ("Bedroom TV", "off")])
check("  …timestamps are numeric epochs",
      all(isinstance(e.get("ts"), float) for e in evs))
check("  …read from the platform's logbook API",
      any("/api/logbook/" in p for _, p in c.paths))

r, _ = get_everything({"id": "own", "is_owner": True}, client=None)
check("no state client → 503, said without the platform's name",
      (r.get("code"), "HA" in str(r.get("obj"))), (503, False))
srv._client = None


# ── B · the white-label sweep, machine-checked ──────────────────────────────
NAME = re.compile(r"\bHome Assistant\b|\bHA\b")


def _served_hits(path, pattern=None):
    """Working string literals naming the platform. Docstrings/bare-string
    statements and print() arguments are excluded — records and the box's
    own diagnostic stream, not served words."""
    src = open(path, encoding="utf-8").read()
    tree = ast.parse(src)
    skip = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
            for sub in ast.walk(node):
                skip.add(id(sub))
        if (isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "print"):
            for sub in ast.walk(node):
                skip.add(id(sub))
        # register 348: the ONE translation table (assist._PRODUCT_WORDS) is
        # where the platform's names are spelled so they can be taken away —
        # the only working literal allowed to carry them.
        if (isinstance(node, ast.Assign) and node.targets
                and isinstance(node.targets[0], ast.Name)
                and node.targets[0].id == "_PRODUCT_WORDS"):
            for sub in ast.walk(node):
                skip.add(id(sub))
    hits = []
    for node in ast.walk(tree):
        if (isinstance(node, ast.Constant) and isinstance(node.value, str)
                and id(node) not in skip
                and (pattern or NAME).search(node.value)):
            hits.append("%s:%s: %s" % (os.path.basename(path), node.lineno,
                                       node.value.strip()[:70]))
    return hits


# EVERY MODULE, NOT A LIST SOMEBODY REMEMBERED TO UPDATE (19 Aug 2026,
# register 244). Dave screenshotted Pro Assist telling him to "run ProHost
# 'Connect Music'" — ProHost being a product name that has not existed for
# months. It survived because `ma.py` was not on the eight-module list
# below, and nothing swept what nobody listed. The sweep now walks the
# WHOLE package, so a module added tomorrow is covered the day it lands.
_ALL = sorted(glob.glob(os.path.join(HERE, "..", "proos", "*.py")))
check("the sweep covers the whole package, not a hand-kept list",
      len(_ALL) >= 30, True)
for _p in _ALL:
    hits = _served_hits(_p)
    check("%s serves no platform name" % os.path.basename(_p), hits, [])

hits = _served_hits(os.path.join(HERE, "..", "server.py"))
check("server.py serves no platform name", hits, [])

# AND OUR OWN DEAD NAMES, which is what actually reached Dave's screen.
# The platform's name was machine-checked from register 206; a retired
# ProOS name and the music engine's real brand never were — so Assist read
# Core's own error string and repeated it to him verbatim.
#   ProHost        — what Pro was called before it was Pro
#   Music Assistant — the engine's brand; ProOS ships it as "ProOS Music"
#   Nabu Casa      — already banned in the apps (register 235), never here
DEAD = re.compile(r"\bProHost\b|\bMusic Assistant\b|\bNabu Casa\b")


def _dead_hits(path):
    """Same AST harvest, same two exclusions — comments and prints are
    records, not served words."""
    return [h for h in _served_hits(path, DEAD)]


for _p in _ALL + [os.path.join(HERE, "..", "server.py")]:
    check("%s serves no retired ProOS or supplier name" % os.path.basename(_p),
          _dead_hits(_p), [])

# The protocol identifier is NOT a served word and must survive: renaming
# it would break discovery on every box. Cheapest way to pass the check
# above would be to delete it.
_SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("the music_assistant SERVICE id is untouched — it is a protocol id",
      '"service": "music_assistant"' in _SRV, True)

# 8 · the old spellings are gone by name — checked against the SERVED
# strings (the same AST harvest as above; docstrings and prints are
# records, not served words, so they cannot alibi or trip this pin)
def _served_blob(path):
    src = open(path, encoding="utf-8").read()
    tree = ast.parse(src)
    skip = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
            for sub in ast.walk(node):
                skip.add(id(sub))
        if (isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "print"):
            for sub in ast.walk(node):
                skip.add(id(sub))
    return "\n".join(node.value for node in ast.walk(tree)
                     if isinstance(node, ast.Constant)
                     and isinstance(node.value, str) and id(node) not in skip)


blob = (_served_blob(os.path.join(HERE, "..", "server.py")) + "\n"
        + _served_blob(os.path.join(HERE, "..", "proos", "prepare.py")))
for phrase in ["HA did not open an options flow", "HA did not save",
               "an HA add-on", "the HA add-on", "HA client not started"]:
    check("old spelling gone from served words: %r" % phrase,
          phrase in blob, False)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
