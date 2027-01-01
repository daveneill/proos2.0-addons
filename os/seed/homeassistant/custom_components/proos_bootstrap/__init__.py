"""ProOS first boot (register 942) — the platform's own process asks its Supervisor to install ProOS Core, once.

Shipped only inside the ProOS image (image/build_image.py writes it into the platform's config folder). The steps
are in steps.py; this file is the plumbing: the Supervisor's address and key (which the platform's process already
holds), a retry every minute until it is done, and a mark so it never runs again after that.
"""
import asyncio
import json
import logging
import os

import aiohttp

from homeassistant.const import EVENT_HOMEASSISTANT_STARTED
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from . import steps

DOMAIN = "proos_bootstrap"
CONFIG_SCHEMA = cv.empty_config_schema(DOMAIN)
_LOG = logging.getLogger(__name__)
RETRY_S = 60


async def async_setup(hass, config):
    mark = hass.config.path(".proos_bootstrap.json")
    if os.path.exists(mark):
        return True
    if not (os.environ.get("SUPERVISOR_SOCKET") or os.environ.get("SUPERVISOR_TOKEN")
            or os.environ.get("HASSIO_TOKEN")):
        _LOG.warning("ProOS first boot: no Supervisor on this box — nothing to do")
        return True
    # 2296 (Dave 2 Jan 06:59, the first sign-in on a new box showed the platform's repair "Deprecated use of the
    # Supervisor API token … a request to /core/info"): the Supervisor is reached the platform's own way — its
    # connection (hassio get_supervisor_connection: its private socket when the box has one, the old address and key
    # only when it has not). This helper no longer builds its own call with the platform's key over the network.
    try:
        from homeassistant.components.hassio.handler import get_supervisor_connection
        conn = get_supervisor_connection(hass)
        sup_session, base, auth = conn.session, str(conn.base_url).rstrip("/"), dict(conn.auth_headers)
    except Exception:  # noqa: BLE001 — a platform without that connection: its older address and key
        token = os.environ.get("SUPERVISOR_TOKEN") or os.environ.get("HASSIO_TOKEN") or ""
        sup_session, base = async_get_clientsession(hass), "http://" + os.environ.get("SUPERVISOR", "supervisor")
        auth = {"Authorization": "Bearer " + token}

    async def sup(method, path, payload=None, timeout=60):
        async with sup_session.request(method, base + path, json=payload, headers=auth,
                                   timeout=aiohttp.ClientTimeout(total=timeout)) as r:
            body = await r.json(content_type=None)
            if r.status >= 400 or (isinstance(body, dict) and body.get("result") == "error"):
                raise RuntimeError("supervisor %s %s: %s %s" % (method, path, r.status,
                                   (body or {}).get("message") if isinstance(body, dict) else body))
            return body.get("data") if isinstance(body, dict) else body

    # register 943: Protech's servicing secret, when the image carries one — handed to Core, then deleted from the disk
    secret_path = hass.config.path(".proos_servicing_secret")

    def _read_secret():
        try:
            with open(secret_path, encoding="utf-8") as fh:
                return fh.read().strip() or None
        except FileNotFoundError:
            return None

    # 2304 (2 Jan, test Pi: the platform stayed on port 80): the Supervisor's connection (above) can be its private
    # socket, which reaches only the Supervisor. Checking the platform itself at 127.0.0.1 goes over the ordinary
    # network, as it always did before 2296.
    session = async_get_clientsession(hass)

    # register 945: the platform kept inside the box. The image's configuration.yaml gives the platform a setting to try
    # (port 8123, bound to 127.0.0.1 and its address on the Supervisor's network); the platform tries it as "pending"
    # and puts the old one back by itself after 5 minutes unless it is promoted. It is promoted here only once the
    # platform answers on that address; then the YAML block is removed (the platform ignores it from then on).
    inside = {"ok": False, "why": "not checked"}
    inside_done = asyncio.Event()

    async def confirm_inside():
        try:
            try:
                from homeassistant.components.http.config import ActiveConfigType, async_get_and_load_store
            except ImportError:
                inside["why"] = "this platform has no stored HTTP settings"
                return
            store = await async_get_and_load_store(hass)
            pend = store.pending
            if pend is None:
                st = store.stable or {}
                hosts = st.get("server_host") or []
                inside["ok"] = bool(hosts) and all(h in ("127.0.0.1", "::1", "172.30.32.1") for h in hosts)
                inside["why"] = "already confirmed" if inside["ok"] else "the platform listens on the home's network"
                return
            if store.active_config_type is not ActiveConfigType.PENDING or pend.get("error"):
                inside["why"] = "the setting was not taken (%s)" % (pend.get("error") or store.active_config_type)
                return
            port = int(pend.get("server_port") or 8123)
            for _ in range(48):                       # up to four minutes, inside the platform's own five
                try:
                    async with session.get("http://127.0.0.1:%d/manifest.json" % port, timeout=5) as r:
                        if r.status == 200:
                            break
                except Exception:  # noqa: BLE001
                    pass
                await asyncio.sleep(5)
            else:
                inside["why"] = "the platform did not answer on 127.0.0.1:%d — left to its own guard" % port
                return
            await store.async_promote_pending()
            inside["ok"], inside["why"] = True, "confirmed on 127.0.0.1:%d and promoted" % port

            def _strip():
                p = hass.config.path("configuration.yaml")
                with open(p, encoding="utf-8") as fh:
                    old = fh.read()
                new = steps.strip_http_block(old)
                if new != old:
                    with open(p, "w", encoding="utf-8") as fh:
                        fh.write(new)
            await hass.async_add_executor_job(_strip)
        except Exception as exc:  # noqa: BLE001
            inside["why"] = "could not confirm: %s" % str(exc)[:200]
        finally:
            _LOG.info("ProOS first boot: the platform inside the box — %s", inside)
            inside_done.set()

    hass.async_create_background_task(confirm_inside(), "proos_bootstrap_http")

    async def loop(_event=None):
        secret = await hass.async_add_executor_job(_read_secret)
        try:
            await asyncio.wait_for(inside_done.wait(), 300)
        except asyncio.TimeoutError:
            pass
        while True:
            try:
                rep = await steps.run(sup, _LOG.info, secret=secret, platform_inside=inside["ok"])
                _LOG.info("ProOS first boot: %s", rep)
                if rep.get("done"):
                    def _write():
                        with open(mark, "w", encoding="utf-8") as fh:
                            json.dump(rep, fh)
                        if os.path.exists(secret_path):
                            os.remove(secret_path)
                    await hass.async_add_executor_job(_write)
                    return
            except Exception as exc:  # noqa: BLE001 — never stop trying; the network may not be up yet
                msg = str(exc).replace(secret, "***") if secret else str(exc)
                _LOG.warning("ProOS first boot: will try again in %ss — %s", RETRY_S, msg)
            await asyncio.sleep(RETRY_S)

    # A coroutine, so the platform runs it on its own event loop. (A plain function is run on a worker thread, where
    # starting the task fails with "no running event loop" — the real platform showed it, register 943.)
    async def _start(_event=None):
        hass.async_create_background_task(loop(), "proos_bootstrap")

    hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED, _start)
    return True
