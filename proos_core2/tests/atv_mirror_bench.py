"""THE ANDROID TV APP LIST IS THE PLATFORM'S — ProOS keeps no ledger, ships no
seed, and pushes nothing back.
Run: python3 tests/atv_mirror_bench.py

13 Sep 2026, register 442 (Build D). The Android TV integration keeps a
box's apps in its config entry's OPTIONS and publishes them as source_list.
ProOS held its own copy (atv_apps.json, "the master list"), shipped one
box's list as a seed keyed by entry id, and pushed the copy back into the
platform on a 20-second loop — so an app deleted in the platform's own
dialog came back, and an uninstalled app stayed on the glass forever.

RULES DRIVEN (the real functions read out of server.py, the platform faked):
 1. _atv_apps_of(entry_id): the entry's options.apps, {package: name}; {}
    when the entry holds none or does not exist
 2. _atv_write_apps: the options flow is the only save; when the
    integration keeps fewer than asked the answer is NOT ok and says so;
    when it refuses, NOT ok — nothing is stored to make up the difference
 3. _atv_learn_pass: an app seen running that the entry lacks is TAUGHT to
    the entry once; an app the entry already holds is left alone; a box
    whose driver refused is not hammered again; nothing is pushed back
 4. _atv_copy_apps: copies the SOURCE entry's own options to the targets
    through the flow
RULES PINNED (source):
 5. no ledger, no seed: _atv_ledger / _atv_seed / atv_seed.json / _ATV_LEDGER
    gone from server.py and zipfiles.txt; appctl.ANDROID_APPS gone;
    atv_apps.json only ever swept
"""
from __future__ import annotations

import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
TD = tempfile.mkdtemp()
STORE = os.path.join(TD, "core.config_entries")
os.environ["PROOS_PLATFORM_ENTRIES"] = STORE
os.environ["PROOS_DATA_DIR"] = TD

PASS = 0
FAIL = []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s  wanted %r got %r" % (name, want, got))


def bare(src):
    return "\n".join(l for l in src.splitlines() if not l.lstrip().startswith("#"))


def write_store(entries):
    with open(STORE, "w", encoding="utf-8") as fh:
        json.dump({"data": {"entries": entries}}, fh)


SRV = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
# the Android TV section, verbatim, with its collaborators stubbed
sec = SRV[SRV.index('_ATV_DOMAINS = ("androidtv_remote", "androidtv")'):SRV.index("def _homekit_expose(")]
sec2 = SRV[SRV.index("_ATV_LEARN = ("):SRV.index("def _atv_learn_loop():")] if "def _atv_learn_loop():" in SRV else SRV[SRV.index("_ATV_LEARN = ("):SRV.index("def _site_app_names(")]
learn = SRV[SRV.index("def _atv_learn_pass():"):SRV.index("\n\n\n", SRV.index("def _atv_learn_pass():"))]


class Client:
    def __init__(self):
        self.flows = []          # (entry_id, {pkg: name}) committed through the flow
        self.keep = None         # how many the fake driver keeps (None = all)
        self.refuse = False
        self.states = {}
        self.registry = [{"entity_id": "media_player.lounge_shield", "platform": "androidtv_remote", "config_entry_id": "E1"},
                         {"entity_id": "media_player.bed_shield", "platform": "androidtv_remote", "config_entry_id": "E2"}]

    def entity_registry(self):
        return self.registry

    def _req(self, method, path, body=None):
        if path.startswith("/api/states/"):
            eid = path.split("/api/states/")[1]
            return self.states.get(eid, {"attributes": {}})
        if path.endswith("/options/flow") and method == "POST":
            if self.refuse:
                return {}
            self._cur = {"entry": body["handler"], "apps": {}}
            return {"flow_id": "F", "step_id": "init", "data_schema": [{"name": "enable_ime", "default": True}]}
        if "/options/flow/F" in path and method == "POST":
            if body.get("apps") == "add_new":
                return {"step_id": "apps"}
            if "app_id" in body:
                self._cur["apps"][body["app_id"]] = body["app_name"]
                return {"step_id": "init"}
            apps = dict(self._cur["apps"])
            if self.keep is not None:
                apps = dict(list(apps.items())[:self.keep])
            self.flows.append((self._cur["entry"], apps))
            # the platform saves the entry's options
            ents = json.load(open(STORE))["data"]["entries"]
            for e in ents:
                if e["entry_id"] == self._cur["entry"]:
                    e.setdefault("options", {}).setdefault("apps", {}).update({k: {"app_name": v} for k, v in apps.items()})
            write_store(ents)
            if getattr(self, "nodata", False):      # 1063: the platform's reply as seen 29 Oct — no "data"
                return {"type": "create_entry", "flow_id": "f", "handler": self._cur["entry"]}
            return {"type": "create_entry", "data": {"apps": apps}}
        if method == "DELETE":
            return {}
        raise RuntimeError("unexpected " + path)


ns = {"json": json, "os": os, "re": __import__("re"), "_client": Client(), "print": lambda *a, **k: None}
exec("import re\n" + sec + "\n" + sec2 + "\n" + learn, ns, ns)  # noqa: S102
cl = ns["_client"]

# 1 · the entry's options are the list
write_store([{"entry_id": "E1", "domain": "androidtv_remote", "options": {"apps": {"com.netflix.ninja": {"app_name": "Netflix"}}}},
             {"entry_id": "E2", "domain": "androidtv_remote", "options": {}}])
check("_atv_apps_of reads the platform entry's options", ns["_atv_apps_of"]("E1"), {"com.netflix.ninja": "Netflix"})
check("  …an entry holding none, or no entry, answers {}", (ns["_atv_apps_of"]("E2"), ns["_atv_apps_of"]("nope")), ({}, {}))

# 2 · write_apps
res = ns["_atv_write_apps"]("media_player.bed_shield", [{"id": "com.plexapp.android", "name": "Plex"}])
check("a save goes through the platform's options flow and is confirmed from what it committed",
      (res.get("ok"), cl.flows[-1]), (True, ("E2", {"com.plexapp.android": "Plex"})))
check("  …and the entry now holds it — ProOS wrote nothing of its own", (ns["_atv_apps_of"]("E2"), os.path.exists(os.path.join(TD, "atv_apps.json"))), ({"com.plexapp.android": "Plex"}, False))
cl.keep = 1
res = ns["_atv_write_apps"]("media_player.bed_shield", [{"id": "a.b", "name": "A"}, {"id": "c.d", "name": "C"}])
check("  …when the integration keeps fewer than asked the answer is not ok and says so", (res.get("ok"), res.get("driver"), "kept 1 of 2" in str(res.get("error"))), (False, "partial", True))
cl.keep = None
cl.refuse = True
res = ns["_atv_write_apps"]("media_player.bed_shield", [{"id": "a.b", "name": "A"}])
check("  …when it refuses, not ok — nothing stored to make up for it", (res.get("ok"), res.get("driver")), (False, "failed"))
cl.refuse = False

# 3 · the learn pass
cl.flows.clear()
cl.states["media_player.lounge_shield"] = {"state": "playing", "attributes": {"app_id": "com.disney.disneyplus", "app_name": "Disney+"}}
cl.states["media_player.bed_shield"] = {"state": "playing", "attributes": {"app_id": "com.plexapp.android", "app_name": "Plex"}}
ns["_ATV_PUSH"].clear()
ns["_atv_learn_pass"]()
check("an app seen running that the entry lacks is taught to the entry — once, through the flow",
      cl.flows, [("E1", {"com.disney.disneyplus": "Disney+"})])
check("  …an app the entry already holds is left alone (nothing pushed back)", ns["_atv_apps_of"]("E2"), {"com.plexapp.android": "Plex", "a.b": "A"})
cl.flows.clear()
ns["_atv_learn_pass"]()
check("  …and the next pass teaches nothing new", cl.flows, [])
cl.states["media_player.lounge_shield"]["attributes"] = {"app_id": "com.android.tvlauncher", "app_name": "Home"}
ns["_atv_learn_pass"]()
check("  …a launcher / system surface is never an app", cl.flows, [])
cl.refuse = True
cl.states["media_player.lounge_shield"]["attributes"] = {"app_id": "au.com.stan.and.tv", "app_name": "Stan"}
ns["_atv_learn_pass"]()
check("  …a driver that refuses is noted once and not hammered", ns["_ATV_PUSH"].get("E1"), False)
cl.refuse = False

# 4 · copy
cl.flows.clear()
res = ns["_atv_copy_apps"]("media_player.lounge_shield", ["media_player.bed_shield"])
check("copy pushes the SOURCE entry's own options to the target through the flow",
      (res.get("ok"), cl.flows[-1][0], sorted(cl.flows[-1][1])), (True, "E2", ["com.disney.disneyplus", "com.netflix.ninja"]))

# 5 · pins
S = bare(SRV)
check("no ledger, no seed, no master list of ProOS's own",
      [k for k in ("_atv_ledger", "_atv_seed", "_ATV_LEDGER", "_ATV_SEED", "atv_seed.json") if k in S], [])
Z = open(os.path.join(ROOT, "zipfiles.txt")).read()
check("  …the seed file is out of the release", ("atv_seed.json" in Z, os.path.exists(os.path.join(ROOT, "proos", "atv_seed.json"))), (False, False))
AP = bare(open(os.path.join(ROOT, "proos", "appctl.py"), encoding="utf-8").read())
check("  …appctl's hardcoded Android app list is gone", "ANDROID_APPS = [" in AP, False)
check("  …the learn pass reads the entry, never a store", ("_atv_apps_of(entry_id)" in learn, "ledger" in bare(learn)), (True, False))

# 3b · REGISTER 1063 (29 Oct): the platform's create_entry reply carries no "data" — a save must be confirmed by reading
#      the entry back, never reported as "kept 0" (Learn from Device said "wouldn't hold it" ten times for saved apps)
write_store([{"entry_id": "E2", "domain": "androidtv_remote", "options": {}}])
cl.nodata = True
res = ns["_atv_write_apps"]("media_player.bed_shield", [{"id": "au.com.tenplay", "name": "10"}])
check("1063: a save the platform replies to with no data is confirmed from the entry — ok, not 'kept 0 of 1'",
      (res.get("ok"), "kept 0" in str(res.get("error") or ""), ns["_atv_apps_of"]("E2")), (True, False, {"au.com.tenplay": "10"}))
cl.keep = 0
res = ns["_atv_write_apps"]("media_player.bed_shield", [{"id": "tv.twitch.android.app", "name": "Twitch"}])
check("1063: …and one the entry really didn't keep is still reported as not kept", (res.get("ok"), res.get("driver")), (False, "partial"))
cl.keep = None
cl.nodata = False

# 4 · REGISTER 1060 (Dave 29 Oct 07:24 "Also adds as app ?/") — the box's own Cast receiver is never an app (DRIVEN)
check("1060: the Cast receiver (mediashell) is a system surface, like the launcher",
      [bool(ns["_ATV_SKIP"].search(p)) for p in ("com.google.android.apps.mediashell", "com.google.android.tvlauncher", "com.netflix.ninja", "com.google.android.youtube.tv")],
      [True, True, False, False])
write_store([{"entry_id": "E3", "domain": "androidtv_remote", "options": {"apps": {"com.google.android.apps.mediashell": {"app_name": "Mediashell"},
                                                                                     "com.netflix.ninja": {"app_name": "Netflix"}}}}])
_real_entry_for = ns["_atv_entry_for"]
ns["_atv_entry_for"] = lambda e: ("E3", {})
check("1060: one learned before the fix is not offered as an app — the platform's entry is left as it is",
      (ns["_atv_held"]("media_player.fr_shield"), ns["_atv_apps_of"]("E3").get("com.google.android.apps.mediashell")),
      ({"com.netflix.ninja": "Netflix"}, "Mediashell"))
ns["_atv_entry_for"] = _real_entry_for
check("1060: the learn pass and Learn from Device both ask the same skip list", ("_ATV_SKIP.search(pkg)" in learn, "_ATV_SKIP.search(pkg)" in SRV[SRV.index("def _atv_learn_now("):SRV.index("def _atv_learn_now(") + 1500]), (True, True))

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
