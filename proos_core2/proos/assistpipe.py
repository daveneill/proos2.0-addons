"""2168 (Dave 27 Dec 18:41–18:52: Assist "across the board … it was in the plan"). A new box's voice assistant is ProOS
Assist by itself. On 25 Dec (register 2106) the test box's preferred voice assistant was changed to ProOS Assist by
hand; a freshly flashed box kept the platform's own agent. This is that change made by Core, on every start and every
few minutes, the platform's own way (core: homeassistant/components/assist_pipeline/pipeline.py):

  - assist_pipeline/pipeline/get with no id answers the PREFERRED pipeline;
  - assist_pipeline/pipeline/update takes pipeline_id plus every field of PIPELINE_FIELDS (all required);
  - the agent is the entity conversation.proos_assist (the ProOS integration's conversation part, register 928/2106).

Only the conversation agent changes; every other field is sent back as it was read. Nothing happens until ProOS
Assist exists on the box.
"""

AGENT = "conversation.proos_assist"
FIELDS = ("conversation_engine", "conversation_language", "language", "name", "stt_engine", "stt_language",
          "tts_engine", "tts_language", "tts_voice", "wake_word_entity", "wake_word_id")
OPTIONAL = ("prefer_local_intents",)


def ensure(ws, agent_exists):
    """ws(type, **fields) -> result; agent_exists() -> bool. Returns a word for the log."""
    if not agent_exists():
        return "waiting for ProOS Assist"
    p = ws("assist_pipeline/pipeline/get")
    if not isinstance(p, dict) or not p.get("id"):
        return "no preferred voice assistant"
    if p.get("conversation_engine") == AGENT:
        return "already ProOS Assist"
    body = {k: p.get(k) for k in FIELDS}
    for k in OPTIONAL:
        if k in p:
            body[k] = p[k]
    was = body["conversation_engine"]
    body["conversation_engine"] = AGENT
    ws("assist_pipeline/pipeline/update", pipeline_id=p["id"], **body)
    return "set to ProOS Assist (was %s) on %r" % (was, p.get("name"))
