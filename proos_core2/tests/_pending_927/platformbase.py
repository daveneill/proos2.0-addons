"""
ProOS Core - the platform's address inside the box: asked, never typed (register 927, 17 Oct 2026).

SEEN ON THE FIRST G-FLIP (Home Assistant OS 18.3, Core 1.0.976): the platform answers on port 80, and :8123
sends a 307 to it. Core had http://homeassistant:8123 written into first-boot onboarding (provision), the
installer sign-in (proauth) and token checks (auth). A read follows a redirect; a send does not - so the
owner-login send failed ("auto-onboard - FAILED: HTTP 307") and the box sat on "Setting Up This Box".

NOW: the Supervisor's own record (GET /core/info: the platform's address and port - the same record the front
door reads, frontdoor.platform_address) names the door. One public read through that door (GET /api/onboarding)
is followed to wherever the platform actually answers, and the origin of that answer is the base every send
uses. Measured on the box, never assumed.

PLUMBING, declared: the answer is kept KEPT_S (60 s, as the front door keeps its own). If the Supervisor cannot
be asked and nothing has ever been learned, the Supervisor's own name for the platform on its documented port
(FALLBACK) is tried - the behaviour before this build - and that guess is never kept, so the next request asks
again. If the platform goes quiet later, the last place it answered stands.
"""
from __future__ import annotations   # register 499: the gate's python3 is 3.9

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

SUPERVISOR_TOKEN = os.environ.get("SUPERVISOR_TOKEN", "")
FALLBACK = "http://homeassistant:8123"
KEPT_S = 60.0
_KEPT = {"at": 0.0, "url": None}


def _supervisor_core_info() -> dict:
    """The Supervisor's record of the platform (/core/info: ip_address, port, ...)."""
    req = urllib.request.Request("http://supervisor/core/info")
    if SUPERVISOR_TOKEN:
        req.add_header("Authorization", "Bearer " + SUPERVISOR_TOKEN)
    with urllib.request.urlopen(req, timeout=5) as r:
        body = json.loads(r.read().decode() or "{}")
    return (body.get("data") if isinstance(body, dict) and "data" in body else body) or {}


INFO_FN = _supervisor_core_info   # benches stand a fake record in


def _origin(u: str) -> str | None:
    try:
        p = urllib.parse.urlsplit(u)
    except Exception:                                            # noqa: BLE001
        return None
    if not p.scheme or not p.netloc:
        return None
    return "%s://%s" % (p.scheme, p.netloc)


def _answers_at(door: str) -> str | None:
    """Where the platform actually answers when asked at `door`: the origin of the final answer after any
    redirect. A 404 (an onboarded platform's /api/onboarding) is still an answer, from where it was given."""
    try:
        with urllib.request.urlopen(door + "/api/onboarding", timeout=5) as r:
            return _origin(r.geturl())
    except urllib.error.HTTPError as e:
        return _origin(e.geturl() or door)
    except Exception:                                            # noqa: BLE001
        return None


def forget() -> None:
    """Drop the kept answer (benches; a network change)."""
    _KEPT.update(at=0.0, url=None)


def url(now: float | None = None) -> str:
    """The base URL (scheme://host:port) where the platform answers, for every send Core makes to it."""
    now = now or time.time()
    if _KEPT["url"] and now - _KEPT["at"] < KEPT_S:
        return _KEPT["url"]
    doors = []
    try:
        d = INFO_FN() or {}
        host, port = d.get("ip_address"), d.get("port")
        if host and port:
            doors.append("http://%s:%d" % (host, int(port)))
    except Exception:                                            # noqa: BLE001
        pass
    if FALLBACK not in doors:
        doors.append(FALLBACK)
    for door in doors:
        got = _answers_at(door)
        if got:
            _KEPT.update(at=now, url=got)
            return got
    return _KEPT["url"] or FALLBACK
