"""2181 (Dave 28 Dec 08:01: "go voice but make sure it has everything the way 1.0 worked and connected as it was all
through ProConnect"). Core 2.0 gives the box 1.0's voice, with 1.0's own parts, nothing new:

  1. LISTENING — speech-to-text is the platform's Whisper app, installed and started by Core with 1.0's options
     (panelsetup.ensure_addon(sup, "core_whisper", {"language": "en"}), register 940). The platform discovers it through
     its own Wyoming discovery; Core confirms THAT discovery only (1.0's confirm_discovered confirmed every Wyoming,
     ESPHome and Matter offer — right on a panel, too much on any box). The ProOS pipeline then listens with it — on
     Dave's 1.0 house it reads stt.faster_whisper, language en (read 28 Dec 07:58).
  2. SPEAKING — the ProOS Voice from ProOS Connect (connectvoice, register 969u): Core answers the platform's Wyoming
     protocol on its own add-on network, fetches each sentence from Connect, and once Connect has approved the box with
     the voice ready, adds the engine through the platform's own Wyoming flow and gives the ProOS pipeline Ryan
     (en_GB-ryan) — exactly 1.0's converge, without its enrol (2.0's Connect loop already enrols, under its own name).
  3. TALK LIVE (Inworld through Connect, MIC-2054) needs no change here — realtime.py asks Connect for the token.

Every step is the platform's own call and reports in words; a right box gets no writes.
"""
from __future__ import annotations

import time

STT_SLUG = "core_whisper"
STT_OPTIONS = {"language": "en"}
STT_LANG = "en"
PIPELINE = "ProOS"
FIELDS = ("conversation_engine", "conversation_language", "language", "name", "stt_engine", "stt_language",
          "tts_engine", "tts_language", "tts_voice", "wake_word_entity", "wake_word_id")


def _pipeline(ws):
    """The box's PREFERRED voice line — the one Core sets to ProOS Assist (2168, assistpipe). Read 28 Dec 08:33 on the
    Pi: looked up by the name "ProOS" (1.0's way) it was not found, though the screens show "ProOS" (the 2.0 screens
    reword the platform's stored name), so it is found by being the preferred one, and only while its agent is ProOS
    Assist."""
    p = ws("assist_pipeline/pipeline/get")
    if isinstance(p, dict) and p.get("id") and p.get("conversation_engine") == "conversation.proos_assist":
        return p
    return None


def _whisper_flows(ws):
    try:
        flows = ws("config_entries/flow/progress") or []
    except Exception:  # noqa: BLE001
        flows = []
    out = []
    for f in flows if isinstance(flows, list) else []:
        if f.get("handler") != "wyoming":
            continue
        ctx = f.get("context") or {}
        name = str((ctx.get("title_placeholders") or {}).get("name") or "") + " " + str(ctx.get("unique_id") or "")
        if "whisper" in name.lower():
            out.append(f)
    return out


def stt_entity(ws):
    """The Whisper engine's entity: a stt.* entity of the platform's Wyoming integration, named for Whisper."""
    try:
        ents = ws("config/entity_registry/list") or []
    except Exception:  # noqa: BLE001
        ents = []
    for e in ents:
        eid = str(e.get("entity_id", ""))
        if eid.startswith("stt.") and e.get("platform") == "wyoming" and "whisper" in (eid + str(e.get("original_name") or "")).lower():
            return eid
    return None


def ensure_listening(sup, ws, req, ensure_addon):
    """Whisper installed, started on boot, discovered by the platform, and the ProOS pipeline listening with it."""
    out = {"whisper": ensure_addon(sup, STT_SLUG, STT_OPTIONS)}
    eng = stt_entity(ws)
    if not eng:
        done = []
        for f in _whisper_flows(ws):
            r = req("POST", "/api/config/config_entries/flow/%s" % f.get("flow_id"), {}) or {}
            done.append(r.get("type"))
        out["discovery"] = done or "waiting for the platform to discover Whisper"
        eng = stt_entity(ws)
    out["engine"] = eng
    if not eng:
        return out
    p = _pipeline(ws)
    if not p:
        out["pipeline"] = "no ProOS pipeline yet"
        return out
    if p.get("stt_engine") == eng and p.get("stt_language") == STT_LANG:
        out["pipeline"] = "already listening with %s" % eng
        return out
    body = {k: p.get(k) for k in FIELDS}
    if "prefer_local_intents" in p:
        body["prefer_local_intents"] = p["prefer_local_intents"]
    body.update(stt_engine=eng, stt_language=STT_LANG)
    ws("assist_pipeline/pipeline/update", pipeline_id=p["id"], **body)
    out["pipeline"] = "now listening with %s" % eng
    return out


def ensure_speaking(cvm, sup, ws, req):
    """1.0's converge, after its enrol: once Connect has approved the box with the voice ready, the ProOS Voice engine
    on the platform and the ProOS pipeline speaking with it."""
    st = cvm.status()
    ready = st.get("status") == "approved" and bool(st.get("voice_ready"))
    out = {"connect": st.get("status"), "voice_ready": bool(st.get("voice_ready"))}
    if ready:
        out["engine"] = cvm.ensure_engine(sup, ws, req)
        eng = (out["engine"] or {}).get("engine")
        if eng:
            pl = _pipeline(ws)
            out["pipeline"] = (cvm.ensure_pipeline_voice(ws, eng, pipeline_name=pl.get("name")) if pl
                               else {"pipeline": None})
    with cvm._lock:
        cvm._engine["ready"] = bool(ready and cvm._engine.get("entity"))
        cvm._engine["last"] = {"at": int(time.time()), "status": st.get("status"), "voice_ready": st.get("voice_ready"),
                               "why": st.get("why")}
    return out


def done(listen, speak):
    return (isinstance(listen, dict) and str(listen.get("pipeline", "")).startswith(("already", "now"))
            and isinstance(speak, dict) and isinstance(speak.get("pipeline"), dict)
            and bool(speak["pipeline"].get("current") or speak["pipeline"].get("updated")))
