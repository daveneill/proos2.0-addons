"""CORE 2.0 — the device page's ProOS lines (register 2100; corrected by 2111).

The page is the platform's own device page. This part serves only facts(device_id): the address the platform's
integration talks to for this device (its config entry's own host). REGISTER 2111 (Dave 26 Dec 2026: "we were meant
to be migrating 1.0 … and you keep rebuilding something already done"): the device's power path, and Power Cycle, are
1.0's recovery binding and executor (server.py: _binding_for, /watchers/recovery's write, _reload_integration with
_power_cycle / _poe_cycle — registers 446, 450). The 2.0 copies that stood here (an outlet store of their own and a
cycle of their own) are gone.
"""
from __future__ import annotations


def address_of_entry(entry: dict | None) -> str:
    """The host an integration entry talks to ('' when it keeps none — e.g. one entry for every Sonos)."""
    d = (entry or {}).get("data") or {}
    for k in ("host", "address", "hostname", "ip", "ip_address"):
        v = d.get(k)
        if v:
            return str(v).strip()
    url = d.get("url")
    if url:
        try:
            from urllib.parse import urlparse
            return urlparse(str(url)).hostname or ""
        except Exception:                                        # noqa: BLE001
            return ""
    return ""


def facts(client, device_id: str) -> dict:
    from . import platform_entries as _pe
    dev = next((d for d in (client.device_registry() or []) if d.get("id") == device_id), None)
    if not dev:
        return {"error": "no such device"}
    entries = [e for e in (dev.get("config_entries") or []) if e]
    primary = dev.get("primary_config_entry") or (entries[0] if entries else None)
    addr = address_of_entry(_pe.by_id(primary)) if primary else ""
    return {"device_id": device_id, "entry_id": primary, "address": addr or None}
