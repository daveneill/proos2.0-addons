"""A SPEAKER'S MUSIC KEEPS WORKING WHEN THE NETWORK FORGETS ITS ADDRESS — register 799.
Run: python3 tests/speaker_keeps_its_address_bench.py

Read on the box (796, 12 Oct 2026 17:58): the UniFi integration was stuck after a power cut, the platform's tracker held
no address for any Sonos, and every room's music stopped — though the speakers were on the network. Dave 18:06: "go on
both". DRIVEN: the real speakermusic.connect with the platform and the speaker stood in, in the shapes read on the box
(the device record's ('sonos', 'RINCON_38420B2724D401400'); the speaker's own uid). A real outage is a MANUAL GATE.
"""
import os
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_addr_")

from proos import speakermusic as S  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


OFFICE = "RINCON_38420B2724D401400"
AT = {}          # ip -> the uid of the speaker answering there (absent = silent)


class Speaker:
    def __init__(self, ip):
        self.ip = ip
        self.group = None

    @property
    def uid(self):
        if self.ip not in AT:
            raise OSError("no answer")
        return AT[self.ip]


soco = types.ModuleType("soco")
soco.SoCo = Speaker
cfg = types.ModuleType("soco.config")
soco.config = cfg
sys.modules["soco"] = soco
sys.modules["soco.config"] = cfg
S.soco_ready = lambda: (True, None)
S.box_address = lambda ni: "192.168.8.20"
S.listener_port = lambda ev: None
S.soco_events = lambda: None
S.knock = lambda ip: ((True, None) if ip in AT else (False, "ConnectionRefusedError"))   # register 879: the one knock, stood in

TRACKER = {"ip": "192.168.8.43"}


class Client:
    def render_template(self, tpl):
        if "identifiers" in tpl:
            return OFFICE
        return TRACKER["ip"]


C = Client()
E = "media_player.office_office"


def connect():
    try:
        return S.connect(C, {}, E), None
    except S.SpeakerMusicError as e:
        return None, str(e)


# 1 · the platform's address answers with the right speaker → used, and kept
AT["192.168.8.43"] = OFFICE
sp, err = connect()
check("1 · the platform's tracker address is used when it has one", (sp.ip, err), ("192.168.8.43", None))
check("1 · …and since the speaker answered with its OWN id there, the address is kept", S.remembered_address(E), "192.168.8.43")

# 2 · tracker forgets (controller stuck) → the confirmed address is tried and works
TRACKER["ip"] = ""
sp, err = connect()
check("2 · the network forgot the speaker → the last address it answered at is tried, and the same speaker answers → music works",
      (sp and sp.ip, err), ("192.168.8.43", None))

# 3 · from memory but silent → said, not guessed
del AT["192.168.8.43"]
sp, err = connect()
check("3 · from memory but the speaker no longer answers there → refused, saying so", (sp, "no longer answers at 192.168.8.43" in (err or "")), (None, True))

# 4 · from memory but a different speaker answers → refused
AT["192.168.8.43"] = "RINCON_7828CAF6F79001400"
sp, err = connect()
check("4 · from memory but a DIFFERENT speaker answers there → refused, never played on the wrong room",
      (sp, "a different speaker now answers at 192.168.8.43" in (err or "")), (None, True))

# 5 · the platform's address always wins, and a moved speaker updates the memory
TRACKER["ip"] = "192.168.8.77"
AT["192.168.8.77"] = OFFICE
sp, err = connect()
check("5 · the platform's address wins whenever it has one; the new confirmed address replaces the old",
      (sp.ip, S.remembered_address(E)), ("192.168.8.77", "192.168.8.77"))

# 6 · the tracker's address answers with a different speaker → not kept (old behaviour otherwise unchanged)
TRACKER["ip"] = "192.168.8.99"
AT["192.168.8.99"] = "RINCON_38420B269D1101400"
sp, err = connect()
check("6 · an address where some OTHER speaker answers is never kept", S.remembered_address(E), "192.168.8.77")

# 7 · nothing anywhere → the old words
S._addresses_path_backup = S.ADDRESSES_PATH
S.ADDRESSES_PATH = os.path.join(os.environ["PROOS_DATA_DIR"], "none.json")
TRACKER["ip"] = ""
sp, err = connect()
check("7 · no address from the platform and none confirmed → the same words as before", err, "the network doesn't report an address for this speaker")
S.ADDRESSES_PATH = S._addresses_path_backup

# 8 · the device record is read, not guessed
check("8 · the speaker's id is read from the platform's device record (sonos identifier)",
      "identifiers" in S.SPEAKER_ID_TEMPLATE and "'sonos'" in S.SPEAKER_ID_TEMPLATE, True)


class NoId(Client):
    def render_template(self, tpl):
        return "" if "identifiers" in tpl else ""


AT["192.168.8.77"] = OFFICE
try:
    S.connect(NoId(), {}, E)
    r = "played"
except S.SpeakerMusicError as e:
    r = "refused"
check("8 · from memory with no id on the platform's record to check against → refused (never unconfirmed)", r, "refused")

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
