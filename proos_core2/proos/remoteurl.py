"""THE HOME'S AWAY ADDRESS IS ProOS CONNECT'S — register 2238 (Dave 30 Dec 11:58: "I was under the impression that once
they have ProConnect it permits this part as well as all the voice assist etc"; 13:35 "That's all okay go ahead").

THE PLATFORM'S OWN MECHANISM (read 30 Dec in the platform's frontend source: data/core.ts saveCoreConfig sends
config/core/update with external_url; panels/config/network/ha-config-url-form.ts is the platform's own "Home Assistant
URL" form that writes it). The platform's companion apps use that address when the phone is away from the home's wifi.
On the Pi on 30 Dec it was empty, so the apps had nowhere to go away from home even though the Connect line was open.

So, while ProOS Connect has the home's line open, ProOS keeps the platform's external address at the address Connect
gives this home; when the line is withdrawn, ProOS clears the address it set. Converge, don't clobber: an address the
installer typed themselves (anything ProOS did not set) is never changed.
"""
from __future__ import annotations

import json
import os

MINE = "/data/remote_url_set.json"


def _mine():
    try:
        with open(MINE, encoding="utf-8") as fh:
            return json.load(fh).get("url")
    except Exception:  # noqa: BLE001
        return None


def _remember(url):
    try:
        with open(MINE + ".tmp", "w", encoding="utf-8") as fh:
            json.dump({"url": url}, fh)
        os.replace(MINE + ".tmp", MINE)
    except Exception:  # noqa: BLE001
        pass


def ensure(ws, app_url, line_open) -> dict:
    """One pass. app_url: the address Connect gives this home (or None). line_open: Connect's line is up and allowed."""
    out = {"changed": False}
    try:
        have = (ws("get_config") or {}).get("external_url")
    except Exception as e:  # noqa: BLE001
        out["error"] = "get_config: %s" % str(e)[:120]
        return out
    mine = _mine()
    out["had"] = have
    ours_or_empty = (not have) or (have == mine)
    if line_open and app_url:
        if have != app_url and ours_or_empty:
            ws("config/core/update", external_url=app_url)
            _remember(app_url)
            out["changed"] = True
            out["now"] = app_url
        elif have and have != app_url and not ours_or_empty:
            out["kept"] = "an address the installer set"
    elif have and have == mine:
        ws("config/core/update", external_url=None)
        _remember(None)
        out["changed"] = True
        out["now"] = None
    return out
