"""CORE 2.0 HEALTH (register 2099) — Health's open faults, in 2.0's words, for the platform's own Repairs list.

Plan: docs/ProOS_Pro2_Health_Plan_2026-12-25.md (Dave 25 Dec 10:47 "Go"). Health in 2.0 is the platform's Repairs,
Batteries and Logs. ProOS's checks (healthmon, only the H1 checks: healthmon.ONLY) are raised there by the ProOS
integration (door "repairs" part, build 2.0.3) as FIXABLE repairs:
  · fix "reload": the repair's Fix reloads the device's integration in the platform, reads the device back, and
    writes one line to the platform's Activity;
  · fix "open": the repair's Fix says where it is fixed, with a link to that page (the room's AV Setup).
Every fault comes with a fix (Dave 17 Dec). The words never carry an entity id, the platform's name or "Hassio"
(Dave 14 Nov) — the bench checks them.

Pure: incidents + a name lookup in, the door's list out.
"""
from __future__ import annotations

import hashlib
import json
import re
import time

EVENT = "proos_incidents"
PUSH_EVERY = 300           # plumbing: the whole list again, so a door that restarted is never left out of date

# H1 (the plan's first part): the room-device checks only. Every other check comes back with its own feature.
H1 = ("committed", "link_unstable", "source_no_input", "provisional", "record_fault")
# H2 (register 2113, the plan's "comes back with UniFi"): 1.0's network checks — gear down (infra), the controller
# unreadable, an integration on an old address (address). Words are 2.0's; the checks are 1.0's, unchanged.
H_NET = ("infra", "address")
# W1 (register 2115): with 1.0's device watch running, its witness checks come back too.
H_WATCH = ("witness",)
KINDS = ("committed_unavailable", "committed_missing", "link_unstable", "source_no_input",
         "provisional_room", "record_fault", "network_login", "infra_down", "network_blind", "address_drift",
         "witness_blackout", "frozen_session", "off_with_traffic")

FORBIDDEN = re.compile(r"home assistant|hassio|supervisor|\bHA\b|[a-z_]+\.[a-z0-9_]+_[a-z0-9_]+", re.I)


def _mins(since, now):
    try:
        m = int((now - float(since)) / 60)
    except (TypeError, ValueError):
        return None
    return max(m, 1)


def _open(slug, room):
    return {"kind": "open", "url": "/config/areas/area/%s" % slug, "label": "%s · AV Setup" % room}


def words(inc: dict, name, now=None) -> dict | None:
    """One fault in 2.0's words, with its fix. name(entity_id) -> the device's name. None = not a 2.0 fault."""
    now = time.time() if now is None else now
    kind = inc.get("kind")
    room = inc.get("room") or "This room"
    slug = inc.get("slug") or ""
    eid = inc.get("subject") or ""
    dev = name(eid) if eid and "." in eid else None
    where = "" if (dev and room.lower() in dev.lower()) else " in %s" % room   # "Family Room TV", not "… in Family Room"
    if kind == "committed_unavailable":
        m = _mins(inc.get("since"), now)
        return {"title": "%s isn't answering" % dev,
                "cause": "%s%s has not answered for %s. ProOS can reload its integration and check it answers "
                         "again. If it still doesn't, check it has power and is on the network."
                         % (dev, where, ("%d minute%s" % (m, "" if m == 1 else "s")) if m else "a few minutes"),
                "fix": {"kind": "reload", "entity": eid, "name": dev}}
    if kind == "committed_missing":
        return {"title": "A device in %s's AV Setup is no longer on the box" % room,
                "cause": "A device saved in %s's AV Setup is no longer on the box. It was removed, renamed or added "
                         "again. Open AV Setup and choose the device again." % room,
                "fix": _open(slug, room)}
    if kind == "link_unstable":
        mm = re.search(r"(\d+) times in the last (\d+) minutes", inc.get("cause") or "")
        how = ("%s times in the last %s minutes" % mm.groups()) if mm else "several times"
        return {"title": "%s keeps dropping its connection" % dev,
                "cause": "%s%s dropped its connection %s, so what it shows can't be trusted. Reloading its "
                         "integration usually fixes it. If it keeps happening, check the network between the box and "
                         "the device." % (dev, where, how),
                "fix": {"kind": "reload", "entity": eid, "name": dev, "holds": True}}
    if kind == "source_no_input":
        return {"title": "%s has no input in %s" % (dev, room),
                "cause": "%s is saved as a source in %s without its input on the display, so ProOS can't make its "
                         "Watch activity. Open AV Setup and pick its input." % (dev, room),
                "fix": _open(slug, room)}
    if kind == "provisional_room":
        return {"title": "%s's activities aren't complete" % room,
                "cause": "Some of %s's activities could not be made from its AV Setup. Open AV Setup, check each "
                         "device's role, and save it again." % room,
                "fix": _open(slug, room)}
    if kind == "record_fault":
        return {"title": "%s's saved AV Setup can't be read" % room,
                "cause": "ProOS can't read what %s's AV Setup saved. Open AV Setup and save it again." % room,
                "fix": _open(slug, room)}
    if kind == "infra_down":
        t = str(inc.get("title") or "")
        gear = t.split("— ", 1)[1].strip() if "— " in t else "A switch or access point"
        return {"title": "%s is offline" % gear,
                "cause": "%s, a network switch or access point, is offline to the network controller. Everything "
                         "wired through it has no network. Check its power and its uplink cable, or power cycle the "
                         "port that feeds it." % gear,
                "fix": {"kind": "open", "url": "/config/integrations/integration/unifi", "label": "UniFi Network"}}
    if kind == "network_blind":
        return {"title": "ProOS can't see the network gear",
                "cause": "ProOS asked the network controller for its switches and access points and got no answer, "
                         "so it can't tell whether any are offline. Check the UniFi Network integration is working.",
                "fix": {"kind": "open", "url": "/config/integrations/integration/unifi", "label": "UniFi Network"}}
    if kind == "address_drift":
        nm = inc.get("device") or "A device"
        dom = inc.get("domain") or ""
        return {"title": "%s's integration has the wrong address" % nm,
                "cause": "%s's integration is set up to talk to %s, but the network sees it at %s now, so commands "
                         "to it go nowhere. Reconfigure the integration with %s, or reserve the device's address in "
                         "the network controller." % (nm, inc.get("configured") or "an old address",
                                                       inc.get("seen") or "a new address",
                                                       inc.get("seen") or "the new address"),
                "fix": {"kind": "open",
                        "url": ("/config/integrations/integration/%s#config_entry=%s" % (dom, inc.get("entry_id")))
                               if dom else "/config/integrations/dashboard",
                        "label": "its integration"}}
    if kind == "witness_blackout":
        src = inc.get("subject") or "The network integration"
        return {"title": "%s has stopped reporting" % src,
                "cause": "%s stopped reporting for the devices it watches, so ProOS has lost its second check on "
                         "them. Their own integrations may still be fine. ProOS Assist can reload it and check it "
                         "reports again." % src,
                "fix": {"kind": "reload", "entity": ((inc.get("actions") or [{}])[0] or {}).get("entity") or "",
                        "name": src}}
    if kind == "frozen_session":
        return {"title": "%s isn't answering, but it's still on the network" % (dev or "A device"),
                "cause": "%s%s is passing traffic on the network, but its integration says it's gone, so the "
                         "connection to it has stuck. Reloading its integration usually fixes it." % (dev or "It", where),
                "fix": {"kind": "reload", "entity": eid, "name": dev}}
    if kind == "off_with_traffic":
        return {"title": "%s says it's off, but it's busy on the network" % (dev or "A device"),
                "cause": "%s%s reports off, but it is passing traffic on the network. Either it's updating in "
                         "standby, or its connection dropped while it was in use. If the room was in use, reload its "
                         "integration." % (dev or "It", where),
                "fix": {"kind": "reload", "entity": eid, "name": dev}}
    if kind == "network_login":
        # REGISTER 2110 (ruling 2109): the login given in the network integration's own setup can't read the ports
        brand = inc.get("brand") or "the network integration"
        return {"title": "ProOS can't read %s's switch ports" % brand,
                "cause": "ProOS reads which switch port each device is on with the login given in %s's setup, and the "
                         "console refused it. Use an administrator account: open %s and choose Reconfigure."
                         % (brand, brand),
                "fix": {"kind": "open", "url": "/config/integrations/integration/%s" % (inc.get("domain") or "unifi"),
                        "label": brand}}
    return None


def payload(incidents, name, now=None) -> list:
    out = []
    for i in incidents or []:
        if not isinstance(i, dict) or not i.get("id") or i.get("kind") not in KINDS:
            continue
        w = words(i, name, now=now)
        if not w:
            continue
        out.append(dict(w, id=str(i["id"]),
                        severity=("critical" if i.get("severity") == "critical" else "warning")))
    return sorted(out, key=lambda x: x["id"])


def clean(text) -> bool:
    """True when the words carry nothing forbidden (an entity id, the platform's name, "Hassio")."""
    return not FORBIDDEN.search(str(text or ""))


class Pusher:
    def __init__(self):
        self._digest = None
        self._at = 0.0

    def tick(self, client, incidents, name, now=None) -> bool:
        """Send the list when it changed or PUSH_EVERY has passed. True when sent."""
        now = float(now or time.time())
        items = payload(incidents, name, now=now)
        # the minutes in a cause move every minute; they must not make a push of their own
        sig = [{k: v for k, v in x.items() if k != "cause"} for x in items]
        d = hashlib.sha1(json.dumps(sig, sort_keys=True).encode("utf-8")).hexdigest()
        if d == self._digest and now - self._at < PUSH_EVERY:
            return False
        client._req("POST", "/api/events/" + EVENT, {"incidents": items})
        self._digest, self._at = d, now
        return True
