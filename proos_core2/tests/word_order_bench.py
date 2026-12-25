"""
ONE-SPEAKER caller-ordering bench — run: python3 tests/word_order_bench.py

MOTIVATING FAILURE (audit 2026-08-05, ctlbridge._sweep_rooms)
-------------------------------------------------------------
sentence.py was correctly restored on 4 Aug (it references media_app / live_tv).
The live symptom — a TV on a BUILT-IN APP or on Live TV not naming itself on the
home line, and a room lit externally being SPOKEN as "Watching X" (a guess) —
was caused by the CALLER in the committed-AV path of _sweep_rooms, not the engine:

  * the words (area_sentence / home_word / home_clause) were computed with
    media_app=attrs.get("media_app") and content=attrs.get("content") BEFORE
    those keys were populated by _media_enrich() and the self-content block, so
    both were always None; and
  * they were passed the INFERENCE verdict, before `d["state"] = cs["state"]`
    replaced it with the commanded state further down.

There are THREE area_sentence call sites — _publish_music, _publish_monitored,
and the _sweep_rooms committed-AV path. Only the sweep path had the bug (music
has no built-in-app content; monitored uses its own state). So this bench scopes
its assertions to the _sweep_rooms function body ONLY.

THE RULE THIS PINS
------------------
In the committed-AV sweep, the one-speaker words are computed only AFTER the
sensor's content is known (media_enrich + self-content) and AFTER the commanded
state has replaced the inferred one. sentence.py itself is proven by
sentence_bench; this pins that the caller feeds it the enriched, commanded input.
"""
import os
import sys

HERE = os.path.dirname(__file__)
SRC = open(os.path.join(HERE, "..", "proos", "ctlbridge.py"),
           encoding="utf-8").read()

# Scope every assertion to the _sweep_rooms function body only.
_start = SRC.find("def _sweep_rooms")
_end = SRC.find("def _sweep_host", _start)
SW = SRC[_start:_end] if _start >= 0 and _end > _start else ""

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


check("_sweep_rooms body isolated", len(SW) > 0)

i_enrich = SW.find("self._media_enrich(")
i_cmd = SW.find('d["state"] = cs["state"]')
i_self = SW.find('attrs["media_app"] = d["self_content"]')
i_sentence = SW.find("_sent.area_sentence(")
i_homeword = SW.find("_sent.home_word(")
# register 318: the home clause is rendered from the room's FACT
# (_sent.home_fact → render_fact); the anchor follows the fact. Same rule.
i_homeclause = SW.find("_sent.home_fact(")
i_appfed = SW.find('media_app=attrs.get("media_app")')

check("all anchors present in _sweep_rooms",
      min(i_enrich, i_cmd, i_self, i_sentence, i_homeword,
          i_homeclause, i_appfed) >= 0)

# The words are computed AFTER the sensor's content is enriched.
check("area_sentence computed after _media_enrich", i_sentence > i_enrich)
check("home_word computed after _media_enrich", i_homeword > i_enrich)
check("home_clause (its fact) computed after _media_enrich", i_homeclause > i_enrich)

# The words are computed AFTER the self-content (built-in app / Live TV) is set.
check("area_sentence computed after self-content media_app", i_sentence > i_self)

# The words are computed AFTER the commanded state replaces the inferred one.
check("area_sentence computed after commanded state assignment",
      i_sentence > i_cmd)

# The app fed to the words is the enriched one (not the pre-enrich None).
check("media_app fed to the words is populated after enrichment",
      i_appfed > i_enrich)

# Exactly one one-speaker block in the sweep (no duplicate wording engine).
check("exactly one area_sentence call site in _sweep_rooms",
      SW.count("_sent.area_sentence(") == 1)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
