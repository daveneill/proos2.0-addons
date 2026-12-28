"""2194 — CORE KEEPS ITSELF CURRENT (Dave 28 Dec 17:52: "the Raspberry pi is all yours … just make it work").

READ in the Supervisor (home-assistant/supervisor, misc/tasks.py): the box looks at the app store every 3 h
(RUN_RELOAD_APPS = 10800) and updates an app by itself only every 16 h (RUN_UPDATE_APPS = 57600), and never a version
less than a day old. So a published Core fix reached the test box only when someone pressed Update.

Now Core looks every 15 minutes (POST /store/reload, then GET /addons/self/info) and, when a newer Core is published,
asks the PLATFORM to install it (update.install on Core's own update entity, REST, one call) — the Supervisor refuses an app updating
itself ("App … can't update itself!", api/store.py apps_app_update), and its own automatic updates go the same way,
through the platform. Only while ProOS's own update list says so
("proos_core_auto": true in os/stable.json, read from the same address the box's system reads). The list decides, so the
switch is ProOS's and can be turned off for every box at once. Never raises.
"""
from __future__ import annotations

import json
import os
import urllib.request

SUPERVISOR = "http://supervisor"
LIST_URL = os.environ.get("PROOS_UPDATE_LIST",
                          "https://raw.githubusercontent.com/daveneill/proos2.0-addons/main/os/stable.json")


def _sup(method, path, payload=None, timeout=30):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(SUPERVISOR + path, data=data, method=method)
    req.add_header("Authorization", "Bearer " + os.environ.get("SUPERVISOR_TOKEN", ""))
    if data is not None:
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read().decode()
    j = json.loads(body) if body else {}
    return j.get("data", j) if isinstance(j, dict) else j


def _list():
    with urllib.request.urlopen(LIST_URL, timeout=20) as resp:
        return json.loads(resp.read().decode())


def check(sup=_sup, read_list=_list, find_entity=None, install=None) -> dict:
    out = {"updated": False}
    try:
        try:
            allowed = bool((read_list() or {}).get("proos_core_auto"))
        except Exception as e:                                            # noqa: BLE001
            out["why"] = f"update list not read: {str(e)[:120]}"
            return out
        out["allowed"] = allowed
        if not allowed:
            out["why"] = "the update list does not allow Core to update itself"
            return out
        sup("POST", "/store/reload", timeout=120)
        info = sup("GET", "/addons/self/info") or {}
        out.update(version=info.get("version"), latest=info.get("version_latest"))
        if not info.get("update_available"):
            out["why"] = "Core is current"
            return out
        eid = find_entity() if find_entity else None
        if not eid or not install:
            out["why"] = "Core's own update entity not found yet"
            return out
        out["entity"] = eid
        # Through the platform's REST service route, which carries the work on even if this caller goes away
        # (components/api: "shield the service call from cancellation on connection drop"). The new Core replaces this
        # one while the platform installs it; the answer may never come back here. One call, never retried.
        try:
            install(eid)
        except Exception as e:                                            # noqa: BLE001
            out["note"] = str(e)[:160]
        out["updated"] = True
        return out
    except Exception as e:                                                # noqa: BLE001
        out["error"] = str(e)[:300]
        return out
