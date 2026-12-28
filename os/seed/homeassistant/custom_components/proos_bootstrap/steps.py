"""THE IMAGE'S FIRST BOOT — what a freshly flashed ProOS box does before ProOS Core exists (register 942; 2.0: 2131 —
the 2.0 store, ProOS Core 2.0, the platform pinned to the release the Pro 2.0 screens were built for).

Dave, 18 Oct 2026: the image he flashes "needs to install and configure everything … as if the mic and touchscreen are
fully working … nothing from home assistant can be seen".

The platform's own machinery does the work (the law: if the platform already does it, use the platform). The Supervisor
already knows how to add a store, install an add-on, set its options and start it; the platform's own process already
holds the Supervisor's key. This file only says, in order, what to ask the Supervisor for — once:

  1. the ProOS store (github.com/daveneill/proos-addons) is added
  2. ProOS Core is installed from it
  3. Core's options: the box is a wall panel (panel on) — everything else as Core ships it
  4. Core starts on every boot, and is started now
  5. the box is named proos, so it is found at proos.local

From there ProOS Core does the rest: it signs the platform in headless (no first-run screen), makes the installer login
(proos-install, changed at first sign-in), and — because panel is on — sets up the screen, the microphone, the voice and
the pipeline (core/proos/panelsetup.py).

Kept free of the platform's own imports so a bench can drive it with a stand-in Supervisor.
"""

STORE_URL = "https://github.com/daveneill/proos2.0-addons"   # 2131: the 2.0 store (Dave, 26 Dec: "2.0 to 2.0")
CORE_SUFFIX = "_proos_core2"
HOSTNAME = "proos"
CORE_OPTIONS = {}                 # 2131: the Raspberry Pi box is not a wall panel; the G-Flip image sets panel on
# 2131: the platform release the Pro 2.0 screens were built for. The platform's own first start installs the newest
# release; the Supervisor is asked to put this one on instead, before ProOS Core is installed.
PLATFORM_VERSION = "2026.12.2"


def _same_url(a, b):
    a = (a or "").strip().lower().rstrip("/")
    b = (b or "").strip().lower().rstrip("/")
    for s in (".git",):
        a = a[:-len(s)] if a.endswith(s) else a
        b = b[:-len(s)] if b.endswith(s) else b
    return a == b


async def run(sup, log=lambda *a: None, secret=None, platform_inside=False):
    """One pass. `sup(method, path, payload=None, timeout=...)` is the Supervisor, returning its `data`. Returns a
    report; `done` only when Core is installed, set as a panel, on boot, started and the box is named.

    `secret` (register 943): Protech's servicing secret, when the image carries one. It becomes Core's owner_secret
    BEFORE Core first starts — Core makes the Developer login on its first start, from this secret and the box's
    MAC, so the servicing page can work it out. Never in the report, never in a log line.

    `platform_inside` (register 945, carried to 2.0 by 2136): the platform's move inside the box has been confirmed.
    Only then is Core given the box's own address (host port 80) — Core 2.0's front door answers it."""
    out = {"done": False, "steps": []}

    if PLATFORM_VERSION:
        core_info = await sup("GET", "/core/info")
        # 2193b: "2026.12.2-<screens>" is the same platform release with newer ProOS screens — never moved back
        if str((core_info or {}).get("version") or "").split("-", 1)[0] != PLATFORM_VERSION:
            log("putting the platform on %s (was %s)" % (PLATFORM_VERSION, (core_info or {}).get("version")))
            await sup("POST", "/core/update", {"version": PLATFORM_VERSION}, timeout=1800)
            out["steps"].append("platform put on %s" % PLATFORM_VERSION)
            out["error"] = "the platform restarts on %s; carrying on after it starts" % PLATFORM_VERSION
            return out

    repos = await sup("GET", "/store/repositories")
    mine = next((r for r in (repos or []) if _same_url(r.get("source"), STORE_URL)), None)
    if not mine:
        await sup("POST", "/store/repositories", {"repository": STORE_URL}, timeout=300)
        out["steps"].append("store added")
        repos = await sup("GET", "/store/repositories")
        mine = next((r for r in (repos or []) if _same_url(r.get("source"), STORE_URL)), None)
    if not mine:
        out["error"] = "the ProOS store did not appear"
        return out

    store = await sup("GET", "/store/addons")
    addons = (store or {}).get("addons", []) if isinstance(store, dict) else (store or [])
    core = next((a for a in addons if str(a.get("slug", "")).endswith(CORE_SUFFIX)
                 and a.get("repository") == mine.get("slug")), None)
    if not core:
        out["error"] = "ProOS Core is not in the store yet"
        return out
    slug = core["slug"]
    out["slug"] = slug

    if not core.get("installed"):
        log("installing %s" % slug)
        await sup("POST", "/store/addons/%s/install" % slug, None, timeout=1800)
        out["steps"].append("core installed")

    info = await sup("GET", "/addons/%s/info" % slug)
    opts = dict(info.get("options") or {})
    want = dict(opts, **CORE_OPTIONS)
    if secret and not opts.get("owner_secret"):
        want["owner_secret"] = secret
    change = {}
    if platform_inside and (info.get("network") or {}).get("80/tcp") != 80:
        change["network"] = dict(info.get("network") or {}, **{"80/tcp": 80})
    if want != opts:
        change["options"] = want
    if info.get("boot") != "auto":
        change["boot"] = "auto"
    if info.get("watchdog") is False:
        change["watchdog"] = True
    if change:
        await sup("POST", "/addons/%s/options" % slug, change)
        out["steps"].append("core options set")
        if "network" in change:
            out["steps"].append("core answers the box's own address")
    if secret:
        out["secret_given"] = True

    if info.get("state") != "started":
        await sup("POST", "/addons/%s/start" % slug, None, timeout=600)
        out["steps"].append("core started")
    elif "options" in change or "network" in change:
        await sup("POST", "/addons/%s/restart" % slug, None, timeout=600)
        out["steps"].append("core restarted on its new options")

    host = await sup("GET", "/host/info")
    if (host or {}).get("hostname") != HOSTNAME:
        await sup("POST", "/host/options", {"hostname": HOSTNAME})
        out["steps"].append("box named proos")

    out["done"] = True
    return out


HTTP_BEGIN = "# >>> proos-http"
HTTP_END = "# <<< proos-http"


def strip_http_block(text):
    """configuration.yaml without the image's http block (register 945) — once the platform has stored and promoted
    the setting, the YAML is ignored by the platform and only raises a repair notice; nothing else in the file moves."""
    if HTTP_BEGIN not in text or HTTP_END not in text:
        return text
    head, rest = text.split(HTTP_BEGIN, 1)
    tail = rest.split(HTTP_END, 1)[1]
    tail = tail[1:] if tail.startswith("\n") else tail
    return head.rstrip("\n") + "\n\n" + tail.lstrip("\n")
