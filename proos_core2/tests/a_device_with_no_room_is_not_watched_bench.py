"""REGISTER 1997 — A DEVICE WITH NO ROOM IS NOT WATCHED (Dave 17 Dec 2026 18:52, IMG_4495: "why is it confirming Cleo Cam when it's
not in a room I have removed it and it keeps giving the issues"; 18:29 "taken out of a room or integration removed … forgotten and
not monitored"; 18:31 "it's how the platform supports it").
READ ON THE BOX: Pro's hero read "Restoring Cleo Cam…" — the watcher watched every device, roomed or not ("Unassigned").
THE PLATFORM (its docs, checked 17 Dec): its Home dashboard shows only what is in an area; unassigned devices are not flagged.
DRIVEN: watcher.discover_watches with the registries stubbed."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import netmap as _nm  # noqa: E402
from proos import watcher as W  # noqa: E402
fails = 0
def check(name, got, want):
    global fails
    ok = got == want
    if not ok: fails += 1
    print(("  ok    " if ok else "  FAIL  ") + name + ("" if ok else "  got %r want %r" % (got, want)))
entries = [{"entry_id": "p", "domain": "unifiprotect", "data": {}}]
devices = [{"id": "cleo", "name": "Cleo Cam", "area_id": None},
           {"id": "door", "name": "Main Door - Entry", "area_id": "home"},
           {"id": "gone", "name": "Old Cam", "area_id": "deleted_room"}]
ents = [{"entity_id": "camera.cleo", "device_id": "cleo", "platform": "unifiprotect", "config_entry_id": "p"},
        {"entity_id": "camera.door", "device_id": "door", "platform": "unifiprotect", "config_entry_id": "p"},
        {"entity_id": "camera.old", "device_id": "gone", "platform": "unifiprotect", "config_entry_id": "p"}]
_nm.load_registries = lambda *a, **k: (entries, devices, ents)
_nm.load_areas = lambda *a, **k: {"home": "Home"}
got = sorted(w["entity"] for w in W.discover_watches(storage_dir="/nonexistent", client=None))
check("only the device in a room is watched", got, ["camera.door"])
check("nothing is ever filed as 'Unassigned'", any(w.get("area") == "Unassigned" for w in W.discover_watches(storage_dir="/x")), False)
print("\n%d failed" % fails); sys.exit(1 if fails else 0)
