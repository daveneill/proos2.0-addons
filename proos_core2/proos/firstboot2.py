"""CORE 2.0 SETS UP A NEW BOX BY ITSELF (register 2131, Dave 26 Dec 13:46: "a fully working beta version to install
from scratch and commission").

1.0 already did a box's first run itself (registers 272-273, 449, 942): the platform signed in headless, the developer
and installer logins made, the pages put in place on every start ("install when different, leave alone when
identical"). Core 2.0 runs 1.0's provisioning unchanged (provision.ensure_provisioned / auto_onboard /
ensure_services_area, called from server.py) and adds only what 2.0 ships that 1.0 did not:

  * THE PRO 2.0 SCREENS — the platform's own frontend, ProOS's build of it, shipped inside Core as
    /app/frontend2/pro2_frontend.tgz.part* with its build name in /app/frontend2/BUILD. Installed into
    <platform config>/proos_frontend (the folder the platform's `frontend: development_repo` line names) when the build
    differs; the previous copy is kept beside it as proos_frontend.prev.
  * THE PROOS THEME — /app/frontend2/proos.yaml into <platform config>/themes/proos.yaml when it differs; then set as the
    platform's default for light and dark (frontend.set_theme, the platform's own service).

Both need the platform's next start to show; server.py restarts the platform once when anything was installed.
Never raises — a failure is returned in words and the box keeps running what it had.
"""
from __future__ import annotations

import hashlib
import os
import shutil
import tarfile
import time

HA_CONFIG = "/homeassistant" if os.path.isdir("/homeassistant") else "/config"
SRC = os.environ.get("PROOS_FRONTEND2_SRC", "/app/frontend2")
DEST = os.path.join(HA_CONFIG, "proos_frontend")
MARK = ".proos_build"


def shipped_build() -> str:
    try:
        return open(os.path.join(SRC, "BUILD"), encoding="utf-8").read().strip()
    except Exception:                                                     # noqa: BLE001
        return ""


def installed_build() -> str:
    try:
        return open(os.path.join(DEST, MARK), encoding="utf-8").read().strip()
    except Exception:                                                     # noqa: BLE001
        return ""


def install_frontend() -> dict:
    """Put the shipped Pro 2.0 screens in place when the build differs."""
    want = shipped_build()
    out = {"shipped": want, "installed_before": installed_build(), "installed": False}
    if not want:
        out["why"] = "no Pro 2.0 screens shipped in this Core"
        return out
    if out["installed_before"] == want and os.path.isdir(os.path.join(DEST, "hass_frontend")):
        out["current"] = True
        return out
    parts = sorted(p for p in os.listdir(SRC) if p.startswith("pro2_frontend.tgz.part"))
    if not parts:
        out["why"] = "the shipped screens are missing their parts"
        return out
    tmp_tgz = os.path.join(HA_CONFIG, ".proos_frontend_new.tgz")
    tmp_dir = os.path.join(HA_CONFIG, ".proos_frontend_new")
    try:
        with open(tmp_tgz, "wb") as w:
            for p in parts:
                with open(os.path.join(SRC, p), "rb") as r:
                    shutil.copyfileobj(r, w)
        shutil.rmtree(tmp_dir, ignore_errors=True)
        os.makedirs(tmp_dir)
        with tarfile.open(tmp_tgz, "r:gz") as t:
            for m in t.getmembers():                                      # never outside the folder
                if m.name.startswith("/") or ".." in m.name.split("/"):
                    raise ValueError("unsafe path in the shipped screens: %s" % m.name)
            t.extractall(tmp_dir)
        # the package holds proos_frontend/hass_frontend (as pi.sh unpacked it into /config)
        inner = os.path.join(tmp_dir, "proos_frontend")
        if not os.path.isdir(os.path.join(inner, "hass_frontend")):
            raise ValueError("the shipped screens have no hass_frontend folder")
        with open(os.path.join(inner, MARK), "w", encoding="utf-8") as f:
            f.write(want + "\n")
        prev = DEST + ".prev"
        shutil.rmtree(prev, ignore_errors=True)
        if os.path.isdir(DEST):
            os.replace(DEST, prev)
        os.replace(inner, DEST)
        out["installed"] = True
        out["dest"] = DEST
    except Exception as e:                                                # noqa: BLE001
        out["why"] = "the Pro 2.0 screens were not installed: %s" % str(e)[:200]
    finally:
        try:
            os.remove(tmp_tgz)
        except Exception:                                                 # noqa: BLE001
            pass
        shutil.rmtree(tmp_dir, ignore_errors=True)
    return out


def _sha(path: str) -> str:
    try:
        with open(path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    except Exception:                                                     # noqa: BLE001
        return ""


def install_theme() -> dict:
    src = os.path.join(SRC, "proos.yaml")
    dst = os.path.join(HA_CONFIG, "themes", "proos.yaml")
    out = {"installed": False}
    if not os.path.exists(src):
        out["why"] = "no theme shipped"
        return out
    if _sha(src) == _sha(dst):
        out["current"] = True
        return out
    try:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        tmp = dst + ".tmp"
        shutil.copyfile(src, tmp)
        os.replace(tmp, dst)
        out["installed"] = True
    except Exception as e:                                                # noqa: BLE001
        out["why"] = "the theme was not installed: %s" % str(e)[:200]
    return out


def config_has_frontend_line() -> bool:
    """The platform shows ProOS's screens only when configuration.yaml names the folder (the ProOS image writes it)."""
    try:
        text = open(os.path.join(HA_CONFIG, "configuration.yaml"), encoding="utf-8").read()
    except Exception:                                                     # noqa: BLE001
        return False
    return "development_repo: /config/proos_frontend" in text


def set_theme(ws_call) -> bool:
    """The platform's own service: ProOS as the default theme, light and dark."""
    try:
        ws_call("call_service", domain="frontend", service="reload_themes", service_data={})
        time.sleep(2)
        ws_call("call_service", domain="frontend", service="set_theme", service_data={"name": "ProOS", "mode": "light"})
        ws_call("call_service", domain="frontend", service="set_theme", service_data={"name": "ProOS", "mode": "dark"})
        return True
    except Exception:                                                     # noqa: BLE001
        return False
