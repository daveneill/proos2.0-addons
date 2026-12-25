"""
"Already watching" is believed only when the TV itself agrees — so the TV's own remote never leaves a shortcut stuck.
run: python3 tests/native_remote_never_fools_the_room_bench.py

REGISTER 923 (Dave, 17 Oct 11:26): "I want to support the use case of any of these devices being turned on using the
native remote controls so idea is that the activities created dont rely on confirming the TV or device is on but if it is
on activity is quicker". The room's activity marker is what ProOS last ran. A shortcut skipped the room's activity when
the marker matched — even if the TV had since been switched to its own app or turned off with its own remote. This bench
drives shortcuts.launch with the Bedroom's shape (inputs: Apple TV on HDMI 1, Shield on HDMI 2) and a TV that reports
its state and input the way the Bedroom Samsung does ("HDMI 1", or the app name when in one of its own apps).
Fails on 1.0.967: cases 1, 2, 5 and 6 run no activity.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp()
from proos import shortcuts, readback                     # noqa: E402

shortcuts.time.sleep = lambda *_a, **_k: None
readback.time.sleep = lambda *_a, **_k: None
_t = [0.0]
readback.time.time = lambda: _t.__setitem__(0, _t[0] + 1.0) or _t[0]

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


TV, ATV, SH = "media_player.bedroom_tv", "media_player.bedroom_bedroom_apple_tv", "media_player.bedroom_shield_2"
S_ATV, S_TV, S_OFF = "script.watch_apple_tv", "script.watch_tv", "script.tv_off"


class Room:
    def __init__(self, marker, tv_state="on", tv_source="HDMI 1"):
        self.marker, self.tv_state, self.tv_source, self.fired = marker, tv_state, tv_source, []

    def _row(self, eid):
        if eid.startswith("sensor.proos_activity_"):
            return {"state": self.marker}
        if eid.startswith("script."):
            return {"state": "off"}
        if eid == TV:
            a = {"source": self.tv_source} if self.tv_source is not None else {}
            return {"state": self.tv_state, "attributes": a}
        return {"state": "on", "attributes": {"supported_features": 0xFFFFF}}

    def snapshot(self, eids):
        return {e: self._row(e) for e in eids}

    def _req(self, m, path, payload=None):
        return self._row(path.split("/api/states/", 1)[1]) if m == "GET" else {}

    def call_service(self, domain, service, entity):
        if entity.startswith("script."):
            self.fired.append(entity)
        return {}


def proj(with_watch_tv=True):
    class P:
        def load(self):
            return {"areas": {"bedroom": {"area_id": "bedroom", "display": TV, "inputs": {ATV: "HDMI 1", SH: "HDMI 2"}}}}

        def activities_status(self, client, p, area_id):
            acts = [{"key": "watch_apple_tv", "source_eid": ATV, "entity_id": S_ATV},
                    {"key": "tv_off", "source_eid": None, "entity_id": S_OFF}]
            if with_watch_tv:
                acts.insert(1, {"key": "watch_tv", "source_eid": None, "entity_id": S_TV})
            return {"activities": acts}
    return P()


def tap(room, app, target, platform, p=None):
    shortcuts.launch(room, p or proj(), "bedroom", shortcuts.make_shortcut(app, target, platform))
    return room.fired


# 1. Marker says Apple TV, but the TV was switched to its own Foxtel app with its remote
check("TV in its own app (its remote) → the Apple TV tap runs Watch Apple TV",
      tap(Room("watch_apple_tv", tv_source="Foxtel"), "Netflix", ATV, "apple_tv") == [S_ATV])
# 2. Marker says Apple TV, but the TV was turned off with its remote
check("TV turned off with its remote → the Apple TV tap runs Watch Apple TV (turns it back on)",
      tap(Room("watch_apple_tv", tv_state="off", tv_source=None), "Netflix", ATV, "apple_tv") == [S_ATV])
# 3. Marker says Apple TV and the TV really is on HDMI 1: quick — nothing re-run
check("TV really on the Apple TV's input → nothing re-run (quick)",
      tap(Room("watch_apple_tv", tv_source="HDMI 1"), "Netflix", ATV, "apple_tv") == [])
# 4. The TV was switched to the Shield's input with its remote: the Apple TV tap switches back
check("TV on the Shield's input (its remote) → the Apple TV tap runs Watch Apple TV",
      tap(Room("watch_apple_tv", tv_source="HDMI 2"), "Netflix", ATV, "apple_tv") == [S_ATV])
# 5. Marker says Watch TV but someone switched the TV to the Apple TV with its remote: a TV-app tap runs Watch TV
check("marker Watch TV, TV on HDMI 1 (its remote) → a TV-app tap runs Watch TV",
      tap(Room("watch_tv", tv_source="HDMI 1"), "Netflix", TV, "samsungtv_smart") == [S_TV])
check("marker Watch TV, TV on its own app → a TV-app tap re-runs nothing (quick)",
      tap(Room("watch_tv", tv_source="Netflix"), "Netflix", TV, "samsungtv_smart") == [])
# 6. A room with NO Watch TV (TV not ticked as a source): a TV app leaves the TV off HDMI; the next Apple TV tap reads
#    the TV, not the stale marker, and runs Watch Apple TV
r = Room("watch_apple_tv", tv_source="HDMI 1")
tap(r, "Netflix", TV, "samsungtv_smart", proj(with_watch_tv=False))
check("room without Watch TV: a TV-app tap never runs TV Off", S_OFF not in r.fired)
r.tv_source = "Netflix"                            # the TV's own app is now on screen
r.fired = []
check("…and the next Apple TV tap runs Watch Apple TV (the TV says it isn't on HDMI 1)",
      tap(r, "Netflix", ATV, "apple_tv", proj(with_watch_tv=False)) == [S_ATV])
# 7. Re-pinned 17 Oct (register 924, state first): a TV that reports no input can't confirm the room is right — the
#    activity runs (quick when the room already is right). Until 924 this pinned "the marker is believed".
check("a TV that reports no input: the activity runs (never the marker alone)",
      tap(Room("watch_apple_tv", tv_source=None), "Netflix", ATV, "apple_tv") == [S_ATV])

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
