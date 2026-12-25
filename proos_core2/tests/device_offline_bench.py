"""
Device-offline bench — run: python3 tests/device_offline_bench.py

THE MOTIVATING FAILURE (Dave, 8 Aug 2026, recorder evidence):
Dave pulled the data switch feeding the Bedroom TV, Shield and Apple TV.
NOTHING alarmed. Nothing even recorded that it happened. On a product whose
entire purpose is awareness and fault reporting, that is the worst class of
defect: silent.

WHAT THE RECORDER SHOWS (8 Aug, Bedroom):
    media_player.bedroom_shield      12:54:56 unavailable -> 13:01:21 off
    media_player.bedroom_*_apple_tv  12:54:59 unavailable -> 12:54:59 off

The integrations do NOT hold "unavailable" — they settle to "off" within
seconds. So every existing check was gated shut:

  * device_fault  fires only for DEAD = ("unavailable","unknown").  "off" -> no.
  * unreachable   fires only when the entity is in BELIEVES_PRESENT =
                  ("on","playing","paused","idle") — the "HA still believes
                  it's online" case.  "off" -> the probe result is DISCARDED.
  * committed_unavailable (healthmon) needs unavailable CONTINUOUSLY for
                  30 minutes.  The window was seconds. Never matured.
  * link_unstable counts ALIVE->DEAD; "off"->"unavailable" is DEAD->DEAD.
  * frozen_session correctly stayed quiet (no traffic when the switch is off).

ROOT CAUSE: a device that is BOTH "off" AND not answering the network is
assumed to be deliberately off. The independent probe knew the truth and was
never consulted, because the check that consults it excludes "off".

THE RULE THIS PINS (Awareness Doctrine tenet 4, "Push, not pull": anything the
system knows is wrong reaches the installer):
    If a committed device is not answering its INDEPENDENT reachability
    witness, ProOS must raise it — REGARDLESS of what the integration claims
    the power state is. "off" is not evidence of health.

This bench is written to FAIL against the current code. It is the failing
bench that should have existed when the pre-reset drift branch was deleted
on 3 Aug 2026 and nothing replaced it.
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import monitor                                       # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + f"  wanted {want!r} got {got!r}")


# ── the smallest believable stand-ins for a room ────────────────────────────
class Dev:
    def __init__(self, entity, name, integration="apple_tv"):
        self.entity, self.name, self.integration = entity, name, integration


class Cluster:
    def __init__(self, display, sources):
        self.display, self.sources, self.audio = display, sources, []


class Client:
    """Serves the states the recorder actually captured."""
    def __init__(self, states):
        self.states = states

    def snapshot(self, eids):
        out = {}
        for e in eids:
            if e in self.states:
                out[e] = {"state": self.states[e],
                          "last_changed": None}
        return out


class Ctrl:
    def __init__(self, cluster, client, reachability):
        self.cluster, self.client = cluster, client
        self.reachability = reachability
        self.area = "Bedroom"


TV = Dev("media_player.bedroom_tv", "Bedroom TV", "samsungtv")
ATV = Dev("media_player.bedroom_bedroom_apple_tv", "Bedroom Apple TV")
SHIELD = Dev("media_player.bedroom_shield", "Bedroom Shield", "androidtv")

# The UniFi client trackers Core already harvests (54 of them on Dave's box).
TRACKERS = {
    TV.entity: {"sensor": "device_tracker.bedroom_tv"},
    ATV.entity: {"sensor": "device_tracker.apple_tv_bedroom"},
    SHIELD.entity: {"sensor": "device_tracker.shield_bedroom"},
}


def room(states, tracker_states):
    st = dict(states)
    st.update(tracker_states)
    return Ctrl(Cluster(TV, [ATV, SHIELD]), Client(st), TRACKERS)


def kinds(h):
    return sorted({i.kind for i in h.issues})


# ── 1 · THE ACTUAL EVENT: switch pulled, everything settles to "off" ────────
h = monitor.check_room(room(
    {TV.entity: "off", ATV.entity: "off", SHIELD.entity: "off"},
    {"device_tracker.bedroom_tv": "not_home",
     "device_tracker.apple_tv_bedroom": "not_home",
     "device_tracker.shield_bedroom": "not_home"}))
check("a room whose devices are all off AND unreachable is NOT 'ok'",
      h.status != "ok", True)
check("  it raises an issue per unreachable device", len(h.issues) >= 3, True)
check("  and names them as not answering the network",
      any("not answering" in i.headline.lower()
          or "not responding" in i.headline.lower() for i in h.issues), True)

# ── 2 · the honest opposite: off and PRESENT is a normal off room ───────────
h2 = monitor.check_room(room(
    {TV.entity: "off", ATV.entity: "off", SHIELD.entity: "off"},
    {"device_tracker.bedroom_tv": "home",
     "device_tracker.apple_tv_bedroom": "home",
     "device_tracker.shield_bedroom": "home"}))
check("off but still answering the network stays OK (no false alarms)",
      h2.status, "ok")
check("  and raises nothing", h2.issues, [])

# ── 3 · unknown reachability must never invent a fault (tenet 10) ───────────
h3 = monitor.check_room(room(
    {TV.entity: "off", ATV.entity: "off", SHIELD.entity: "off"}, {}))
check("no witness bound -> no fault invented (fail open, say less)",
      h3.status, "ok")

# ── 4 · the pre-existing case must still work: believed-on but unreachable ──
h4 = monitor.check_room(room(
    {TV.entity: "on", ATV.entity: "playing", SHIELD.entity: "off"},
    {"device_tracker.bedroom_tv": "not_home",
     "device_tracker.apple_tv_bedroom": "not_home",
     "device_tracker.shield_bedroom": "not_home"}))
check("the original 'HA believes it's online' case still fires",
      "unreachable" in kinds(h4), True)

# ── 5 · WHOLE-ROOM ESCALATION: this was a switch, not three coincidences ────
# Every committed device in the room losing its witness at once is
# infrastructure. Saying it three times as three device faults buries the
# actual finding.
check("every device in the room unreachable is called out as one finding",
      any("network" in (i.detail or "").lower()
          and ("switch" in (i.detail or "").lower()
               or "all" in (i.headline or "").lower()
               or "room" in (i.detail or "").lower())
          for i in h.issues), True)

# ── 6 · DISPLAYS ARE A CLASS APART (Dave, 9 Aug — brand-agnostic, from the
#     integration): "normal TVs — WoL/MAC turns them on, network off in
#     standby." A panel off + witness-gone ALONE is resting, never a fault.
#     But it still counts toward the whole-room escalation — in the switch
#     test the TV is lost WITH the always-on boxes, and the room fires.
h6 = monitor.check_room(room(
    {TV.entity: "off", ATV.entity: "off", SHIELD.entity: "off"},
    {"device_tracker.bedroom_tv": "not_home",          # TV in normal standby
     "device_tracker.apple_tv_bedroom": "home",
     "device_tracker.shield_bedroom": "home"}))
check("ONLY the TV off+gone (panel standby) -> room stays ok", h6.status, "ok")
check("  and raises nothing", h6.issues, [])
check("(switch test recheck) all gone incl. TV still escalates to room_offline",
      any(i.kind == "room_offline" for i in h.issues), True)
check("  and the TV raised no INDIVIDUAL fault in that event",
      any(i.kind == "presumed_dead" and i.entity == TV.entity
          for i in h.issues), False)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
