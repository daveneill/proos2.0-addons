"""
Channel lists — run: python3 tests/channel_lists_bench.py

Register 1049 (Dave 28 Oct 14:43 "Never assume if not confirmed … channel logos and number editor … free-to-air, Foxtel
and Fetch TV … built in Pro"; mockup approved 14:57 "yes build"). Stage 1: Core keeps the lists.

DRIVEN: the real proos/channels.py against a temp data folder — a starting list arrives with EVERY row to check; nothing
unconfirmed reaches a dashboard; Confirm is refused without a send; a new number clears a confirmation; one list per TV;
a list taken away is kept; the send is the Samsung driver's own channel command. The last block is a WIRING pin on
server.py (source check, named as such).
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
DATA = tempfile.mkdtemp()
os.environ["PROOS_DATA_DIR"] = DATA
from proos import channels                                # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


BR, FR, LR = "media_player.bedroom_tv", "media_player.family_room_tv", "media_player.living_room_tv"

# 1. ProOS's starting lists ship with Core; Melbourne free-to-air only, no Foxtel/Fetch claimed
opts = channels.start_options()
check("a Melbourne free-to-air starting list ships", any(o["service"] == "fta" and o["region"] == "Melbourne" and o["count"] >= 20 for o in opts))
check("no Foxtel or Fetch starting list is claimed yet", not any(o["service"] in ("foxtel", "fetch") for o in opts))
check("every starting row has a number of digits and a name",
      all(channels._num(r["number"]) and r["name"] for r in channels.starts()["fta"]["Melbourne"]))

# 2. a list from the starting list: every row to check, nothing for a dashboard yet
r = channels.create("fta", "Melbourne", used_by=[BR, FR], start="proos", by="Dave")
check("a list starts from ProOS's Melbourne list", r.get("ok") and r["list"]["count"] >= 20)
lid = r["list"]["id"]
lst = channels.get(lid)
check("EVERY starting row is to check", lst["to_check"] == lst["count"] and lst["confirmed"] == 0)
check("a dashboard gets nothing unconfirmed", channels.confirmed(lid) == [])
check("the list is named for the service and region", lst["name"] == "Free-to-air · Melbourne")
check("channels come back in number order", [c["number"] for c in lst["channels"]][:3] == ["2", "3", "7"])
check("which TVs use it is kept", channels.list_for_device(BR) == lid and channels.list_for_device(LR) is None)

# 3. Confirm needs a send first; then it records who, when and on which TV
nine = next(c for c in lst["channels"] if c["number"] == "9")
check("Confirm without a send is refused", "error" in channels.confirm(lid, nine["id"], "Dave", BR, sent=False))
ok = channels.confirm(lid, nine["id"], "Dave", BR, sent=True)
check("Confirm after a send records who, when, which TV and the number",
      ok.get("ok") and ok["channel"]["confirmed"]["by"] == "Dave" and ok["channel"]["confirmed"]["on"] == BR
      and ok["channel"]["confirmed"]["number"] == "9" and ok["channel"]["confirmed"]["at"] > 0)
check("only the confirmed channel reaches a dashboard", [c["number"] for c in channels.confirmed(lid)] == ["9"])

# 4. a new number clears the confirmation; a name change does not
channels.update_channel(lid, nine["id"], {"name": "Nine Melbourne", "aka": "Nine, Channel Nine"})
c9 = next(c for c in channels.get(lid)["channels"] if c["id"] == nine["id"])
check("a new name keeps the confirmation (the TV was given the same number)", c9["confirmed"] and c9["name"] == "Nine Melbourne")
check("other names for voice are kept as a list", c9["aka"] == ["Nine", "Channel Nine"])
channels.update_channel(lid, nine["id"], {"number": "90"})
c9 = next(c for c in channels.get(lid)["channels"] if c["id"] == nine["id"])
check("a new NUMBER clears the confirmation (the check was of a different number)", c9["number"] == "90" and c9["confirmed"] is None)
check("a number already in the list is refused", "error" in channels.update_channel(lid, nine["id"], {"number": "7"}))
check("a number that isn't digits is refused", "error" in channels.update_channel(lid, nine["id"], {"number": "9a"}))

# 5. hidden channels: kept for voice, never a dashboard tile
seven = next(c for c in channels.get(lid)["channels"] if c["number"] == "7")
channels.confirm(lid, seven["id"], "Dave", BR, sent=True)
channels.update_channel(lid, seven["id"], {"shown": False})
check("a hidden channel is not a dashboard tile", "7" not in [c["number"] for c in channels.confirmed(lid)])
check("but voice can still use it", "7" in [c["number"] for c in channels.confirmed(lid, shown_only=False)])

# 6. add / remove; one list per TV; Foxtel starts empty
check("a channel is added", channels.add_channel(lid, {"number": "44", "name": "Test Channel", "type": "News"}).get("ok"))
check("a doubled number is refused on add", "error" in channels.add_channel(lid, {"number": "44", "name": "Again"}))
added = next(c for c in channels.get(lid)["channels"] if c["number"] == "44")
check("an added channel starts unconfirmed", added["confirmed"] is None and added["type"] == "News")
check("a channel is removed", channels.remove_channel(lid, added["id"])["removed"] == 1)
check("a TV already on a list can't be put on a second one", "error" in channels.create("other", used_by=[BR]))
fx = channels.create("foxtel", used_by=[LR], start="empty")
check("a Foxtel list starts empty", fx.get("ok") and fx["list"]["count"] == 0)
check("asking ProOS for a Foxtel starting list says there isn't one", "error" in channels.create("foxtel", start="proos"))
check("an unknown service is refused", "error" in channels.create("cable"))

# 7. a list taken away is kept, never thrown away
check("a list is taken away", channels.remove_list(fx["list"]["id"]).get("ok"))
raw = json.load(open(os.path.join(DATA, "channel_lists.json")))
check("…and kept under removed", any(x["id"] == fx["list"]["id"] for x in raw.get("removed", [])))
# REGISTER 1097 (Dave 30 Oct 18:31: "Delete this list and Undo"): a deleted list comes back exactly as it was
check("Undo brings a deleted list back", channels.undo_remove(fx["list"]["id"]).get("ok"))
raw = json.load(open(os.path.join(DATA, "channel_lists.json")))
check("…back among the lists, under its own id, with no deleted stamp", fx["list"]["id"] in raw["lists"]
      and "removed_at" not in raw["lists"][fx["list"]["id"]])
check("…and no longer under removed", not any(x["id"] == fx["list"]["id"] for x in raw.get("removed", [])))
check("Undo of a list that was never deleted says so", "error" in channels.undo_remove("nope"))
channels.remove_list(fx["list"]["id"])   # deleted again: the steps below need its TV free, as before 1097
check("the store is channel_lists.json — the older channels.json name is never touched", not os.path.exists(os.path.join(DATA, "channels.json")))

# 8. the send: the integration's OWN channel command, and nothing for a device it can't drive
call, err = channels.send_command(BR, "9", "samsungtv_smart")
check("Samsung: play_media channel 9@TV (the driver selects the tuner, then the number)",
      err is None and call == ("media_player", "play_media", {"entity_id": BR, "media_content_type": "channel", "media_content_id": "9@TV"}))
check("a device ProOS can't send a number to says so", channels.send_command("media_player.x", "9", "androidtv_remote")[1])
check("a bad number is never sent", channels.send_command(BR, "nine", "samsungtv_smart")[1])

# 8b. register 1051 — the room's favourite channels (DRIVEN)
L2 = channels.create("fta", "Melbourne", used_by=[LR], start="proos")["list"]["id"]
lst2 = channels.get(L2)
two = next(c for c in lst2["channels"] if c["number"] == "2")
sbs = next(c for c in lst2["channels"] if c["number"] == "3")
check("1051: an unconfirmed channel can't be a favourite", "error" in channels.add_fav("living_room", L2, two["id"], LR))
channels.confirm(L2, two["id"], "Dave", LR, sent=True); channels.confirm(L2, sbs["id"], "Dave", LR, sent=True)
check("1051: a TV that doesn't use the list can't have it", "error" in channels.add_fav("living_room", L2, two["id"], BR))
check("1051: a confirmed channel becomes a favourite", channels.add_fav("living_room", L2, two["id"], LR).get("ok"))
channels.add_fav("living_room", L2, sbs["id"], LR)
check("1051: adding the same one twice keeps one", channels.add_fav("living_room", L2, two["id"], LR)["count"] == 2)
check("1051: the room's order is kept", [f["number"] for f in channels.favourites("living_room")] == ["2", "3"])
channels.move_fav("living_room", L2, sbs["id"], LR, -1)
check("1051: a favourite moves one place", [f["number"] for f in channels.favourites("living_room")] == ["3", "2"])
channels.update_channel(L2, two["id"], {"number": "29"})
check("1051: a favourite whose number changed (back to To Check) leaves the dashboards",
      [f["number"] for f in channels.favourites("living_room")] == ["3"])
check("1051: …and Pro still sees it, marked unconfirmed",
      [(f["number"], f["confirmed"]) for f in channels.favourites("living_room", for_dashboard=False)] == [("3", True), ("29", False)])
channels.update_channel(L2, sbs["id"], {"shown": False})
check("1051: a hidden channel leaves the dashboards", channels.favourites("living_room") == [])
check("1051: a removed favourite is gone", channels.remove_fav("living_room", L2, sbs["id"], LR)["removed"] == 1)
check("1051: favourites are not in the room's App Shortcuts (apps only there)",
      not os.path.exists(os.path.join(DATA, "shortcuts.json")))

# 9. WIRING pin (source check): routes, tech-only changes, confirm needs ProOS's own record of the send, never "on"
src = open(os.path.join(os.path.dirname(__file__), "..", "server.py"), encoding="utf-8").read()
seg = src[src.index("# ── REGISTER 1049: CHANNEL LISTS (change)"):]
seg = seg[:seg.index('return self._send(400, {"error": "unknown channel action"})')]
check("wiring: changes need the installer or owner", 'return self._send(403, {"error": "tech access required"})' in seg)
check("wiring: Confirm is passed ProOS's own record of the send", "sent=key in _CH_SENT" in seg)
check("wiring: the send is recorded only after the TV took the command", seg.index("_CH_SENT[key] = time.time()") > seg.index("_client.call_service("))
_reply = [l for l in seg.split("_CH_SENT[key] = time.time()")[1].splitlines() if "return self._send(200" in l][0]
check("wiring: the answer says Sent, never on", '"sent": c["number"]' in _reply and '"on":' not in _reply and '"playing"' not in _reply)
check("wiring: a dashboard can ask for confirmed channels only", "_channels.confirmed(parts[1])" in src)

fseg = src[src.index("REGISTER 1051: A ROOM'S FAVOURITE CHANNELS (change)"):]
fseg = fseg[:fseg.index("# ── REGISTER 1049: CHANNEL LISTS (change)")]
check("wiring 1051: favourites are changed by the installer or owner only", 'tech access required' in fseg)
check("wiring 1051: a change pings every dashboard (and Pro's live bus)", '_dash_ping("channels", area)' in fseg
      and 'str(kind) in ("appfavs", "channels")' in src)
check("wiring 1051: dashboards get only confirmed, shown favourites", "for_dashboard=not allq" in src)

hseg = src[src.index("REGISTER 1053: THE LIVE TV PAGE SENDS A CHANNEL"):]
hseg = hseg[:hseg.index("REGISTER 1051: A ROOM'S FAVOURITE CHANNELS (change)")]
check("wiring 1053: the TV page's send needs a signed-in person, not the installer", "if not self._user:" in hseg and "tech access required" not in hseg)
check("wiring 1053: a chosen channel must be CONFIRMED in the TV's own list", "_channels.confirmed(lid, shown_only=False)" in hseg and "_channels.list_for_device(dev)" in hseg)
check("wiring 1053: a typed number goes through the same digits-only send", "_channels.send_command(dev, number" in hseg)
check("wiring 1053: the answer says Sent", '"sent": number' in hseg and '"on":' not in hseg)

iseg = src[src.index("REGISTER 1057 (ruling 2, Dave 28 Oct 14:17)"):]
iseg = iseg[:iseg.index("REGISTER 1051: the room's favourite channels.")]
check("wiring 1057: the inputs come from the room's commissioned record only", "project._resolve_rec(proj, parts[1])" in iseg and '"committed": bool(rec.get("committed"))' in iseg)
check("wiring 1057: the route only reads (no save, no platform call)", "project.save(" not in iseg and "call_service" not in iseg)

# 9. REGISTER 1098 — a channel wears the logo uploaded for its NAME (Dave 30 Oct 19:06: "will those be shown in the app tiles
# area in tech tools as otherwise where are they stored as a default job starts with no lists"). DRIVEN: Core's own
# appart store holds channel_<name>; a channel finds it by its name or an Also Called name, in any list.
from proos import appart                                     # noqa: E402
PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==" * 3
check("a channel logo is kept in the tile library as channel_<name>", appart.save_upload("channel_nine", PNG).get("slug") == "channel_nine")
fresh = channels.create("other", "", "New Job", used_by=[], start="empty")["list"]["id"]
channels.add_channel(fresh, {"number": "9", "name": "Nine", "type": "General", "shown": True})
channels.add_channel(fresh, {"number": "90", "name": "Channel Nine HD", "aka": "Nine", "type": "General", "shown": True})
channels.add_channel(fresh, {"number": "7", "name": "Seven", "type": "General", "shown": True})
by = {c["name"]: c for c in channels.get(fresh)["channels"]}
check("a NEW list's channel called Nine wears it at once (the logo belongs to the name, not to a list)", by["Nine"].get("logo_tile") == "channel_nine")
check("…a channel whose Also Called is Nine wears it too", by["Channel Nine HD"].get("logo_tile") == "channel_nine")
check("…a channel with no logo has none (its number and name stay)", not by["Seven"].get("logo_tile"))
check("the logo is listed with every other tile (Tech Tools › App Tiles)", any(x["slug"] == "channel_nine" for x in appart.list_tiles()["tiles"]))
appart.delete_tile("channel_nine")
check("removing the logo takes it off the channel", not {c["name"]: c for c in channels.get(fresh)["channels"]}["Nine"].get("logo_tile"))
fsrc = open(os.path.join(os.path.dirname(__file__), "..", "proos", "channels.py")).read()
check("wiring 1098: a room's favourite channels carry the logo too", '"logo_tile": _logo_tile(c)' in fsrc)

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
