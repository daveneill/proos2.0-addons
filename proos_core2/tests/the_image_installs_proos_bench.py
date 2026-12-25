"""THE IMAGE INSTALLS PROOS ON ITS FIRST BOOT — register 942.
Run: python3 tests/the_image_installs_proos_bench.py

Dave, 18 Oct 2026: the image he flashes "needs to install and configure everything … nothing from home assistant can
be seen". DRIVEN: the real image/proos_bootstrap/steps.run against a stand-in Supervisor that starts as a freshly
flashed box does (the platform's own store only), pass after pass; then a pass on the right box writes nothing.
"""
import asyncio
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "..", "image")
spec = importlib.util.spec_from_file_location("steps", os.path.join(IMG, "proos_bootstrap", "steps.py"))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


class Sup:
    def __init__(self):
        self.repos = [{"slug": "core", "source": "core"}, {"slug": "a0d7b954", "source": "https://github.com/hassio-addons/repository"}]
        self.core = None
        self.host = {"hostname": "homeassistant"}
        self.writes = []

    async def __call__(self, method, path, payload=None, timeout=60):
        if method != "GET":
            self.writes.append((method, path))
        if path == "/store/repositories":
            if method == "POST":
                assert payload["repository"] == "https://github.com/daveneill/proos-addons"
                self.repos.append({"slug": "b333b432", "source": payload["repository"]})
            return list(self.repos)
        if path == "/store/addons":
            ads = [{"slug": "core_whisper", "repository": "core", "installed": False},
                   {"slug": "a0d7b954_proos_core", "repository": "a0d7b954", "installed": False}]   # a look-alike elsewhere
            if any(r["slug"] == "b333b432" for r in self.repos):
                ads.append({"slug": "b333b432_proos_core", "repository": "b333b432", "installed": self.core is not None})
            return {"addons": ads}
        if path == "/store/addons/b333b432_proos_core/install":
            self.core = {"options": {"home_id": "", "panel": False, "set_hostname": False, "require_auth": True},
                         "boot": "manual", "state": "stopped", "watchdog": False}
            return {}
        if path.startswith("/addons/b333b432_proos_core/"):
            a = self.core
            if path.endswith("/info"):
                return json.loads(json.dumps(a))
            if path.endswith("/options"):
                a.update(payload)
                return {}
            if path.endswith("/start"):
                a["state"] = "started"
                return {}
            if path.endswith("/restart"):
                return {}
        if path == "/host/info":
            return dict(self.host)
        if path == "/host/options":
            self.host["hostname"] = payload["hostname"]
            return {}
        raise RuntimeError("unexpected %s %s" % (method, path))


sup = Sup()
r1 = asyncio.run(S.run(sup))
check("a fresh box: the ProOS store is added", any(r["source"] == S.STORE_URL for r in sup.repos))
check("  …ProOS Core installed from THAT store, never a look-alike of the same name", r1.get("slug") == "b333b432_proos_core" and sup.core is not None)
check("  …set as a wall panel, everything else as Core ships it",
      sup.core["options"] == {"home_id": "", "panel": True, "set_hostname": False, "require_auth": True})
check("  …on every boot, watched, and started", (sup.core["boot"], sup.core["watchdog"], sup.core["state"]) == ("auto", True, "started"))
check("  …the box named proos (found at proos.local)", sup.host["hostname"] == "proos")
check("  …and only then done", r1.get("done") is True)
sup.writes.clear()
r2 = asyncio.run(S.run(sup))
check("a pass on a right box writes nothing — got %r" % sup.writes, sup.writes == [] and r2.get("done") is True)

empty = Sup()
empty.repos.append({"slug": "b333b432", "source": "https://github.com/daveneill/proos-addons.git/"})
orig = empty.__call__


async def no_core(method, path, payload=None, timeout=60):
    if path == "/store/addons":
        return {"addons": []}
    return await orig(method, path, payload, timeout)
r3 = asyncio.run(S.run(no_core))
check("the store already there (any spelling of its address) is not added twice; no Core in it yet → not done, tries again",
      not any(w[0] == "POST" and w[1] == "/store/repositories" for w in empty.writes) and r3.get("done") is False)

sec = Sup()
order = []
orig_sec = sec.__call__


async def watch(method, path, payload=None, timeout=60):
    if path.startswith("/addons/") and (path.endswith("/options") or path.endswith("/start")):
        order.append((path.rsplit("/", 1)[1], dict((payload or {}).get("options") or {})))
    return await orig_sec(method, path, payload, timeout)
r4 = asyncio.run(S.run(watch, secret="bench-servicing-secret"))
check("register 943: the image's servicing secret becomes Core's owner_secret BEFORE Core first starts (it makes the "
      "Developer login on that start)",
      [o[0] for o in order] == ["options", "start"] and order[0][1].get("owner_secret") == "bench-servicing-secret")
check("  …and is never in the report or the mark", "bench-servicing-secret" not in json.dumps(r4))
sec.core["options"]["owner_secret"] = "already-set"
asyncio.run(S.run(watch, secret="bench-servicing-secret"))
check("  …a box whose secret is already set keeps it", sec.core["options"]["owner_secret"] == "already-set")

# register 945: the box's own address goes to Core only once the platform's move inside the box is confirmed
ins = Sup()
asyncio.run(S.run(ins))
check("945: while the platform's move inside the box is not confirmed, Core is NOT given the box's address (port 80 "
      "stays the platform's — the box keeps working as before)", "network" not in ins.core)
asyncio.run(S.run(ins, platform_inside=True))
check("  …once confirmed, Core answers the box's own address (host port 80), and is restarted onto it",
      (ins.core.get("network") or {}).get("80/tcp") == 80 and ("POST", "/addons/b333b432_proos_core/restart") in ins.writes)
ins.writes.clear()
asyncio.run(S.run(ins, platform_inside=True))
check("  …and a right box is left alone", ins.writes == [])

CFG = open(os.path.join(IMG, "configuration.yaml"), encoding="utf-8").read()
check("945 READ: the image asks the platform to try port 8123 bound inside the box (127.0.0.1 and its Supervisor-network "
      "address), between markers the first boot removes",
      "server_port: 8123" in CFG and "- 127.0.0.1" in CFG and "- 172.30.32.1" in CFG
      and S.HTTP_BEGIN in CFG and S.HTTP_END in CFG)
stripped = S.strip_http_block(CFG)
check("  …the removal takes the block and nothing else", "http:" not in stripped and "server_port" not in stripped
      and "proos_bootstrap:" in stripped and "automation: !include automations.yaml" in stripped
      and S.strip_http_block(stripped) == stripped)
check("READ: the image's configuration loads the first boot, and keeps the platform's own editors",
      "\nproos_bootstrap:\n" in CFG and "automation: !include automations.yaml" in CFG and "script: !include scripts.yaml" in CFG)
# 970rr (Dave, 23 Oct 19:18: "start working on a new image") — the box is born with the ONE PROOS ACCOUNT sign-in
import tempfile as _tf                                                    # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))   # Core's own modules
from proos import accountsignin as _ACS                                   # noqa: E402
_blk = _ACS.CONFIG_BLOCK.split("homeassistant:", 1)[1]
check("970rr READ: the image's configuration carries the ProOS sign-in exactly as Core writes it — the platform's local "
      "sign-in first (the installer's login), then the ProOS account program",
      ("\nhomeassistant:" + _blk) in CFG and CFG.index("type: homeassistant") < CFG.index("type: command_line"))
_d = _tf.mkdtemp()
open(os.path.join(_d, "configuration.yaml"), "w").write(CFG)
check("  …so Core, starting on the new box, finds it already there (no second restart) — driven",
      _ACS.ensure_config(_d) == "present")
check("  …and the first boot's http removal leaves it in place", "/config/.proos/signin.py" in S.strip_http_block(CFG))
INIT = open(os.path.join(IMG, "proos_bootstrap", "__init__.py"), encoding="utf-8").read()
check("READ: it runs once — a mark, written only when done", ".proos_bootstrap.json" in INIT and 'if rep.get("done"):' in INIT)
B = open(os.path.join(IMG, "build_image.py"), encoding="utf-8").read()
check("READ: the image hides the boot menu and draws nothing on the screen before ProOS",
      "timeout_style=hidden" in B and "fbcon=map:9" in B and "quiet" in B)
check("READ: the image checks its own work (the filesystem checks clean, every file reads back)", "e2fsck" in B and "read back differs" in B)
check("READ: the start is a coroutine on the platform's own loop (a plain function ran on a worker thread and never "
      "started — 'no running event loop', seen on the real platform)", "async def _start(" in INIT)
check("945 READ: it is promoted only after the platform answers on its new address, inside the platform's own five-minute "
      "guard, and Core waits for that answer", "async_promote_pending()" in INIT and "manifest.json" in INIT
      and "range(48)" in INIT and "platform_inside=inside[\"ok\"]" in INIT)
check("READ: the secret goes on the disk readable by the platform alone, and the first boot deletes it once done",
      'mode 0100600' in B and "os.remove(secret_path)" in INIT and ".proos_servicing_secret" in INIT)

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
