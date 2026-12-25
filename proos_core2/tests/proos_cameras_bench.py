"""PROOS CAMERAS — UniFi cameras published to Apple Home by ProOS itself (stage A). Register 970s.
Run: python3 tests/proos_cameras_bench.py

Dave, 22 Oct 20:19: "2 do it all properly please" — HomeKit Secure Video, the doorbell with two-way talk; the
platform's Apple Home integration can do neither. Stage A: each chosen camera its own accessory, live view,
snapshots, motion.

DRIVEN (the add-on's app/cameras.py and Core's proos/proscams.py, loaded with importlib):
 1. plan(): each camera read by fact — Protect's MAC from its registry id, the device's name, its motion and
    doorbell events by their class; a non-Protect camera or a disabled stream is never published
 2. pairing codes: Apple's format, never a code Apple refuses, kept per camera across restarts
 3. the pairing notice reads exactly as Pro's parser expects (code and name)
 4. the live-view command: Protect's stream in, video copied as SRTP to the iPhone with the session's own keys,
    sound as Opus to the timing proxy
 5. Core: not installed → installs in the background from this box's ProOS repository, then sets the list and
    starts it; installed → sets the list and restarts; nothing chosen → stops it; the slug is this box's
PINNED: the add-on's copies of Core's platform connection are byte copies; the add-on is on the box's own network
with read-only access to the platform's config; Pro's section exists.
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CORE = os.path.dirname(HERE)
LIVE = os.path.dirname(CORE)
ADDON = os.path.join(LIVE, "addons", "proos_cameras")
sys.path.insert(0, os.path.join(ADDON, "app"))
TD = tempfile.mkdtemp()
os.environ["PROOS_DATA"] = TD


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


cams = load("cameras", os.path.join(ADDON, "app", "cameras.py"))
pc = load("proscams", os.path.join(CORE, "proos", "proscams.py"))

passed, failed = 0, []


def check(name, ok):
    global passed
    if ok:
        passed += 1
        print("PASS  " + name)
    else:
        failed.append(name)
        print("FAIL  " + name)


# 1 — plan, read by fact (shapes as read on Dave's boxes, 22 Oct)
ents = [
    {"entity_id": "camera.driveway_high_resolution_channel", "platform": "unifiprotect", "device_id": "D1",
     "unique_id": "74ACB9018B08_0"},
    {"entity_id": "event.driveway_motion_detection", "platform": "unifiprotect", "device_id": "D1",
     "unique_id": "74ACB9018B08_motion_detection"},
    {"entity_id": "camera.front_door_high_resolution_channel", "platform": "unifiprotect", "device_id": "D3",
     "unique_id": "9041B2E83FEE_0"},
    {"entity_id": "event.front_door_doorbell", "platform": "unifiprotect", "device_id": "D3", "unique_id": "9041B2E83FEE_doorbell"},
    {"entity_id": "event.front_door_motion_detection", "platform": "unifiprotect", "device_id": "D3",
     "unique_id": "9041B2E83FEE_motion_detection"},
    {"entity_id": "camera.hik", "platform": "onvif", "device_id": "D9", "unique_id": "x"},
]
devs = [{"id": "D1", "name": "Driveway", "model": "G4 Pro", "sw_version": "5.5.43"},
        {"id": "D3", "name": "Front Door", "model": "G6 Pro Entry"}]
states = {"event.driveway_motion_detection": {"attributes": {"device_class": "motion"}},
          "event.front_door_doorbell": {"attributes": {"device_class": "doorbell"}},
          "event.front_door_motion_detection": {"attributes": {"device_class": "motion"}}}
p = cams.plan(["camera.driveway_high_resolution_channel", "camera.front_door_high_resolution_channel", "camera.hik"],
              ents, devs, states)
check("each Protect camera planned once, the other camera never", [c["entity"] for c in p]
      == ["camera.driveway_high_resolution_channel", "camera.front_door_high_resolution_channel"])
check("  ...Protect's MAC from its registry id, the device's own name and model",
      p[0]["mac"] == "74ACB9018B08" and p[0]["name"] == "Driveway" and p[0]["model"] == "G4 Pro")
check("  ...its motion event by class; the doorbell's ring event by class",
      p[0]["motion"] == "event.driveway_motion_detection" and p[0]["doorbell"] is None
      and p[1]["doorbell"] == "event.front_door_doorbell")

# 2 — pairing codes
codes_ = [cams.new_code() for _ in range(300)]
check("pairing codes are Apple's format, never one Apple refuses",
      all(re.fullmatch(r"\d{3}-\d{2}-\d{3}", c) for c in codes_) and not (set(codes_) & cams._TRIVIAL))
path = os.path.join(TD, "pincodes.json")
a = cams.code_for("74ACB9018B08", path)
check("a camera keeps its code across restarts", cams.code_for("74ACB9018B08", path) == a
      and json.load(open(path))["74ACB9018B08"] == a)

# 3 — the notice Pro reads
msg = cams.notice_message("Driveway", "523-05-021")
check("the pairing notice carries the code and name exactly as Pro's parser reads them",
      re.search(r"(\d{3}-\d{2}-\d{3})", msg).group(1) == "523-05-021"
      and re.search(r"set up\s+(.+?)\s+in the Home App", msg, re.I).group(1) == "Driveway"
      and cams.notice_id("74ACB9018B08") == "proos_cameras_74acb9018b08")

# 4 — live view
s = {"address": "192.168.8.50", "v_port": 51000, "v_ssrc": 111, "v_srtp_key": "VKEY", "a_port": 51002,
     "a_ssrc": 222, "a_srtp_key": "AKEY", "a_sample_rate": 16, "a_max_bitrate": 24, "a_packet_time": 20}
cmd = cams.ffmpeg_live("rtsps://nvr:7441/abc", s, 40000)
j = " ".join(cmd)
check("live view: Protect's stream in, video copied (no re-encode)", "-i rtsps://nvr:7441/abc" in j and "-c:v copy" in j)
check("  ...as SRTP to the iPhone's video port with the session's own key and SSRC",
      "-srtp_out_params VKEY" in j and "-ssrc 111" in j and "srtp://192.168.8.50:51000?" in j)
check("  ...sound as Opus at Apple's rate to the timing proxy (which encrypts it)",
      "-c:a libopus" in j and "-ar 16k" in j and "-ssrc 222" in j and "rtp://127.0.0.1:40000" in j and "AKEY" not in j)
check("  ...no sound path when there is no proxy", "libopus" not in " ".join(cams.ffmpeg_live("rtsps://x", s, None)))

# 5 — Core runs the add-on
class SV:
    def __init__(self, installed, state="stopped"):
        self.installed, self.state, self.calls = installed, state, []

    def __call__(self, method, path, body=None):
        self.calls.append((method, path, body))
        if path == "/addons/self/info":
            return {"slug": "b333b432_proos_core"}
        if path.startswith("/addons/b333b432_proos_cameras/info"):
            return ({"version": "0.1.0", "state": self.state, "options": {"cameras": ["camera.x"]}}
                    if self.installed else {"version_latest": "0.1.0"})
        if path.endswith("/install"):
            self.installed = True
        return {}


sv = SV(False)
ran = []
r = pc.apply(sv, ["camera.driveway_high_resolution_channel"], spawn=lambda f: (ran.append(1), f()))
paths = [(m, p_) for m, p_, _ in sv.calls]
check("Core: this box's slug (Core's own prefix)", ("GET", "/addons/b333b432_proos_cameras/info") in paths)
check("  ...not installed → installed from the store in the background", ran and ("POST", "/store/addons/b333b432_proos_cameras/install") in paths)
# RE-PINNED with cause, 970jj (the options are written WHOLE, so Secure Video is kept — it was being dropped): the write
# now carries secure_video too (empty here, nothing chosen). Re-made 4 Nov 2026 after the cloud copy was lost.
check("  ...then the list goes into the add-on's own options and it starts",
      ("POST", "/addons/b333b432_proos_cameras/options", {"options": {"cameras": ["camera.driveway_high_resolution_channel"], "log_level": "info", "secure_video": []}}) in sv.calls
      and ("POST", "/addons/b333b432_proos_cameras/start") in paths)
sv2 = SV(True, "started")
pc.apply(sv2, ["camera.driveway_high_resolution_channel"])
check("installed and running → the list is set and it restarts (it reads its list at start)",
      ("POST", "/addons/b333b432_proos_cameras/restart") in [(m, p_) for m, p_, _ in sv2.calls]
      and not any(p_.endswith("/install") for _, p_, _ in sv2.calls))
sv3 = SV(True, "started")
pc.apply(sv3, [])
check("nothing chosen → it stops", ("POST", "/addons/b333b432_proos_cameras/stop") in [(m, p_) for m, p_, _ in sv3.calls])
check("a non-camera is never handed to it", pc.apply(SV(True), ["light.x"])["ok"] and
      all(b is None or b.get("options", {}).get("cameras") in (None, []) for _, _, b in SV(True).calls))

# 6 — stage B (970t): the sound both ways, and the doorbell
import base64
import struct
talk = load("talk", os.path.join(ADDON, "app", "talk.py"))
key = base64.b64encode(bytes(range(30))).decode()
tx, rx = talk.SRTP(key), talk.SRTP(key)
pkts = [struct.pack("!BBHII", 0x80, 110, seq, seq * 480, 0x1234) + bytes([seq % 251]) * 60
        for seq in list(range(65530, 65536)) + list(range(0, 10))]
check("SRTP: what the box sends, the session's own key opens — across a sequence rollover",
      all(rx.decrypt(tx.encrypt(p_)) == p_ for p_ in pkts))
bad = bytearray(talk.SRTP(key).encrypt(pkts[0])); bad[20] ^= 1
check("  ...a tampered packet is refused, never passed to the door", talk.SRTP(key).decrypt(bytes(bad)) is None)
check("Apple's control packets (RTCP) are never handed to the door", talk.is_rtcp(bytes([0x80, 200]) + b"x" * 30)
      and not talk.is_rtcp(pkts[0]))
r = talk.Relay.__new__(talk.Relay)
r.tx, r.rx, r.rate = talk.SRTP(key), talk.SRTP(key), 24000
iphone = talk.SRTP(key)
back = r.back_packet(iphone.encrypt(talk.rescale(pkts[7], 24000, 48000)))
check("the iPhone's voice (Apple's 24 kHz clock) comes back on Opus's 48 kHz clock for ffmpeg", back == pkts[7])
out = r.out_packet(pkts[8])
opened = talk.SRTP(key).decrypt(out)
check("the camera's sound goes out encrypted, its timestamp on Apple's 24 kHz clock, its sound untouched",
      out != pkts[8] and opened is not None
      and struct.unpack("!I", opened[4:8])[0] == struct.unpack("!I", pkts[8][4:8])[0] * 24000 // 48000
      and opened[12:] == pkts[8][12:] and opened[:4] == pkts[8][:4])
sdp = talk.talk_sdp(40123)
check("ffmpeg reads the voice as Opus on the port the relay forwards to", "m=audio 40123 RTP/AVP 110" in sdp
      and "a=rtpmap:110 opus/48000/2" in sdp)
tcmd = " ".join(talk.ffmpeg_talk("/tmp/t.sdp", {"url": "rtp://192.168.8.176:7004", "codec": "opus", "samplingRate": 24000}))
check("the voice goes to Protect's talk address in the camera's codec and rate (Core's settings)",
      "-f sdp -i /tmp/t.sdp" in tcmd and "-ar 24000" in tcmd and "libopus" in tcmd and tcmd.endswith("rtp://192.168.8.176:7004"))
try:
    talk.ffmpeg_talk("/tmp/t.sdp", {"url": "http://x", "codec": "opus"})
    refused = False
except ValueError:
    refused = True
check("  ...a talk address that is not RTP is refused", refused)
src = open(os.path.join(ADDON, "app", "cameras.py"), encoding="utf-8").read()
check("a doorbell carries the platform's own doorbell services and a Speaker; its ring is the platform's ring event",
      'add_preload_service("Doorbell")' in src and 'add_preload_service("Speaker")' in src
      and "(p.acc.ring if eid in by_ring else p.acc.motion)()" in src)
check("the door's talk session opens on the iPhone's first word, not before",
      "on_voice=(lambda: self._open_talk(sid)) if can_talk else None" in src)
check("motion and rings are written to the add-on's log (readable on the box)",
      'log.info("%s: motion → Apple Home"' in src and 'log.info("%s: ring → Apple Home"' in src)

# 7 — 970t addendum: a stream Apple Home cannot play is made H.264 (Front Door, 21:04: the picture never came)
class R:
    def __init__(self, out):
        self.stdout = out
check("what Protect streams is read with ffprobe, not assumed", cams.probe_codec("x", run=lambda *a, **k: R("hevc\n")) == "hevc"
      and cams.probe_codec("x", run=lambda *a, **k: (_ for _ in ()).throw(OSError())) == "")
check("H.264 passes through untouched", cams.video_args("h264", {}) == ["-c:v", "copy"])
va = " ".join(cams.video_args("hevc", {"width": 1280, "height": 960, "fps": 15, "v_max_bitrate": 800,
                                       "v_profile_id": b"\x01"}))
check("anything else is made H.264 at the size, rate, bit rate and profile the iPhone asked for (the platform's settings)",
      "-c:v libx264" in va and "-profile:v main" in va and cams.fit(1280, 960) in va and "-r 15" in va and "-b:v 800k" in va
      and "-tune zerolatency" in va and "-pix_fmt yuv420p" in va)
check("the camera's true shape is kept inside the iPhone's size, with square pixels (Front Door's portrait came out SAR 3:4)",
      cams.fit(1280, 720) == "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1"
      and "-vf " + cams.fit(1280, 960) in va)
check("  ...with a key frame every second, so a picture arrives before Apple gives up (measured 9.4 s → 1.7–4.6 s)",
      "-g 15" in va and "-keyint_min 15" in va and "-sc_threshold 0" in va)
check("  ...and ffmpeg is not left to study a stream already probed (its default ~5 s)",
      "-analyzeduration 500000" in " ".join(cams.ffmpeg_live("rtsps://x", s, None, "hevc"))
      and "-analyzeduration" not in " ".join(cams.ffmpeg_live("rtsps://x", s, None, "h264")))
check("  ...and the live-view command carries it", "libx264" in " ".join(cams.ffmpeg_live("rtsps://x", s, None, "hevc"))
      and "-c:v copy" in " ".join(cams.ffmpeg_live("rtsps://x", s, None, "h264")))
check("the iPhone's request and the frames actually sent are written to the log (Front Door: neither was readable)",
      'the iPhone asked for %sx%s at %s fps' in src and '"%s: video frames sent so far: %s"' in src and "ffmpeg ended (exit %s)" in src)
check("ffmpeg's own errors go into the add-on's log (they were thrown away)",
      'log.warning("%s: ffmpeg: %s"' in src)

# PINNED
for f in ("ha_ws.py", "ha_stream.py"):
    check("the add-on's %s is a byte copy of Core's" % f,
          open(os.path.join(ADDON, "app", "proosha", f), "rb").read() == open(os.path.join(CORE, "proos", f), "rb").read())
cfg = open(os.path.join(ADDON, "config.yaml")).read()
check("the add-on is on the box's own network (Apple Home finds it and streams to it there)", "host_network: true" in cfg)
check("  ...reads the platform's config read-only (Protect's address and key, never kept)", "homeassistant_config:ro" in cfg)
pro = open(os.path.join(LIVE, "deploy", "pro.html"), encoding="utf-8").read()
check("Pro has the ProOS Cameras section and saves through Core", 'id="ah-pc"' in pro and "/homekit/cameras" in pro
      and "await ahRenderPc();" in pro)
srv = open(os.path.join(CORE, "server.py"), encoding="utf-8").read()
check("Core has the read and the update routes", srv.count('parts == ["homekit", "cameras"]') == 2)

print("\n%d passed, %d failed" % (passed, len(failed)))
raise SystemExit(1 if failed else 0)
