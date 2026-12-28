"""2193 — NEW SCREENS WITHOUT A NEW IMAGE (Dave 28 Dec 17:52: "this bullshit 3-4 hours for an image").

On ProOS's own system the platform runs ProOS's own platform image (ghcr.io/daveneill/<machine>-proos), with the Pro 2.0
screens built in (2149). Every screens build is published within minutes as its own tag of that image,
"<platform version>-<screens build>" (proos-platform.yml). Core ships the build name it was made with
(/app/frontend2/BUILD). When the box's platform is not on that tag, Core asks the box's own Supervisor to move the
platform to it (POST /core/update {"version": ...}) — the same thing the Updates page does, a few minutes, the box's
data untouched. The update list (os/stable.json) names the same version, so the box never offers to move back.

Tried once per wanted version; a failed try (tag not published yet, no network) is tried again every 30 minutes, six
times at most. Never raises.
"""
from __future__ import annotations

import json
import os
import time
import urllib.request

SUPERVISOR = "http://supervisor"
STATE = os.path.join(os.environ.get("PROOS_DATA_DIR", "/data"), "screens_swap.json")
SRC = os.environ.get("PROOS_FRONTEND2_SRC", "/app/frontend2")
RETRY_S = 1800
MAX_TRIES = 6


def _sup(method, path, payload=None, timeout=20):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(SUPERVISOR + path, data=data, method=method)
    req.add_header("Authorization", "Bearer " + os.environ.get("SUPERVISOR_TOKEN", ""))
    if data is not None:
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read().decode()
    j = json.loads(body) if body else {}
    return j.get("data", j) if isinstance(j, dict) else j


def shipped_build() -> str:
    try:
        return open(os.path.join(SRC, "BUILD"), encoding="utf-8").read().strip()
    except Exception:                                                     # noqa: BLE001
        return ""


def wanted(current_version: str, build: str) -> str:
    """'2026.12.2' or '2026.12.2-10k' with build '10n' -> '2026.12.2-10n'."""
    base = (current_version or "").split("-", 1)[0]
    return f"{base}-{build}" if base and build else ""


def _load():
    try:
        return json.load(open(STATE, encoding="utf-8"))
    except Exception:                                                     # noqa: BLE001
        return {}


def _save(d):
    try:
        tmp = STATE + ".tmp"
        json.dump(d, open(tmp, "w", encoding="utf-8"))
        os.replace(tmp, STATE)
    except Exception:                                                     # noqa: BLE001
        pass


HA_CONFIG = "/homeassistant" if os.path.isdir("/homeassistant") else "/config"
_OLD_CHECK = '        if (core_info or {}).get("version") != PLATFORM_VERSION:'
_NEW_CHECK = ('        # 2193b: "2026.12.2-<screens>" is the same platform release with newer ProOS screens — never moved back\n'
              '        if str((core_info or {}).get("version") or "").split("-", 1)[0] != PLATFORM_VERSION:')


def fix_bootstrap(config_dir=None) -> str:
    """2193b: the image's first-start helper (proos_bootstrap) put the platform back on exactly its release whenever it
    ran, undoing a move to the screens tag. The box's own copy is corrected to compare the release only."""
    p = os.path.join(config_dir or HA_CONFIG, "custom_components", "proos_bootstrap", "steps.py")
    try:
        s = open(p, encoding="utf-8").read()
    except Exception:                                                     # noqa: BLE001
        return "no helper on this box"
    if _OLD_CHECK not in s:
        return "helper already compares the release only"
    try:
        tmp = p + ".tmp"
        open(tmp, "w", encoding="utf-8").write(s.replace(_OLD_CHECK, _NEW_CHECK))
        os.replace(tmp, p)
        return "helper corrected"
    except Exception as e:                                                # noqa: BLE001
        return "helper not corrected: %s" % str(e)[:120]


def ensure(sup=_sup, now=None, config_dir=None) -> dict:
    now = time.time() if now is None else now
    out = {"done": False}
    try:
        info = sup("GET", "/core/info") or {}
        image, cur = str(info.get("image", "")), str(info.get("version", ""))
        out.update(image=image, current=cur)
        if not image.endswith("-proos"):
            out.update(done=True, why="the platform's stock image — Core puts its screens in the folder instead")
            return out
        out["helper"] = fix_bootstrap(config_dir)
        if out["helper"].startswith("helper not corrected"):
            out["why"] = "the start-up helper would move the platform back"
            return out
        want = wanted(cur, shipped_build())
        out["wanted"] = want
        if not want or want == cur:
            out.update(done=True, why="already on this Core's screens")
            return out
        st = _load()
        if st.get("wanted") != want:
            st = {"wanted": want, "tries": 0, "last": 0}
        if st["tries"] >= MAX_TRIES:
            out.update(done=True, why=f"gave up after {st['tries']} tries: {st.get('error', '')}")
            return out
        if st["last"] and now - st["last"] < RETRY_S:
            out["why"] = "waiting to try again"
            return out
        st["tries"] += 1
        st["last"] = now
        _save(st)
        try:
            # long wait on purpose: the Supervisor answers when the new platform is pulled and started
            sup("POST", "/core/update", {"version": want, "backup": False}, timeout=1500)
            st["result"] = "moved"
            out.update(done=True, moved=True)
        except Exception as e:                                            # noqa: BLE001
            st["error"] = str(e)[:300]
            out["error"] = st["error"]
        _save(st)
        return out
    except Exception as e:                                                # noqa: BLE001
        out["error"] = str(e)[:300]
        return out
