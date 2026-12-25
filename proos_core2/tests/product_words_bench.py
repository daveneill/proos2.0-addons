"""THE PRODUCT'S NAMES AT THE MODEL BOUNDARY — the platform underneath is
never named to a person, because the model never reads its name (register 348).
Run: python3 tests/product_words_bench.py

Dave, 6 Sep 2026, on an Assist reply — "The Office is playing music right
now — AC/DC through Music Assistant": "No references to Music Assistant?"
The doctrine (register 323) forbids naming the platform in speech; but the
speaker's own source label said "Music Assistant Queue" inside a tool
result, and a name the model reads is a name it repeats. Now the
platform's product names are ProOS's BEFORE the model sees them (every
tool result goes through _tool_payload) and once more on the way out.

 1. product_words: "Music Assistant" → "ProOS Music", "Home Assistant" → "ProOS"
 2. ids and slugs are identity and stay: music_assistant, tts.home_assistant_cloud
 3. every tool result the model reads is reworded — the one payload function
 4. a truncated payload is reworded too, in its envelope
 5. None / non-text is handled, never raised
"""
import json
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
from proos import assist as A                                    # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


if not hasattr(A, "product_words"):                              # the OLD file runs RED
    A.product_words = lambda s: s

check("the music engine's name is ProOS's",
      A.product_words("playing through Music Assistant"), "playing through ProOS Music")
check("the platform's name is ProOS's",
      A.product_words("Home Assistant Cloud says hello"), "ProOS Cloud says hello")
check("ids and slugs are identity — untouched",
      A.product_words("platform=music_assistant engine=tts.home_assistant_cloud"),
      "platform=music_assistant engine=tts.home_assistant_cloud")
check("None is nothing, never an error", A.product_words(None), "")

# the one payload function every tool result goes through
out = {"entity_id": "media_player.office", "platform": "music_assistant",
       "attributes": {"source": "Music Assistant Queue", "app_name": "Music Assistant",
                      "media_title": "Wild Reputation"}}
s = A._tool_payload(out)
d = json.loads(s)
check("a tool result the model reads names ProOS Music, never the engine's own label",
      (d["attributes"]["source"], d["attributes"]["app_name"]), ("ProOS Music Queue", "ProOS Music"))
check("  …while the platform slug the tools need stays", d["platform"], "music_assistant")
check("  …and nothing else in the result changes", d["attributes"]["media_title"], "Wild Reputation")
big = {"rows": [{"source": "Music Assistant Queue", "n": i} for i in range(4000)]}
t = A._tool_payload(big)
check("a truncated payload is reworded too", "Music Assistant" in t, False)
check("  …and still says it was truncated", json.loads(t).get("proos_truncated"), True)
# the way out: the reply itself
_src = open(os.path.join(HERE, "..", "proos", "assist.py"), encoding="utf-8").read()
check("the reply is reworded on the way out, and the slip is logged",
      "_said = product_words(reply)" in _src and "the platform's name was in a reply" in _src)

print("\n%d checks passed, %d failed%s"
      % (PASS, len(FAIL), ("  " + str(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
