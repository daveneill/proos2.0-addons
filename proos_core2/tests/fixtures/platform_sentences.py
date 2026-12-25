"""A TEST DOUBLE of the platform's own sentence recogniser (5 Oct 2026).

Since Dave's ruling of 5 Oct ("replace it now"), the fast road no longer carries a
hand-typed grammar: the platform recognises the sentence, through its debug command
conversation/agent/homeassistant/debug, and ProOS maps the intent to its own tool.
Benches can't reach a platform, so this module stands in for it with the SAME RESULT
SHAPE the platform returns (intent name, slots/details, targets, match, source) for a
small set of English sentences. It is not ProOS's grammar and nothing ships it; it is
here so benches can drive the mapping. A sentence it doesn't know is no match, which is
what the platform says too.
"""
import re

_PATTERNS = [
    (r"^(?:turn|switch) (?:off )?the lights? (?:off )?in (?:the )?(?P<area>.+)$", "HassTurnOff", {"domain": "light"}),
    (r"^(?:turn|switch) on the lights? in (?:the )?(?P<area>.+)$", "HassTurnOn", {"domain": "light"}),
    (r"^turn (?:off )?(?:the )?(?P<area>.+?) lights?(?: off)?$", "HassTurnOff", {"domain": "light"}),
    (r"^turn on (?:the )?(?P<area>.+?) lights?$", "HassTurnOn", {"domain": "light"}),
    (r"^turn (?:the )?(?P<area>.+?) lights? on$", "HassTurnOn", {"domain": "light"}),
    (r"^lights? off in (?:the )?(?P<area>.+)$", "HassTurnOff", {"domain": "light"}),
    (r"^lights? on in (?:the )?(?P<area>.+)$", "HassTurnOn", {"domain": "light"}),
    (r"^(?:the )?(?P<area>.+?) lights? off$", "HassTurnOff", {"domain": "light"}),
    (r"^(?:the )?(?P<area>.+?) lights? on$", "HassTurnOn", {"domain": "light"}),
    (r"^lights? off$", "HassTurnOff", {"domain": "light"}),
    (r"^lights? on$", "HassTurnOn", {"domain": "light"}),
    (r"^turn (?:off )?(?:the )?(?P<area>.+?)(?: off)?$", "HassTurnOff", {}),
    (r"^(?:the )?(?P<area>.+?) off$", "HassTurnOff", {}),
    (r"^turn (?:on )?(?:the )?(?P<area>.+?)(?: on)?$", "HassTurnOn", {}),
    (r"^(?:the )?(?P<area>.+?) on$", "HassTurnOn", {}),
    (r"^set (?:the )?volume (?:to )?(?P<volume_level>\d+)(?: percent)? in (?:the )?(?P<area>.+)$", "HassSetVolume", {}),
    (r"^(?:the )?(?P<area>.+?) volume (?P<volume_level>\d+)$", "HassSetVolume", {}),
    (r"^turn (?:up )?(?:the )?(?P<area>.+?) up$", "HassSetVolumeRelative", {"volume_step": "up"}),
    (r"^turn (?:down )?(?:the )?(?P<area>.+?) down$", "HassSetVolumeRelative", {"volume_step": "down"}),
    (r"^(?:the )?(?P<area>.+?) volume up$", "HassSetVolumeRelative", {"volume_step": "up"}),
    (r"^(?:the )?(?P<area>.+?) volume down$", "HassSetVolumeRelative", {"volume_step": "down"}),
    (r"^unmute (?:the )?(?P<area>.+)$", "HassMediaPlayerUnmute", {}),
    (r"^mute (?:the )?(?P<area>.+)$", "HassMediaPlayerMute", {}),
    (r"^pause (?:the )?(?P<area>.+)$", "HassMediaPause", {}),
    (r"^resume (?:the )?(?P<area>.+)$", "HassMediaUnpause", {}),
    (r"^next (?:in )?(?:the )?(?P<area>.+)$", "HassMediaNext", {}),
    (r"^previous (?:in )?(?:the )?(?P<area>.+)$", "HassMediaPrevious", {}),
]


def recognise(text, areas=(), scenes=()):
    """The platform-shaped result for one sentence, or None (no match).
    areas  : area names the platform knows; scenes: (name, entity_id)."""
    t = " ".join(str(text or "").lower().replace("?", " ?").split()).strip(" .!")
    if not t or "?" in t:
        return None
    for nm, eid in scenes or ():
        if t in (nm.lower(), "run " + nm.lower(), "activate " + nm.lower(), nm.lower() + " scene"):
            return {"intent": {"name": "HassTurnOn"}, "slots": {"name": nm},
                    "details": {"name": {"name": "name", "value": nm, "text": nm}},
                    "targets": {eid: {"matched": True}}, "match": True,
                    "sentence_template": "[activate] <name>", "unmatched_slots": {},
                    "source": "builtin", "fuzzy_match": False}
    known = {a.lower(): a for a in areas or ()}
    for pat, intent, extra in _PATTERNS:
        m = re.match(pat, t)
        if not m:
            continue
        g = {k: v for k, v in m.groupdict().items() if v is not None}
        if "area" in g:
            area = known.get(g["area"].strip())
            if area is None:
                continue
            g["area"] = area
        slots = dict(extra)
        slots.update(g)
        if "volume_level" in slots:
            slots["volume_level"] = int(slots["volume_level"])
        details = {k: {"name": k, "value": v, "text": str(v)} for k, v in slots.items()}
        return {"intent": {"name": intent}, "slots": slots, "details": details,
                "targets": {}, "match": True, "sentence_template": pat,
                "unmatched_slots": {}, "source": "builtin", "fuzzy_match": False}
    return None


def ws_call_for(areas=(), scenes=()):
    """A ws_call that answers the platform's debug command like the platform does."""
    def ws_call(msg_type, **fields):
        if msg_type != "conversation/agent/homeassistant/debug":
            raise RuntimeError("unexpected ws command %s" % msg_type)
        return {"results": [recognise(s, areas, scenes) for s in fields.get("sentences") or []]}
    return ws_call
