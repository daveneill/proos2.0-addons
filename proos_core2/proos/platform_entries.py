"""ProOS Core — the platform's own config entries, read where they live.

REGISTER 439 (13 Sep 2026). Dave: "all the main settings need to be a mirror
of the native platform — I'm sick of hearing that you write a patch to make
something work when the platform already owns it." Core kept its own copy
of the UniFi controller's host, username and password (and Protect's), of
ProOS Music's host and port, of the MCP server's address. A copy is right
until the day the platform's changes; that day was 13 Sep, when Core went on
calling the controller's OLD address for 86 seconds a call.

An integration's address and login are configured IN the integration and
nowhere else. This module reads the address from the platform's own
config-entry store, every time it is needed, and nothing in Core keeps a copy.
Register 695: the login is never read at all — see scrub(). REGISTER 2109 (Dave 26 Dec 2026) reverses that for
NETWORK integrations only: login_of() reads the login the installer gave the network integration once, in the
platform's own setup, for ProOS's port map. Every other integration's login is still dropped.

The platform's WebSocket API redacts an entry's ``data`` (host, credentials),
so the store is read on disk — the same store netmap.py already reads for
the reachability map, under the add-on's homeassistant_config map. If the
store cannot be read the answer is {} and the caller says so; nothing is
guessed and nothing is remembered.
"""
from __future__ import annotations

import json
import os

_STORAGE = ("/homeassistant" if os.path.isdir("/homeassistant/.storage") else "/config") + "/.storage"
_ENTRIES = os.environ.get("PROOS_PLATFORM_ENTRIES", os.path.join(_STORAGE, "core.config_entries"))


# REGISTER 695 (Dave, 6 Oct 2026, "yes"): ProOS reads an integration's ADDRESS,
# never its saved login. Passwords, usernames and tokens are dropped the moment
# the store is read, so no caller can ever hold one. The one key kept is
# UniFi Protect's own `api_key`: Dave ruled the same day that ProOS's direct
# Protect features stay (talk-back, PTZ, snapshots), and they need that key.
_SECRET_KEYS = frozenset(("password", "username", "user", "token", "access_token",
                          "refresh_token", "client_secret", "secret", "pin", "psk",
                          "passphrase", "passkey"))
_SECRET_PARTS = ("password", "secret", "token", "passphrase")


def _is_secret(key) -> bool:
    k = str(key).lower()
    if k == "api_key":
        return False
    return k in _SECRET_KEYS or any(part in k for part in _SECRET_PARTS)


def scrub(entry: dict) -> dict:
    """A copy of a config entry with every login, password and token removed
    from its ``data`` and ``options`` — the address and the settings stay."""
    out = dict(entry or {})
    for part in ("data", "options"):
        if isinstance(out.get(part), dict):
            out[part] = {k: v for k, v in out[part].items() if not _is_secret(k)}
    return out


def _all() -> list:
    try:
        with open(_ENTRIES, encoding="utf-8") as fh:
            d = json.load(fh) or {}
        return [scrub(e) for e in ((d.get("data") or {}).get("entries") or [])]
    except Exception:  # noqa: BLE001 — unreadable store: no entries, no guess
        return []


def entries(domain: str) -> list:
    """Every entry the platform holds for an integration domain, disabled ones
    left out, in the platform's own order."""
    return [e for e in _all() if e.get("domain") == domain and not e.get("disabled_by")]


def entry(domain: str) -> dict | None:
    """The platform's first live entry for the domain, or None."""
    es = entries(domain)
    return es[0] if es else None


def data(domain: str) -> dict:
    """The entry's own ``data`` — host, port, verify_ssl, url, whatever the
    integration keeps except its login (register 695) — or {} when there is none."""
    e = entry(domain)
    return dict((e or {}).get("data") or {})


def host_of(domain: str) -> str:
    """The host the platform itself talks to for this integration, '' if none."""
    d = data(domain)
    for k in ("host", "address", "hostname", "ip", "ip_address"):
        v = d.get(k)
        if v:
            return str(v).strip()
    url = d.get("url")
    if url:
        try:
            from urllib.parse import urlparse
            return urlparse(str(url)).hostname or ""
        except Exception:  # noqa: BLE001
            return ""
    return ""


def by_id(entry_id: str) -> dict | None:
    """The platform's entry with this id, or None."""
    for e in _all():
        if e.get("entry_id") == entry_id:
            return e
    return None


def options(entry_id: str) -> dict:
    """The entry's own ``options`` — what its options flow saved — or {}."""
    return dict((by_id(entry_id) or {}).get("options") or {})


# REGISTER 2109 (Dave, 26 Dec 2026 06:32): the port map is ProOS added to every network integration, "if we require a
# admin level for the integration setup then we enter this once per integration as per the platform". The login the
# installer gave the network integration in the platform's own setup is read here, for the port map, and nowhere else.
# Read on each call (never copied), so a Reconfigure in the platform is used the next read.
NETWORK_DOMAINS = ("unifi", "tplink_omada")


def login_of(domain: str) -> dict | None:
    """{host, port, username, password, site, verify_ssl, entry_id, title} from the platform's own entry for a NETWORK
    integration, or None (not added, disabled, or not a network integration)."""
    if domain not in NETWORK_DOMAINS:
        return None
    try:
        with open(_ENTRIES, encoding="utf-8") as fh:
            raw = ((json.load(fh) or {}).get("data") or {}).get("entries") or []
    except Exception:  # noqa: BLE001
        return None
    for e in raw:
        if e.get("domain") != domain or e.get("disabled_by"):
            continue
        d = dict(e.get("data") or {})
        user, pw = d.get("username"), d.get("password")
        if not (user and pw):
            return None
        h = ""
        for k in ("host", "address", "url"):
            if d.get(k):
                h = str(d[k]).strip()
                break
        return {"host": h, "port": d.get("port"), "username": str(user), "password": str(pw),
                "site": d.get("site") or d.get("site_id") or "default", "verify_ssl": bool(d.get("verify_ssl")),
                "entry_id": e.get("entry_id"), "title": e.get("title") or domain}
    return None


# REGISTER 2123 (Dave 26 Dec: "we enter this once per integration as per the platform"): the UniFi suite's Access
# integration keeps its own API token in its platform entry; ProOS's Access features (people, PINs, the log) read it
# there instead of asking the installer for a second one. Read on every call, never copied.
TOKEN_DOMAINS = ("unifi_access",)


def token_of(domain: str) -> dict | None:
    """{host, token, entry_id} from the platform's own entry for a TOKEN_DOMAINS integration, or None."""
    if domain not in TOKEN_DOMAINS:
        return None
    try:
        with open(_ENTRIES, encoding="utf-8") as fh:
            raw = ((json.load(fh) or {}).get("data") or {}).get("entries") or []
    except Exception:  # noqa: BLE001
        return None
    for e in raw:
        if e.get("domain") != domain or e.get("disabled_by"):
            continue
        d = dict(e.get("data") or {})
        tok = d.get("api_token") or d.get("token") or d.get("api_key")
        if not tok:
            return None
        h = str(d.get("host") or "").strip()
        if "://" in h:
            from urllib.parse import urlparse
            h = urlparse(h).hostname or ""
        return {"host": h.split(":")[0], "token": str(tok), "entry_id": e.get("entry_id")}
    return None
