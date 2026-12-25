"""THE BOX'S NETWORK NAME — register 826 (Dave 13 Oct 14:13 "go").
Run: python3 tests/box_name_bench.py

DRIVEN: the real boxname module with the Supervisor stood in (its /host/info and /host/options shapes), and the provisioning flag
written here the way provisioning writes it. A real rename on the box is a MANUAL GATE (Dave presses Rename in Pro).
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_box_")

from proos import provision  # noqa: E402
provision.FLAG_PATH = os.path.join(os.environ["PROOS_DATA_DIR"], "provisioned.json")
from proos import boxname as B  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  wanted %r got %r" % (want, got))


HOST = {"hostname": "homeassistant"}
SENT = []


def info(path):
    return dict(HOST) if path == "/host/info" else {}


def req(method, path, body):
    SENT.append((method, path, body))
    HOST["hostname"] = body["hostname"]


with open(provision.FLAG_PATH, "w") as fh:
    json.dump({"provisioned": True, "site_id": "a3bb2e66020c4445b06db5115a358153", "hostname": "proos-a3bb2e66"}, fh)

st = B.status(info)
check("1 · the box's current network name and its own proos-<id> (from provisioning's record)", st,
      {"name": "homeassistant", "suggested": "proos-a3bb2e66"})
with open(provision.FLAG_PATH, "w") as fh:
    json.dump({"provisioned": True, "site_id": "a3bb2e66020c4445b06db5115a358153"}, fh)
check("1 · no name in the record → built from the site id the same way provisioning builds it", B.suggested(), "proos-a3bb2e66")

check("2 · valid network names", [B.valid(n) for n in ("proos-a3bb2e66", "proos-dave", "box1")], [True, True, True])
check("2 · invalid ones", [B.valid(n) for n in ("-proos", "proos-", "pro os", "proos_dave", "x" * 64, "")], [False] * 6)

r = B.rename("Proos-A3BB2E66", info, req)
check("3 · rename asks the system manager (the platform's own call), lower-cased, and reports it only once the box says so",
      [r["ok"], SENT[-1], HOST["hostname"], r["was"]], [True, ("POST", "/host/options", {"hostname": "proos-a3bb2e66"}), "proos-a3bb2e66",
                                                       "homeassistant"])
check("3 · the words say what changes for anything that used the old name", "homeassistant.local needs the new name" in r["words"], True)
n = len(SENT)
check("3 · already that name → nothing sent", [B.rename("proos-a3bb2e66", info, req)["ok"], len(SENT)], [False, n])
check("3 · an invalid name → refused in plain words, nothing sent", [B.rename("bad name", info, req)["ok"], len(SENT)], [False, n])


def refuse(method, path, body):
    raise RuntimeError("Host options not supported")


r = B.rename("proos-other", info, refuse)
check("4 · the system manager refuses → its own words, the name unchanged", [r["ok"], "not supported" in r["words"], HOST["hostname"]],
      [False, True, "proos-a3bb2e66"])


def ignored(method, path, body):
    SENT.append(body)


r = B.rename("proos-other", info, ignored)
check("4 · accepted but the box still reports the old name → NOT said to be renamed", [r["ok"], "still reports proos-a3bb2e66" in r["words"]],
      [False, True])

src = open(os.path.join(ROOT, "server.py"), encoding="utf-8").read()
check("5 · Core serves it to developers only (the tech gate), and journals a rename",
      ['parts == ["sysadmin", "boxname"]' in src, '"box_name"' in src], [True, True])

print("\n%d checks passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
