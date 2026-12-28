"""2196 — THE PLATFORM'S OWN UPDATES OFF THE UPDATES PAGE ON PROOS'S OWN SYSTEM (found in the Pi page sweep, 28 Dec 19:2x).

READ on the Pi: the box's Supervisor fetches the platform's own update list (version.home-assistant.io/stable.json —
"Fetching update data from …" in its log; it uses ProOS's list only when its start passes SUPERVISOR_VERSION_URL,
supervisor coresys.init_update_sources). So Pro 2 › Updates offered "ProOS Core 2026.12.2-10o → 2026.12.3" — the
platform's own release, with no ProOS screens and no ProOS image of that number. One press would have broken the box.
On ProOS's own platform image the platform's release and the system are moved by ProOS (2193), so their two update
entries (the hassio integration's, by unique id) are switched off here. ProOS Core 2.0's own entry stays — 2194 uses it.
Never raises.
"""
from __future__ import annotations

OFF = ("home_assistant_core_version_latest", "home_assistant_os_version_latest")


def ensure(ws_call) -> dict:
    out = {"switched_off": [], "already_off": []}
    try:
        for e in ws_call("config/entity_registry/list") or []:
            if e.get("platform") != "hassio" or e.get("unique_id") not in OFF:
                continue
            if e.get("disabled_by"):
                out["already_off"].append(e["entity_id"])
                continue
            ws_call("config/entity_registry/update", entity_id=e["entity_id"], disabled_by="user")
            out["switched_off"].append(e["entity_id"])
    except Exception as ex:                                               # noqa: BLE001
        out["error"] = str(ex)[:200]
    return out
