"""2215 — THE PLATFORM'S APPS COME IN WITH A PROOS CORE UPDATE (Dave 29 Dec 19:13 "Apps into the core").

2214 hid every update but ProOS Core's. The box's other apps (MCP Server, Matter Server, Whisper …) still get new
versions from their own stores, so they now ride on Core: each time a new Core version starts for the first time, it
updates every other installed app that has a newer version waiting. Between Core releases app updates wait, unseen.

READ in the Supervisor (home-assistant/supervisor, api/store.py apps_app_update): POST /addons/<slug>/update with
{"background": true} — refused only for an app updating itself ("can't update itself!"); Core's role is admin.
Only while ProOS's own update list says so ("proos_apps_with_core": true in os/stable.json) — the switch is ProOS's,
for every box at once. Never raises.
"""
from __future__ import annotations

import json
import os

from proos import coreupdate as _cu

MARK = os.path.join(os.environ.get("PROOS_DATA_DIR", "/data"), "apps_updated_for")


def check(sup=_cu._sup, read_list=_cu._list, mark=MARK) -> dict:
    out = {"updated": [], "current": []}
    try:
        try:
            allowed = bool((read_list() or {}).get("proos_apps_with_core"))
        except Exception as e:                                            # noqa: BLE001
            out["why"] = f"update list not read: {str(e)[:120]}"
            return out
        if not allowed:
            out["why"] = "the update list does not bring apps in with Core"
            return out
        me = sup("GET", "/addons/self/info") or {}
        ver = me.get("version")
        try:
            done_for = open(mark).read().strip()
        except OSError:
            done_for = ""
        if ver and done_for == ver:
            out["why"] = f"apps already brought up with Core {ver}"
            return out
        sup("POST", "/store/reload", timeout=120)
        for a in (sup("GET", "/addons") or {}).get("addons", []):
            slug = a.get("slug")
            if not slug or slug == me.get("slug"):
                continue
            if not a.get("update_available"):
                out["current"].append(slug)
                continue
            try:
                sup("POST", f"/addons/{slug}/update", {"background": True}, timeout=60)
                out["updated"].append(f"{a.get('name') or slug} {a.get('version')}→{a.get('version_latest')}")
            except Exception as e:                                        # noqa: BLE001
                out.setdefault("failed", []).append(f"{slug}: {str(e)[:100]}")
        if ver and not out.get("failed"):
            with open(mark, "w") as f:
                f.write(ver)
        out["core"] = ver
        return out
    except Exception as e:                                                # noqa: BLE001
        out["error"] = str(e)[:300]
        return out
