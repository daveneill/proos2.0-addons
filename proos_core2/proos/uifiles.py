"""2200 — ProOS's own Pro 2.0 pages and the homeowner dashboard, delivered by Core (Dave 29 Dec 06:25).

Core carries them in /app/proos_ui (proos-pages.js, version.txt, dashboard.html) and keeps an identical copy in the
platform's config folder (<config>/proos_ui), which Core's door serves at /proos_ui/. The screens fetch the pages from
there (falling back to their own built-in copy), so a change to one of these pages is a Core update — 1.0's turnaround.
Converges: writes only what differs, removes nothing it did not put there. Never raises.
"""
from __future__ import annotations

import os
import tempfile

SRC = os.environ.get("PROOS_UI_SRC", "/app/proos_ui")
HA_CONFIG = "/homeassistant" if os.path.isdir("/homeassistant") else "/config"


def install(config_dir: str | None = None, src: str | None = None) -> dict:
    src = src or SRC
    dest = os.path.join(config_dir or HA_CONFIG, "proos_ui")
    out = {"dest": dest, "written": [], "current": [], "errors": []}
    try:
        names = sorted(n for n in os.listdir(src) if not n.startswith("."))
    except Exception as e:                                                # noqa: BLE001
        out["errors"].append("no pages in this Core: %s" % e)
        return out
    try:
        os.makedirs(dest, exist_ok=True)
    except Exception as e:                                                # noqa: BLE001
        out["errors"].append("mkdir failed: %s" % e)
        return out
    # version.txt last: the screens ask for the pages by it, so it changes only once the pages are in place
    names.sort(key=lambda n: n == "version.txt")
    for n in names:
        try:
            want = open(os.path.join(src, n), "rb").read()
            dst = os.path.join(dest, n)
            if os.path.exists(dst) and open(dst, "rb").read() == want:
                out["current"].append(n)
                continue
            fd, tmp = tempfile.mkstemp(dir=dest, prefix="." + n + ".")
            with os.fdopen(fd, "wb") as fh:
                fh.write(want)
            os.replace(tmp, dst)
            out["written"].append(n)
        except Exception as e:                                            # noqa: BLE001
            out["errors"].append("%s: %s" % (n, e))
    return out
