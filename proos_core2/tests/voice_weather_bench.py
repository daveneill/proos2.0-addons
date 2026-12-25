"""THE WEATHER AS AN INSTANT SENTENCE — register 978.
Run: python3 tests/voice_weather_bench.py

Measured on Dave's box (register 977): "What's the weather like tomorrow?" took 12.1 s on the AI road; the house answered
in 0.008 s. Core now writes "ProOS · Voice · Weather": the platform matches the sentence (no AI) and its own
weather.get_forecasts reads the forecast. DRIVEN (the real automation; its reply template rendered by Jinja with the
platform's own helpers stood in, against the provider's own forecast shape):
 1. no weather provider → no automation; a provider → one, its provider the first weather entity (Assist's own pick)
 2. sentences for today, tomorrow, each weekday, and rain — no sentence written twice, none for the bare "what's the
    weather" (the platform's own weather intent answers that)
 3. tomorrow is said from the provider's reading FOR TOMORROW'S DATE (not the list's second row): condition, high, low
 4. a weekday resolves to the next such day (today when it is today)
 5. rain: likely / a chance / not expected, from the provider's own probability; millimetres when it gives them
 6. a day beyond the forecast, or a provider that answered nothing, says so — never a guess
"""
from __future__ import annotations

import datetime as dt
import os
import sys

import jinja2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from proos import voiceweather as vw  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  %s\n      wanted %r\n      got    %r" % (name, want, got))


# Thursday 15 Oct 2026, 9 am local — the platform's own now(), as_datetime, as_local, timedelta stood in.
NOW = dt.datetime(2026, 10, 15, 9, 0, tzinfo=dt.timezone(dt.timedelta(hours=11)))
# StrictUndefined: the platform stops the automation on a missing key (seen on the box, 978: met.no gives no
# precipitation_probability) — so the bench does too.
ENV = jinja2.Environment(undefined=jinja2.StrictUndefined)
ENV.globals.update(now=lambda: NOW, timedelta=dt.timedelta,
                   as_datetime=lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00")),
                   as_local=lambda d: d.astimezone(NOW.tzinfo))
ENV.filters["float"] = lambda v, d=0: float(v) if v is not None else d


def day(offset, cond, hi, lo, pp=None, mm=None):
    # the provider's own shape: UTC datetimes (a day at local midnight is the evening before in UTC)
    d = (NOW + dt.timedelta(days=offset)).replace(hour=0, minute=0).astimezone(dt.timezone.utc)
    return {"datetime": d.isoformat().replace("+00:00", "Z"), "condition": cond, "temperature": hi, "templow": lo,
            "precipitation_probability": pp, "precipitation": mm}


FC = [day(0, "sunny", 24.4, 13.0, 5, 0), day(1, "rainy", 18.6, 11.2, 80, 4.2), day(2, "partlycloudy", 21, 12, 30, 0.4),
      day(3, "cloudy", 20, None, None, None), day(4, "clear-night", 19, 9, 0, 0)]


def say(cfg, tid, forecast=FC):
    v = dict(cfg["variables"])
    v["trigger"] = {"id": tid}
    if forecast is not None:
        v["wx"] = {cfg["variables"]["provider"]: {"forecast": forecast}}
    return ENV.from_string(vw.SAY).render(**v).strip()


check("1 · no weather provider, no automation", vw.voice_weather_config(None), None)
check("  …the provider is the first weather entity",
      vw.provider_of([{"entity_id": "sun.sun"}, {"entity_id": "weather.home"}, {"entity_id": "weather.bom"}]), "weather.home")
cfg = vw.voice_weather_config("weather.home")
act = cfg["actions"][0]
check("  …its action is the platform's own forecast read, on that provider",
      (act["action"], act["target"]["entity_id"], act["data"]["type"], act["response_variable"]),
      ("weather.get_forecasts", "weather.home", "daily", "wx"))
cmds = [c for t in cfg["triggers"] for c in t["command"]]
check("2 · today, tomorrow, seven weekdays, each with rain", sorted(t["id"] for t in cfg["triggers"]) ==
      sorted(["%s|%s" % (k, d) for k in ("wx", "rain") for d in ["today", "tomorrow"] + vw._DAYS]), True)
check("  …no sentence written twice", len(cmds), len(set(cmds)))
check("  …none for the bare weather question (the platform's own)",
      any(c.rstrip().endswith("[like]") or c in ("(weather|forecast)",) for c in cmds), False)
check("  …the hash is the voice writer's own", cfg["variables"]["proos_hash"], vw._project._voice_hash(cfg))
check("3 · tomorrow, from tomorrow's own date", say(cfg, "wx|tomorrow"),
      "Tomorrow: rain, a high of 19 and low of 11, 80% chance of rain.")
check("  …today", say(cfg, "wx|today"), "Today: sunny, a high of 24 and low of 13.")
check("  …a list starting tomorrow still finds tomorrow by its date", say(cfg, "wx|tomorrow", FC[1:]),
      "Tomorrow: rain, a high of 19 and low of 11, 80% chance of rain.")
check("4 · Saturday (two days on)", say(cfg, "wx|saturday"),
      "On Saturday: partly cloudy, a high of 21 and low of 12, 30% chance of rain.")
check("  …Thursday is today", say(cfg, "wx|thursday"), "On Thursday: sunny, a high of 24 and low of 13.")
check("  …a day with no low and no rain figure says only what it has", say(cfg, "wx|sunday"), "On Sunday: cloudy, a high of 20.")
check("5 · rain likely", say(cfg, "rain|tomorrow"), "Rain is likely tomorrow, 80% chance, about 4 millimetres.")
check("  …a chance", say(cfg, "rain|saturday"), "There's a 30% chance of rain on Saturday, about 0.4 millimetres.")
check("  …not expected", say(cfg, "rain|today"), "Rain isn't expected today, 5% chance.")
check("  …no probability given, says so", say(cfg, "rain|sunday"),
      "On Sunday: cloudy. The forecast doesn't say how likely rain is.")
MET = [{k: v for k, v in f.items() if k != "precipitation_probability"} for f in FC]   # met.no's shape (seen on the box)
check("  …a provider with no rain probability (met.no): the day is still said", say(cfg, "wx|tomorrow", MET),
      "Tomorrow: rain, a high of 19 and low of 11, about 4 millimetres of rain.")
check("  …and rain is said from its millimetres", say(cfg, "rain|tomorrow", MET), "Rain is forecast tomorrow, about 4 millimetres.")
check("  …no rain from its millimetres", say(cfg, "rain|today", MET), "No rain is forecast today.")
check("6 · beyond the forecast", say(cfg, "wx|wednesday"), "There's no forecast for Wednesday yet.")
check("  …the provider answered nothing", say(cfg, "wx|tomorrow", None), "There's no forecast for tomorrow yet.")

print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
