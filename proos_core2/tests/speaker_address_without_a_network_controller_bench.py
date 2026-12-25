"""
A SPEAKER'S ADDRESS WITHOUT A NETWORK CONTROLLER — register 931.
run: python3 tests/speaker_address_without_a_network_controller_bench.py

Dave, 17 Oct 2026 22:25 (photo of the G-Flip panel, Music › Study): "This speaker's music services couldn't be
reached — the network doesn't report an address for this speaker". Read on the G-Flip master: 0 device_tracker
entities (no network controller in that home), while the platform's own Sonos integration records every
speaker's address as its device's configuration_url (Study http://192.168.8.13:1400/support/review). Dave 22:29:
"Yes" to: the integration's record first, the controller second, the last confirmed address third.

DRIVEN: speakermusic.speaker_address and speakermusic.connect with the platform's template answers stood in
(what the platform would render for each question), the speaker's knock and the speaker library stood in.
Fails on 1.0.979 (only the controller's tracker was read).
"""
import os
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_spaddr_")
from proos import speakermusic as S                              # noqa: E402

S.ADDRESSES_PATH = os.path.join(os.environ["PROOS_DATA_DIR"], "speaker_addresses.json")
PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


class Platform:
    """Answers each template as the platform would, from a record of the speaker."""
    def __init__(self, url="", tracker_ip="", rincon="RINCON_STUDY01400"):
        self.url, self.tracker_ip, self.rincon, self.asked = url, tracker_ip, rincon, []

    def render_template(self, t):
        self.asked.append(t)
        if "configuration_url" in t:
            return self.url
        if "device_tracker" in t:
            return self.tracker_ip
        if "identifiers" in t:
            return self.rincon
        return ""


ENT = "media_player.study_study"
# 1 · the G-Flip: no controller, the integration knows
p = Platform(url="http://192.168.8.13:1400/support/review", tracker_ip="")
check("no network controller (0 trackers), the speaker's own integration record → its address (the G-Flip, Study)",
      S.speaker_address(p, ENT) == "192.168.8.13")
check("…asked for exactly that speaker's device record", "'" + ENT + "'" in p.asked[0] and "configuration_url" in p.asked[0])
check("…and the controller is not asked when the integration already said", len(p.asked) == 1)
# 2 · Dave's house box: both know — the integration's record is used
p = Platform(url="http://192.168.8.13:1400/support/review", tracker_ip="192.168.8.13")
check("both know (Dave's house box) → the integration's record", S.speaker_address(p, ENT) == "192.168.8.13")
# 3 · an integration that records no address (another brand) → the controller, as before
p = Platform(url="", tracker_ip="192.168.8.50")
check("the integration records no address → the controller's tracker, exactly as before (register 741)",
      S.speaker_address(p, ENT) == "192.168.8.50" and "device_tracker" in p.asked[-1])
for odd in ("homeassistant://config", "/support/review", "not a url", "http://"):
    p = Platform(url=odd, tracker_ip="")
    check("a record that is not a usable web address (%r) is not taken for an address" % odd, S.speaker_address(p, ENT) is None)
p = Platform(url="https://sonos-office.local:1443/x", tracker_ip="")
check("a named host is kept as named (the speaker's knock still checks it)", S.speaker_address(p, ENT) == "sonos-office.local")
p = Platform(url="", tracker_ip="")
check("neither knows → None, never a guess", S.speaker_address(p, ENT) is None)

# 4 · through connect(): the address is still knocked on and the speaker's own id confirmed
KNOCKED = []
S.soco_ready = lambda: (True, None)
S.knock = lambda ip: (KNOCKED.append(ip) or (True, None))
S.soco_events = lambda: None
S.listener_port = lambda ev: None


class _Sp:
    def __init__(self, ip, uid):
        self.ip_address, self.uid = ip, uid
        self.group = types.SimpleNamespace(coordinator=self)


soco = types.ModuleType("soco")
soco.SoCo = lambda ip: _Sp(ip, "RINCON_STUDY01400")
soco_config = types.ModuleType("soco.config")
soco.config = soco_config
sys.modules["soco"], sys.modules["soco.config"] = soco, soco_config
NET = {"interfaces": [{"primary": True, "ipv4": {"address": ["192.168.8.120/24"]}}]}
p = Platform(url="http://192.168.8.13:1400/support/review", tracker_ip="")
try:
    sp = S.connect(p, NET, ENT)
    got = getattr(sp, "ip_address", None)
except S.SpeakerMusicError as e:
    got = "refused: %s" % e
check("connect() on the G-Flip reaches Study at the integration's address — the 22:25 message cannot recur",
      got == "192.168.8.13")
check("…the speaker's control port was knocked on first", KNOCKED[-1:] == ["192.168.8.13"])
check("…and the speaker's own id matched the platform's record, so the address is kept for a later blip (799)",
      S.remembered_address(ENT) == "192.168.8.13")
p = Platform(url="", tracker_ip="")
S.knock = lambda ip: (False, "ConnectionRefusedError")
try:
    S._addresses_cache = None
    os.remove(S.ADDRESSES_PATH)
except OSError:
    pass
try:
    S.connect(p, NET, ENT)
    msg = ""
except S.SpeakerMusicError as e:
    msg = str(e)
check("nobody knows and nothing remembered → the honest words, unchanged", msg == "the network doesn't report an address for this speaker")

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
