"""WHAT THE SPEAKER LISTS FOR A SERVICE — register 1821.
Run: python3 tests/speaker_service_listing_bench.py

Dave, 9 Dec 2026: "Sonos has art for all services" … 18:35 "And any service added to Sonos" … "Go".
Core asks the speaker for its list of services (ListAvailableServices) and has kept only each one's number and name.
Where a service's logo is served is NOT known (Sonos's developer page names no address; the Mac cannot reach the
speakers). So this build only READS: Core passes on everything the speaker lists for ONE service, and what that
service's own presentation map says, so the logo's place can be seen on his box. Nothing is played or changed,
and no logo address is guessed.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import tempfile  # noqa: E402
os.environ["PROOS_DATA_DIR"] = tempfile.mkdtemp(prefix="proos_lst_")
from proos import speakermusic as S  # noqa: E402

PASS, FAIL = 0, []


def check(name, got, want=True):
    global PASS
    if got == want:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name + "  got " + repr(got)[:300])


XML = ('<Services SchemaVersion="1">'
       '<Service Id="303" Name="A Radio" Version="1.1" Uri="https://a.example/smapi" SecureUri="https://a.example/smapi" '
       'ContainerType="MService" Capabilities="513" Extra="kept"><Policy Auth="Anonymous" PollInterval="0"/>'
       '<Presentation><Strings Version="3" Uri="https://a.example/strings.xml"/>'
       '<PresentationMap Version="7" Uri="https://a.example/pmap.xml"/></Presentation><Manifest Version="2" Uri="https://a.example/m.json"/></Service>'
       '<Service Id="12" Name="Other" Uri="https://b.example/x"/></Services>')

check("the page can be told what the speaker lists for a service", hasattr(S, "parse_service_listing"))
if not hasattr(S, "parse_service_listing"):
    print("\n%d passed, %d failed" % (PASS, len(FAIL)))
    sys.exit(1)
got = S.parse_service_listing(XML, 303)
check("every attribute the speaker gives is passed on, none dropped", got and got["attrs"],
      {"Id": "303", "Name": "A Radio", "Version": "1.1", "Uri": "https://a.example/smapi", "SecureUri": "https://a.example/smapi",
       "ContainerType": "MService", "Capabilities": "513", "Extra": "kept"})
check("… and everything under it, however deep, in the speaker's order",
      [(c["tag"], c["attrs"], [(g["tag"], g["attrs"].get("Uri")) for g in c["children"]]) for c in got["children"]],
      [("Policy", {"Auth": "Anonymous", "PollInterval": "0"}, []),
       ("Presentation", {}, [("Strings", "https://a.example/strings.xml"), ("PresentationMap", "https://a.example/pmap.xml")]),
       ("Manifest", {"Version": "2", "Uri": "https://a.example/m.json"}, [])])
check("only the service asked for", S.parse_service_listing(XML, 12)["attrs"]["Name"], "Other")
check("a service the speaker does not list: None, not an error", S.parse_service_listing(XML, 999), None)
check("a list that cannot be read: None, not an error", [S.parse_service_listing("<broken", 303), S.parse_service_listing("", 303), S.parse_service_listing(None, 303)], [None, None, None])
check("the addresses it names to look at are found wherever they sit", S.listing_links(got),
      [("Strings", "https://a.example/strings.xml"), ("PresentationMap", "https://a.example/pmap.xml"), ("Manifest", "https://a.example/m.json")])


class _MS:
    def ListAvailableServices(self):
        return {"AvailableServiceDescriptorList": XML}


class _SP:
    household_id = "HH1"
    musicServices = _MS()


asked = []


def fetch(url):
    asked.append(url)
    if "pmap" in url:
        return "<PresentationMap>" + "x" * 9000 + "</PresentationMap>"
    raise OSError("no route")


r = S.service_listing(_SP(), 303, fetch=fetch)
check("the answer names the service and carries the listing", [r["service_id"], r["listed"]["attrs"]["Name"]], [303, "A Radio"])
check("each address the listing names is read once, in order", asked, ["https://a.example/strings.xml", "https://a.example/pmap.xml", "https://a.example/m.json"])
by = {d["what"]: d for d in r["documents"]}
check("a long document is cut to a size that can be sent, and says how long it was", [len(by["PresentationMap"]["text"]), by["PresentationMap"]["length"]], [8000, 9035])
check("a document that could not be read says why — it does not stop the rest", [by["Strings"].get("text"), "no route" in by["Strings"]["error"], "text" in by["PresentationMap"]], [None, True, True])
check("a service the speaker does not list answers plainly", S.service_listing(_SP(), 999, fetch=fetch), {"service_id": 999, "listed": None, "documents": []})
check("only http(s) addresses are ever read", S.service_listing(type("X", (), {"household_id": "H2", "musicServices": type("M", (), {"ListAvailableServices": lambda self: {"AvailableServiceDescriptorList": '<Services><Service Id="1" Name="n"><Presentation><Strings Uri="file:///etc/passwd"/></Presentation></Service></Services>'}})()})(), 1, fetch=fetch)["documents"],
      [{"what": "Strings", "url": "file:///etc/passwd", "error": "not a web address — not read"}])
SRV = open(os.path.join(HERE, "..", "server.py"), encoding="utf-8").read()
check("Core answers it at its own address, for a speaker and a service number", 'if parts == ["speakers", "music", "listing"]:' in SRV and "_spm.service_listing(_sp, int(_sid))" in SRV)
check("it is a read: it sits with the other reads, under the same sign-in", SRV.index('if parts == ["speakers", "music", "listing"]:') > SRV.index('if parts == ["speakers", "music", "queue"]:'))
print("\n%d passed, %d failed" % (PASS, len(FAIL)))
sys.exit(1 if FAIL else 0)
