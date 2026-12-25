"""
Scene-photo image model bench — run: python3 tests/scenephotos_model_bench.py

Job (6 Aug): OpenAI is retiring the image models under ProOS's feet —
`dall-e-3` retired 12 May 2026, `gpt-image-1` deprecates 23 Oct 2026 — and the
durable successor is `gpt-image-2` (same v1/images/generations endpoint, flexible
sizes). This pins the model choice and the fallback discipline so a future
retirement is caught here, not in a home whose scene pictures silently stop
generating.
"""
import io
import os
import sys
import urllib.error

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import scenephotos                                   # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


models = [m for m, _ in scenephotos._MODEL_ATTEMPTS]

# 1. The durable model is the PRIMARY.
check("primary model is gpt-image-2", models[0] == "gpt-image-2")
# 2. gpt-image-1 kept as the interim fallback (works until 23 Oct 2026).
check("gpt-image-1 kept as fallback", "gpt-image-1" in models[1:])
# 3. The retired dall-e models are GONE (dall-e-3 retired 12 May 2026).
check("no retired dall-e model", not any("dall-e" in m for m in models))
# 4. Landscape size preserved for the scene cards.
check("primary requests a landscape size",
      scenephotos._MODEL_ATTEMPTS[0][1] == "1536x1024")

# 5. No key -> honest error, no call.
png, err = scenephotos.generate("a prompt", "")
check("no key -> ('no image key')", png is None and err == "no image key")


# ── fallback discipline (monkeypatch the single-call helper) ─────────────────
_calls = []
_orig = scenephotos._one_image


def _mk_http(code, body):
    return urllib.error.HTTPError("http://x", code, "err", {},
                                  io.BytesIO(body.encode("utf-8")))


# 6. Primary model-not-found -> advance to the fallback, succeed there.
def fake_advance(model, prompt, size, api_key):
    _calls.append(model)
    if model == "gpt-image-2":
        raise _mk_http(404, '{"error":{"message":"The model gpt-image-2 does not exist"}}')
    return b"PNGDATA", None


scenephotos._one_image = fake_advance
_calls.clear()
png, err = scenephotos.generate("prompt", "key")
check("model-not-found on primary -> falls back", png == b"PNGDATA" and err is None)
check("fallback actually tried gpt-image-1", _calls == ["gpt-image-2", "gpt-image-1"])

# 7. A REAL error on the primary (content/auth) does NOT waste the fallback.
def fake_real_error(model, prompt, size, api_key):
    _calls.append(model)
    raise _mk_http(400, '{"error":{"message":"content policy violation"}}')


scenephotos._one_image = fake_real_error
_calls.clear()
png, err = scenephotos.generate("prompt", "key")
check("real error surfaces, no pointless fallback", png is None and _calls == ["gpt-image-2"])

# 8. Success on the primary returns immediately (fallback never called).
def fake_ok(model, prompt, size, api_key):
    _calls.append(model)
    return b"OKPNG", None


scenephotos._one_image = fake_ok
_calls.clear()
png, err = scenephotos.generate("prompt", "key")
check("primary success -> returns at once", png == b"OKPNG" and _calls == ["gpt-image-2"])

scenephotos._one_image = _orig  # restore

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
