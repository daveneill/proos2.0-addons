"""REGISTER 1992 — A SPOKEN REPLY CARRIES NO MARKDOWN (Dave 16 Dec 2026 07:19, CarPlay: asked "any issues" and the voice
"was still reading the asterisk on the description"; 08:43 "go").
WHY: the room-speaker road already passes every word through _speak_plain (970uu). The other spoken road did not: ProOS
Assist (the door, session "panel-…") hands Core's `reply` straight to the platform's speech (door.py async_set_speech), and
CarPlay, the phone's Assist and any voice pipeline go that way. So Core gives a voice session its reply already as speech.
Checked on server.py's own source (the turn's _finish) and on _speak_plain itself."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
fails = 0
def check(name, ok):
    global fails
    if not ok: fails += 1
    print(("  ok    " if ok else "  FAIL  ") + name)
fin = src[src.index("def _finish(_res):"):src.index("def _turn(on_runner=None):")]
tail = fin[fin.rindex("_res.pop(\"provider\", None)"):]
check("a voice session's reply is made speech before it is handed back",
      bool(re.search(r'startswith\("panel-"\)[^\n]*\n\s*_res\["reply"\]\s*=\s*_speak_plain\(_res\["reply"\]\)', tail)))
check("…after the journal, the room speaker and the panel's screen have had the reply as written",
      "_speak_plain" in tail and fin.index("_assist_journal_turn(uinfo, _res)") < fin.index("_res.pop(\"provider\""))
ns = {"re": re}
exec(src[src.index("def _speak_plain(msg):"):src.index("def _speak_trim(msg):")], ns)
said = ns["_speak_plain"]("**Two things need a look:**\n\n- *Kitchen* light is offline\n## Pool pump\n1. Restart it")
check("no stars, hashes or bullets are left to be read aloud", not re.search(r"[*#]|^\s*[-•]", said, re.M))
check("…and the words stay", all(w in said for w in ("Two things need a look", "Kitchen light is offline", "Pool pump", "Restart it")))
print("\n%d failed" % fails)
sys.exit(1 if fails else 0)
