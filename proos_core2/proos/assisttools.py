"""ASSIST'S PLATFORM TOOLS ARE PART OF PROOS — register 1253.

Dave, 8 Nov 2026, after "assist fix the bedroom" handed the job to the installer: "Why … was the platform tools removed
its the … main tool for the whole communication to the platform"; then "yes please" to Core keeping it.

HOW IT WAS LOST (read, register 1253): the platform's tool server — the Home Assistant MCP Server add-on
(github.com/homeassistant-ai/ha-mcp) — was installed by hand on the old house box in August. On 18 Oct the ProOS image
was built (register 942) and the home moved onto the flashed G-Flip; the image's first boot and Core's own set-up
install Core, Whisper, Piper, Matter, the microphone and the panel screen — never the platform's tool server. Nothing
noticed: Core printed one line to its log, and Assist carried on without the platform's integration details, its log
or its service calls (register 1252, measured).

WHAT THIS DOES: the same thing panelsetup does for the panel's pieces, through the platform's own machinery (the
Supervisor's store): the add-on's repository is in the store, the add-on is installed, starts on boot, and is running.
A box where all of that is already true gets no writes (converge, don't clobber). Its options are the add-on's own —
it writes its own secret address into them on first start, which is exactly where Core's discovery reads it (ha_mcp).
"""
from proos import panelsetup as _ps

REPO = "https://github.com/homeassistant-ai/ha-mcp"
ADDON = "ha_mcp"


def ensure(sup) -> dict:
    """`sup(method, path, payload=None, timeout=...)` is the Supervisor (Core's _sv). Returns what it did; `done` only
    when the add-on is installed, on boot and started."""
    out = {"done": False}
    slug = _ps._repo_slug(sup, REPO)
    if not slug:
        sup("POST", "/store/repositories", {"repository": REPO})
        slug = _ps._repo_slug(sup, REPO)
        out["repository_added"] = bool(slug)
    if not slug:
        out["error"] = "the platform's store did not take the repository %s" % REPO
        return out
    addon = "%s_%s" % (slug, ADDON)
    out["addon"] = addon
    out.update(_ps.ensure_addon(sup, addon, None, start=True))
    try:
        info = sup("GET", "/addons/%s/info" % addon) or {}
        if info.get("watchdog") is False:
            sup("POST", "/addons/%s/options" % addon, {"watchdog": True})   # the platform restarts it if it falls over
            out["watchdog"] = True
        # 2187c (read on the Pi 28 Dec 11:10, the app's own settings text in 10.0.0): strict best-practices mode now
        # also covers "service calls and Assist management" — every everyday control from Assist came back
        # BPS_ACKNOWLEDGMENT_REQUIRED. 1.0's tool server (9.1.1 on Dave's house) guarded only automations, scripts,
        # scenes, helpers, dashboards and raw YAML. Kept as 1.0 had it: strict stays on for those; service calls are
        # taken out (the app's own setting strict_bps_ungated_tools, its example "ha_call_service"). ProOS's own guards
        # (port guard, consent, read-back) still stand in front of every service call Assist makes.
        opts = dict(info.get("options") or {})
        if "strict_bps_ungated_tools" in opts:
            have = [t.strip() for t in str(opts.get("strict_bps_ungated_tools") or "").split(",") if t.strip()]
            if "ha_call_service" not in have:
                opts["strict_bps_ungated_tools"] = ",".join(have + ["ha_call_service"])
                sup("POST", "/addons/%s/options" % addon, {"options": opts})
                sup("POST", "/addons/%s/restart" % addon, None, timeout=180)
                out["service_calls_ungated"] = True
        out["done"] = bool(info.get("version")) and (sup("GET", "/addons/%s/info" % addon) or {}).get("state") == "started"
    except Exception as e:                                       # noqa: BLE001
        out["error"] = str(e)[:200]
    return out
