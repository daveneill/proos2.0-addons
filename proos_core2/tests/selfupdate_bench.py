"""
Core self-update bench — run: python3 tests/selfupdate_bench.py

THE FEATURE (Dave, 3 Aug): update ProOS Core from Pro — no HA visit.
Ground truth read live from the box first: Core is installed from the
ProOS Add-ons GitHub repo (hash b333b432), NOT the local /addons folder
(which holds a stale 0.1.0 copy). So the update is two Supervisor calls:
store reload, then update-my-own-slug. Supervisor is a separate process —
it completes the rebuild while this container dies, so "Core can't update
itself" only ever applied to the in-container terminal.

RULES PINNED
------------
1. self_info reloads the store first (a stale store is exactly the "why
   is there no update" trap) and reports version / latest / available.
2. self_update REFUSES when Supervisor says no update is available —
   never fire a rebuild for nothing.
3. self_update resolves its OWN slug from Supervisor (/addons/self/info)
   — never a hardcoded slug (fleet boxes must not share Dave's).
4. The update attempt is SYNCHRONOUS and honest: Supervisor's policy
   refusal ("can't update itself") surfaces to the caller; only a
   timeout means an update is genuinely running.
5. Supervisor errors surface as {ok: False, error} — degrade honestly.
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from proos import sysadmin                                     # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(f"{name}: wanted {want!r} got {got!r}")
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


CALLS = []


def fake_req(method, path, payload=None, timeout=60):
    CALLS.append((method, path))
    if path == "/addons/self/info":
        return {"data": FAKE_INFO}
    return {}


FAKE_INFO = {}
sysadmin._req = fake_req

# ── 1. self_info: store reload first, honest shape ─────────────────────────
CALLS.clear()
FAKE_INFO = {"name": "ProOS Core", "slug": "b333b432_proos_core",
             "version": "1.0.310", "version_latest": "1.0.311",
             "update_available": True}
d = sysadmin.self_info(reload_store=True)
check("store reloaded before reading info", CALLS[0], ("POST", "/store/reload"))
check("reports current version", d["version"], "1.0.310")
check("reports latest", d["version_latest"], "1.0.311")
check("reports availability", d["update_available"], True)
check("ok", d["ok"], True)

CALLS.clear()
d = sysadmin.self_info(reload_store=False)
check("reload skippable (cheap poll)", CALLS[0], ("GET", "/addons/self/info"))

# ── 2+3+4. self_update: refuses idle, resolves own slug, answers first ─────
CALLS.clear()
FAKE_INFO = {"slug": "b333b432_proos_core", "version": "1.0.310",
             "version_latest": "1.0.310", "update_available": False}
d = sysadmin.self_update()
check("no update available -> refused", d["ok"], False)
check("  never fires the update",
      any(p[1].endswith("/update") for p in CALLS), False)

CALLS.clear()
FAKE_INFO = {"slug": "some_other_hash_proos_core", "version": "1.0.310",
             "version_latest": "1.0.311", "update_available": True}
d = sysadmin.self_update()
check("update RELOADS THE STORE before reading info (3 Aug field race)",
      CALLS[0], ("POST", "/store/reload"))
check("update fires on the SLUG SUPERVISOR REPORTED, never hardcoded",
      ("POST", "/store/addons/some_other_hash_proos_core/update") in CALLS,
      True)
check("acceptance -> ok True with target + from",
      (d["ok"], d["updating_to"], d["from"]), (True, "1.0.311", "1.0.310"))

# THE FIELD BUG (3 Aug): Supervisor policy-refuses self-update instantly;
# the refusal must SURFACE, never be swallowed (two silent no-ops on the
# bench box before this pin existed).
import io
import json as _json
import urllib.error


def refusing_req(method, path, payload=None, timeout=60):
    CALLS.append((method, path))
    if path == "/addons/self/info":
        return {"data": FAKE_INFO}
    if path.endswith("/update"):
        body = _json.dumps({"result": "error",
                            "message": "App x can't update itself!"}).encode()
        raise urllib.error.HTTPError("u", 400, "Bad Request", None,
                                     io.BytesIO(body))
    return {}


sysadmin._req = refusing_req
CALLS.clear()
d = sysadmin.self_update()
check("supervisor refusal SURFACES (ok False + its message)",
      (d["ok"], "can't update itself" in str(d.get("error"))), (False, True))

sysadmin._req = fake_req

# ── 5. Supervisor down -> honest error ─────────────────────────────────────
def dead_req(method, path, payload=None, timeout=60):
    raise OSError("supervisor unreachable")


sysadmin._req = dead_req
d = sysadmin.self_info(reload_store=False)
check("supervisor down -> ok False + error", (d["ok"], "error" in d),
      (False, True))
d = sysadmin.self_update()
check("update with supervisor down -> ok False", d["ok"], False)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
