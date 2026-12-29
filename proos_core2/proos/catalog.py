"""
ProOS Core - integration catalog sync.

Fetches the Protech-hosted master catalog (which HA integrations are Certified /
Native-allowed / Hidden and how they're supported) and caches it locally so each
site inherits Protech's central curation. Offline-safe: always falls back to the
last good cached copy; never raises to the caller.

Data flow:
  master catalog (Protech repo, versioned JSON)  ->  ProCore sync (this module)
  cached at /data/integration_catalog.json        ->  GET /catalog  ->  apps
The apps merge this against the box's own HA manifest/list to build the installer
and tech integration libraries.
"""
import json
import logging
import os
import urllib.request

_LOG = logging.getLogger("proos.catalog")

CACHE = os.path.join(os.environ.get("PROOS_DATA_DIR", "/data"), "integration_catalog.json")
# 2230 (Dave 30 Dec 08:30: "2.0 its own copy as remember plan is to not have 1.0 eventually"): 2.0's own catalog
DEFAULT_URL = ("https://raw.githubusercontent.com/daveneill/proos2.0-addons/"
               "main/proos-integration-catalog.json")


def _url() -> str:
    return (os.environ.get("PROOS_CATALOG_URL") or DEFAULT_URL).strip()


def _valid(d) -> bool:
    return isinstance(d, dict) and isinstance(d.get("integrations"), dict)


def load() -> dict:
    """Return the cached catalog (last good sync). Empty skeleton if none yet."""
    try:
        with open(CACHE, encoding="utf-8") as fh:
            d = json.load(fh)
        if _valid(d):
            return d
    except Exception:
        pass
    return {"version": 0, "integrations": {}, "defaults": {"uncatalogued_tier": "native"}, "stale": True}


LAST = {"at": None, "ok": None, "error": None}   # 2229: the last sync's outcome, said on GET /catalog


def sync(timeout: int = 10) -> dict:
    """Fetch the master catalog and cache it. On any failure, keep the last good
    cache and return it (marked stale). Never raises."""
    url = _url()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ProOS-Core"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
        d = json.loads(raw)
        if not _valid(d):
            raise ValueError("catalog missing 'integrations' map")
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        with open(CACHE, "w", encoding="utf-8") as fh:
            json.dump(d, fh)
        _LOG.info("catalog synced (v%s, %d integrations)", d.get("version"), len(d.get("integrations", {})))
        d = dict(d)
        d["synced"] = True
        LAST.update(at=__import__("time").time(), ok=True, error=None)
        return d
    except Exception as exc:
        _LOG.warning("catalog sync failed (%s); using cached copy", exc)
        LAST.update(at=__import__("time").time(), ok=False, error=f"{type(exc).__name__}: {exc}"[:300])
        cached = load()
        cached = dict(cached)
        cached["synced"] = False
        cached["sync_error"] = str(exc)
        return cached


# ── Published allowlist (per-site) ─────────────────────────────────────────
# Publish model, not block model: installers see NOTHING native by default.
# Tech/Owner publish specific native integrations to make them available to
# installers on this site. Certified integrations are always available; catalog
# 'hidden' are never. This list holds the native domains Tech has published here.
PUB = os.path.join(os.environ.get("PROOS_DATA_DIR", "/data"), "catalog_published.json")


def load_published() -> list:
    try:
        with open(PUB, encoding="utf-8") as fh:
            d = json.load(fh)
        return sorted({str(x) for x in d}) if isinstance(d, list) else []
    except Exception:
        return []


def save_published(domains) -> list:
    try:
        clean = sorted({str(x) for x in domains}) if isinstance(domains, list) else []
        os.makedirs(os.path.dirname(PUB), exist_ok=True)
        with open(PUB, "w", encoding="utf-8") as fh:
            json.dump(clean, fh)
        return clean
    except Exception as exc:
        _LOG.warning("published save failed: %s", exc)
        return load_published()


# ── 2230 (Dave 30 Dec 08:33 "B - with 3 bands"): 2.0 SHOWS every integration to an installer, in three bands —
# Certified (supported), Known (the platform integrations ProOS's catalog lists as native), Other (everything else,
# not supported). A Tech hides one on a box by UNPUBLISHING it; the catalog's Hidden tier is never shown. This list
# holds the domains a Tech has unpublished on this box (the 1.0 published list above is kept, unread by 2.0's gate).
UNPUB = os.path.join(os.environ.get("PROOS_DATA_DIR", "/data"), "catalog_unpublished.json")


def load_unpublished() -> list:
    try:
        with open(UNPUB, encoding="utf-8") as fh:
            d = json.load(fh)
        return sorted({str(x) for x in d}) if isinstance(d, list) else []
    except Exception:
        return []


def save_unpublished(domains) -> list:
    try:
        clean = sorted({str(x) for x in domains}) if isinstance(domains, list) else []
        os.makedirs(os.path.dirname(UNPUB), exist_ok=True)
        with open(UNPUB, "w", encoding="utf-8") as fh:
            json.dump(clean, fh)
        return clean
    except Exception as exc:
        _LOG.warning("unpublished save failed: %s", exc)
        return load_unpublished()


def band(doc: dict, domain: str) -> str:
    """certified | known | other | hidden — the 2.0 band of one integration."""
    t = (((doc or {}).get("integrations") or {}).get(domain) or {}).get("tier", "").lower()
    if t == "certified":
        return "certified"
    if t == "hidden":
        return "hidden"
    if t:
        return "known"
    return "other"
