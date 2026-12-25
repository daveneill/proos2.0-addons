"""
Favourites ARE the room's App Shortcuts — run: python3 tests/favourites_are_the_room_shortcuts_bench.py

Register 1045 (Dave, 28 Oct: "it needs to mirror dashboard and Pro … Pro was only able to give favourites before but
now dashboard can too"). One list per room. Behaviour first — the real store functions are called against a temp data
folder: the dashboard's favourites view is Pro's shortcuts in Pro's order; the old favourites file folds in once,
never duplicates, never silently drops one it cannot build, and is kept (renamed), never deleted.
The last block is a WIRING pin on server.py (source check, named as such): both routes read and write the one store,
and Pro's add / remove / reorder tell every dashboard.
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
DATA = tempfile.mkdtemp()
os.environ["PROOS_DATA_DIR"] = DATA
from proos import shortcuts, appfavs                    # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


ATV = "media_player.bedroom_bedroom_apple_tv"
SHIELD = "media_player.family_room_shield"
SAMS = "media_player.family_room_tv"

# 1. the view: Pro's shortcuts, in Pro's order, in the dashboard's shape
shortcuts.add("bedroom", shortcuts.make_shortcut("Netflix", ATV, "apple_tv"))
shortcuts.add("bedroom", shortcuts.make_shortcut("YouTube", ATV, "apple_tv"))
shortcuts.add("bedroom", shortcuts.make_shortcut("Kayo", ATV, "apple_tv"))
v = shortcuts.as_favourites("bedroom")
check("every Pro shortcut is a favourite", len(v) == 3)
check("in Pro's order", [f["app"] for f in v] == ["Netflix", "YouTube", "Kayo"])
check("the dashboard's shape {app, appid, device}", all(set(f) == {"app", "appid", "device"} for f in v))
check("the device is the shortcut's target", all(f["device"] == ATV for f in v))
check("an Apple TV launches by name, so no package id", all(f["appid"] is None for f in v))
shortcuts.reorder("bedroom", [s["app"] for s in reversed(shortcuts.room("bedroom"))])
check("a reorder in Pro reorders the dashboard", [f["app"] for f in shortcuts.as_favourites("bedroom")] == ["Kayo", "YouTube", "Netflix"])

shortcuts.add("family_room", shortcuts.make_shortcut("Netflix", SHIELD, "androidtv_remote"))
shortcuts.add("family_room", shortcuts.make_shortcut("Netflix", SAMS, "samsungtv_smart"))
fv = shortcuts.as_favourites("family_room")
check("a Shield favourite carries its package (picks the tile art)", any(f["device"] == SHIELD and f["appid"] == "com.netflix.ninja" for f in fv))
check("a Samsung favourite carries its app id", any(f["device"] == SAMS and f["appid"] == "3201907018807" for f in fv))
check("a room with no shortcuts has no favourites (the Apps tab then shows every app)", shortcuts.as_favourites("study") == [])

# 2. remove through the view's own lookup (by the name the dashboard sends)
sc = shortcuts.find("bedroom", "Kayo", ATV)
check("the dashboard's name finds Pro's shortcut", bool(sc))
shortcuts.remove("bedroom", sc["app"], ATV)
check("a dashboard remove takes it out of Pro's list", [f["app"] for f in shortcuts.as_favourites("bedroom")] == ["YouTube", "Netflix"])

# 3. the one-time fold of the old favourites file
old = {"bedroom": [{"app": "Netflix", "appid": None, "device": ATV},          # already a shortcut
                   {"app": "Stan", "appid": None, "device": ATV},             # new
                   {"app": "Ghost App", "appid": None, "device": ATV}],       # cannot be built
       "kitchen": [{"app": "Spotify"}]}                                        # no device — ignored
with open(os.path.join(DATA, os.path.basename(appfavs._STORE)), "w") as fh:
    json.dump(old, fh)
check("the old file is readable for the fold", appfavs.legacy() == old)


def build(area, f):
    if f["app"] == "Ghost App":
        return None, "Ghost App is not on this Apple TV"
    return shortcuts.make_shortcut(f["app"], f["device"], "apple_tv"), None


res = shortcuts.fold_legacy(appfavs.legacy(), build)
check("a favourite not yet in Pro's list is added", [a["app"] for a in res["added"]] == ["Stan"])
check("one already in Pro's list is not duplicated", sum(1 for s in shortcuts.room("bedroom") if s["name"] == "Netflix") == 1)
check("one that cannot be built is reported, not dropped silently", [f["app"] for f in res["failed"]] == ["Ghost App"])
check("the fold appends after Pro's own order", [f["app"] for f in shortcuts.as_favourites("bedroom")] == ["YouTube", "Netflix", "Stan"])
again = shortcuts.fold_legacy(appfavs.legacy(), build)
check("folding twice adds nothing (idempotent)", again["added"] == [] and len(shortcuts.room("bedroom")) == 3)
dst = appfavs.retire_legacy()
check("the old file is kept under another name, never deleted", dst.endswith("appfavs.folded.json") and os.path.exists(dst))
check("and nothing reads it twice", appfavs.legacy() == {})

# 4. WIRING pin (source check): server.py reads and writes the one store, and Pro's changes reach every dashboard
src = open(os.path.join(os.path.dirname(__file__), "..", "server.py"), encoding="utf-8").read()
check("wiring: GET appfavs returns the room's shortcuts", "_shortcuts.as_favourites(parts[1])" in src)
check("wiring: the old separate favourites store is no longer read or written by a route",
      "_appfavs.list_for(" not in src and "_appfavs.set_fav(" not in src)
check("wiring: a dashboard favourite is built the same way Pro builds one", src.count("_shortcut_from_device(") >= 3)
pro = src[src.index('if action == "reorder":'):]
pro = pro[:pro.index("return self._send(400 if res.get(\"error\") else 200, res)")]
check("wiring: Pro reorder, remove and add each tell every dashboard", pro.count('_dash_ping("appfavs", area)') == 3)

# 5. register 1046 — DRIVEN: the real _dash_ping, lifted out of server.py, with a stand-in bus and dashboard queue.
# A room's apps changing must reach Pro's live bus (Pro does not read the dashboards' queue), and nothing else must.
import ast, queue, threading, time as _time   # noqa: E401,E402
tree = ast.parse(src)
node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_dash_ping")
said = []
g = {"_dash_lock": threading.Lock(), "_dash_clients": {"panel": {"q": queue.Queue()}}, "time": _time,
     "_journal_mod": type("J", (), {"publish": staticmethod(lambda m: said.append(m))})}
exec(compile(ast.Module(body=[node], type_ignores=[]), "server.py", "exec"), g)
g["_dash_ping"]("appfavs", "bedroom")
check("1046: a room's apps changing still reaches every dashboard", g["_dash_clients"]["panel"]["q"].get_nowait() == ("appfavs", "bedroom"))
check("1046: and is said on Pro's live bus for that room", len(said) == 1 and said[0]["kind"] == "shortcuts" and said[0]["area"] == "bedroom")
said.clear(); g["_dash_ping"]("rooms", "")
check("1046: other dashboard pings are not said to Pro", said == [])
g["_journal_mod"] = None
g["_dash_ping"]("appfavs", "bedroom")
check("1046: with no live bus, the dashboards are still told (fail-open)", g["_dash_clients"]["panel"]["q"].qsize() == 2)

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
