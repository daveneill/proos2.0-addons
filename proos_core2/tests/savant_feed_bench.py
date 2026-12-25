"""THE SAVANT FEED — Savant reads ProOS over one documented TCP port.
Run: python3 tests/savant_feed_bench.py [old_build_root]

28 Sep 2026, register 629 (Savant Bridge 2, build 1). Dave's ruling: the
Savant integration is written from Savant's own Component Profile Developer's
Guide, not reverse engineering — and the guide's IP device model is that the
host CONNECTS OUT to the device and parses lines it sends. So Core IS the
device: nothing runs on the Savant host. This drives the real module with a
fake Savant (a plain socket), and the real ActivityPublisher._publish with a
fake platform, and checks:

 1. a connecting Savant gets HELLO then the SNAPSHOT of every known room
 2. a verdict CHANGE reaches a connected Savant as one ACT line; the same
    verdict again sends nothing (publish-on-change, like the sensors)
 3. PING is answered PONG; any other inbound line is ignored, never acted on
 4. a second Savant gets its own snapshot; a dropped Savant is forgotten and
    the next publish still reaches the others
 5. a room that disappears is retracted (ACT|slug|) and leaves the snapshot
 6. the ActivityPublisher mirrors sensor.proos_activity_* to the feed on the
    same change rule, and the mirror never blocks the platform publish
 7. the add-on declares the port; the switch lives in Core's OWN store
    (Pro's page), never an add-on option; the module ships in the zip; the
    old build had none of it
 8. (register 630) DSP lines ride the verdict sweep's display reading and are
    never invented; SAV|zone|key|value inbound is kept per zone and mirrored
    as sensor.proos_savant_<zone_slug> — Savant's words, labelled Savant's;
    status() reports plain facts for Pro's page
"""
from __future__ import annotations

import os
import socket
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
os.environ["PROOS_DATA_DIR"] = "/tmp/proos_savantfeed_bench"
os.makedirs(os.environ["PROOS_DATA_DIR"], exist_ok=True)
try:
    os.remove(os.path.join(os.environ["PROOS_DATA_DIR"], "savant.json"))   # a fresh box
except FileNotFoundError:
    pass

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


from proos import savantfeed  # noqa: E402

feed = savantfeed.SavantFeed(port=0, version="1.0.795-bench", bind="127.0.0.1").start()
PORT = feed.bound_port
check("the feed listens on the port it was given (0 → an ephemeral one)", PORT > 0)


def savant():
    s = socket.create_connection(("127.0.0.1", PORT), timeout=3)
    s.settimeout(2)
    return s


def lines(s, n, timeout=2.0):
    """Read n LF-terminated lines (or until timeout)."""
    s.settimeout(timeout)
    buf = b""
    out = []
    try:
        while len(out) < n:
            d = s.recv(4096)
            if not d:
                break
            buf += d
            while b"\n" in buf and len(out) < n:
                l, buf = buf.split(b"\n", 1)
                out.append(l.decode())
    except socket.timeout:
        pass
    return out


# ── 1 · HELLO + snapshot ──────────────────────────────────────────────────
feed.publish("living_room", "watch_apple_tv")
feed.publish("kitchen", "on")
a = savant()
got = lines(a, 3)
check("HELLO first, naming the product and the Core version",
      got[:1], ["HELLO|proos|1.0.795-bench"])
check("…then the snapshot, one ACT per known room, in a stable order",
      got[1:], ["ACT|kitchen|on", "ACT|living_room|watch_apple_tv"])

# ── 2 · change → one line; same → nothing ─────────────────────────────────
check("a changed verdict is sent", feed.publish("living_room", "off"), True)
check("…as one ACT line", lines(a, 1), ["ACT|living_room|off"])
check("the same verdict again sends nothing (publish-on-change)",
      feed.publish("living_room", "off"), False)
check("…and the wire is quiet", lines(a, 1, 0.5), [])

# ── 3 · PING/PONG, one-way ────────────────────────────────────────────────
a.sendall(b"PING\n")
check("PING is answered PONG", lines(a, 1), ["PONG"])
a.sendall(b"sock{\"type\":\"call_service\"}\nSET|kitchen|off\n")
time.sleep(0.3)
check("anything else inbound is ignored and counted, never acted on",
      (feed.ignored, feed.snapshot().get("kitchen")), (2, "on"))
check("…and the wire stays quiet", lines(a, 1, 0.5), [])

# ── 4 · second client; a dropped client ───────────────────────────────────
b = savant()
check("a second Savant gets its own HELLO + snapshot",
      lines(b, 3), ["HELLO|proos|1.0.795-bench", "ACT|kitchen|on", "ACT|living_room|off"])
check("two clients are counted", feed.clients, 2)
a.close()
time.sleep(0.3)
feed.publish("kitchen", "playing")
check("after one drops, the next change still reaches the other",
      lines(b, 1), ["ACT|kitchen|playing"])
time.sleep(0.3)
check("…and the dropped one is forgotten", feed.clients, 1)

# ── 5 · a room that disappears ────────────────────────────────────────────
feed.forget("kitchen")
check("a deleted room is retracted as an empty verdict", lines(b, 1), ["ACT|kitchen|"])
check("…and leaves the snapshot", "kitchen" in feed.snapshot(), False)
c = savant()
check("a Savant connecting now never hears of it",
      lines(c, 3, 1.0), ["HELLO|proos|1.0.795-bench", "ACT|living_room|off"])

# ── 8a · the display line ────────────────────────────────────────────────
check("a display the sweep read as playing is DSP on", feed.publish_display("living_room", "playing"), True)
check("…as one line to every Savant", lines(b, 1), ["DSP|living_room|on"])
check("standby is off", feed.publish_display("living_room", "standby"), True)
check("…sent", lines(b, 1), ["DSP|living_room|off"])
# re-pinned 1080: a display that STOPS reporting retracts its last value (empty) — leaving "on" standing would be the
# stale claim; no display at all (None) still publishes nothing.
check("no display (None) publishes NOTHING — ProOS never invents", feed.publish_display("living_room", None), False)
check("a display that stops reporting retracts the old value (empty), never leaves it standing",
      (feed.publish_display("living_room", "unavailable"), lines(b, 1)), (True, ["DSP|living_room|"]))
feed.publish_display("living_room", "off"); lines(b, 1)
d = savant()
check("a new Savant's snapshot carries ACT and DSP per room, room-ordered",
      lines(d, 4, 1.0), ["HELLO|proos|1.0.795-bench", "ACT|living_room|off", "DSP|living_room|off"])
d.close()

# ── 8b · Savant -> ProOS ──────────────────────────────────────────────────
heard = []
feed.on_savant = lambda z, k, v: heard.append((z, k, v))
b.sendall(b"SAV|Living Room|service|SVC_AV_TV\nSAV|Living Room|power|on\nSAV||service|x\n")
time.sleep(0.4)
check("a zone report reaches the mirror callback, verbatim",
      heard, [("Living Room", "service", "SVC_AV_TV"), ("Living Room", "power", "on")])
check("…and is kept per zone", {k: v for k, v in feed.zones.get("Living Room", {}).items() if k != "_at"},
      {"service": "SVC_AV_TV", "power": "on"})
check("a malformed report is ignored and counted", feed.ignored, 3)
st = feed.status()
check("status() reports plain facts for Pro's page",
      (st["listening"], st["connected"], st["clients"] >= 1, st["rooms"]["living_room"], "Living Room" in st["zones"], st["last_ping"] is not None),
      (True, True, True, {"act": "off", "dsp": "off"}, True, True))

# ── 6 · the ActivityPublisher mirrors on the same rule ────────────────────
from proos import ctlbridge  # noqa: E402

posted = []


class _Client:
    def _req(self, method, path, body=None):
        posted.append((method, path, (body or {}).get("state")))
        if getattr(self, "boom", False):
            raise RuntimeError("platform down")
        return {}


pub = ctlbridge.ActivityPublisher(_Client(), None, lambda: None)
check("a publisher starts with no feed (no Savant in the home)", pub.feed, None)
pub._publish("sensor.proos_activity_study", "watch_tv", {"area": "Study"})
pub.feed = feed
pub._publish("sensor.proos_activity_study", "watch_tv", {"area": "Study"})
check("the same verdict again is not re-mirrored (publish-on-change)",
      lines(b, 1, 0.5), [])
pub._publish("sensor.proos_activity_study", "off", {"area": "Study"})
check("a changed room verdict is mirrored to the feed",
      lines(b, 1), ["ACT|study|off"])
check("…and still published to the platform", posted[-1], ("POST", "/api/states/sensor.proos_activity_study", "off"))
pub._publish("sensor.proos_home_summary", "ok", {})
check("a non-room sensor is not mirrored", lines(b, 1, 0.5), [])
pub.client.boom = True
pub._publish("sensor.proos_activity_study", "watch_shield", {"area": "Study"})
check("a platform publish failure never stops the mirror", lines(b, 1), ["ACT|study|watch_shield"])
pub.client.boom = False
# ── 9 · register 633: switching the feed on primes it with every settled room
pub2 = ctlbridge.ActivityPublisher(_Client(), None, lambda: None)
pub2._publish("sensor.proos_activity_garage", "off", {"area": "Garage"})
pub2._publish("sensor.proos_activity_kitchen", "playing", {"area": "Kitchen"})
pub2._publish("sensor.proos_home_summary", "ok", {})
late = savantfeed.SavantFeed(port=0, version="x", bind="127.0.0.1").start()
check("attaching the feed to a running publisher primes it with every room verdict already settled",
      (pub2.attach_feed(late), late.snapshot()), (2, {"garage": "off", "kitchen": "playing"}))
srv2 = open(os.path.join(ROOT, "server.py")).read()
check("…and the server attaches it that way, not by assignment", "attach_feed(f)" in srv2 and "_ctlbridge.feed = f" not in srv2)
late.stop()

# ── 10 · register 635: a mapped Savant service FIRES the ProOS activity ──
cfg0 = savantfeed.load_config()
check("the store carries a zones map, empty until Pro maps something", cfg0.get("zones"), {})
savantfeed.save_zone_map("Living Room", area="living_room")
savantfeed.save_zone_map("Living Room", value="SVC_AV_APPLEREMOTEMEDIASERVER", target="script.proos_living_room_watch_apple_tv")
savantfeed.save_zone_map("Living Room", value="SVC_AV_TV", target="script.proos_living_room_watch_tv")
savantfeed.save_zone_map("Living Room", value="SVC_AV_TV", target="")     # un-map
cfg1 = savantfeed.load_config()
check("Pro's picker is kept: the zone's ProOS room and each service's activity; an empty target un-maps",
      cfg1["zones"], {"Living Room": {"area": "living_room", "services": {"SVC_AV_APPLEREMOTEMEDIASERVER": "script.proos_living_room_watch_apple_tv"}}})
check("a mapped value resolves to (room, script)",
      savantfeed.mapped_target(cfg1, "Living Room", "SVC_AV_APPLEREMOTEMEDIASERVER"), ("living_room", "script.proos_living_room_watch_apple_tv"))
check("…an unmapped value, or an unmapped zone, resolves to nothing — never a guess",
      (savantfeed.mapped_target(cfg1, "Living Room", "SVC_AV_TV"), savantfeed.mapped_target(cfg1, "Kitchen", "SVC_AV_TV")), (None, None))
check("the switch survives the mapping and the mapping survives the switch",
      (savantfeed.save_config(True)["zones"] == cfg1["zones"], savantfeed.load_config()["enabled"]), (True, True))
savantfeed.save_config(False)
srv3 = open(os.path.join(ROOT, "server.py")).read()
fire = srv3[srv3.index("def _savant_fire("):srv3.index("def _savant_profile_path(")]
check("the server fires a mapped report through the SAME plan the dashboard runs (room_fire_plan / fire_plan)",
      "room_fire_plan(" in fire and ".fire_plan(target)" in fire and "call_service(" in fire)
check("…and not when the room is already in that activity (the loop settles)",
      'cur == key' in fire and '"off"' in fire)
check("…the mirror sensor is written first, always", srv3.index("mirror_savant(zone, key, value)") < srv3.index("mapped_target("))
check("Pro's map door exists and is installer-only", '["savant", "map"]' in srv3 and '"savant/",' in srv3)
pub.mirror_savant("Living Room", "service", "SVC_AV_TV")
check("a Savant zone report is mirrored as its own labelled sensor",
      posted[-1], ("POST", "/api/states/sensor.proos_savant_living_room", "SVC_AV_TV"))
pub.mirror_savant("Living Room", "volume", "23")
check("…a non-state key keeps the state and rides as an attribute",
      (posted[-1][2], pub._lastattrs["sensor.proos_savant_living_room"].get("volume"), pub._lastattrs["sensor.proos_savant_living_room"].get("source")),
      ("SVC_AV_TV", "23", "savant"))

# ── 7 · the add-on declares it; the old build had none of it ──────────────
cfg = open(os.path.join(ROOT, "config.yaml")).read()
check("the port is declared to the Supervisor", '"25804/tcp": 25804' in cfg)
check("NO add-on option: the switch is Pro's, in Core's own store (Dave, 28 Sep)",
      "savant_feed" not in cfg)
check("the store is off until Pro switches it on", savantfeed.load_config()["enabled"], False)
check("…and remembers Pro's switch", (savantfeed.save_config(True)["enabled"], savantfeed.load_config()["enabled"]), (True, True))
savantfeed.save_config(False)
srv = open(os.path.join(ROOT, "server.py")).read()
check("the server opens the feed from the store, and Pro's endpoints exist",
      all(x in srv for x in ('load_config().get("enabled")', '["savant", "status"]', '["savant", "config"]', '["savant", "profile"]', '"savant/",')))
check("the module ships in the zip", "proos/savantfeed.py" in open(os.path.join(ROOT, "zipfiles.txt")).read())

# RE-PINNED 28 Sep 2026 (register 630): the birth check "the old build had no
# Savant feed" could only be true once (it failed on 794, passed against it,
# and was wrong the moment 795 became the previous release). The durable
# regression is the PORT: a dealer's placed profile points at tcp/25804
# forever, so once a build declares it, no later build may move it.
OLD = sys.argv[1] if len(sys.argv) > 1 else ""
if OLD and os.path.isdir(OLD):
    old_cfg = open(os.path.join(OLD, "config.yaml")).read()
    if "25804/tcp" in old_cfg:
        check("the Savant port never moves between builds (a placed profile points at it)",
              '"25804/tcp": 25804' in old_cfg and savantfeed.PORT == 25804)
    else:
        check("the previous build had no Savant port; this one declares 25804",
              '"25804/tcp": 25804' in cfg and savantfeed.PORT == 25804)
else:
    print("SKIPPED  old-build comparison (no root given)")

feed.stop()
print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
