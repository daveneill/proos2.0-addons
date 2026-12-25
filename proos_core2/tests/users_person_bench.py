"""
A homeowner is a person — run: python3 tests/users_person_bench.py

12 Sep 2026 (register 429), stage M3 of the memory plan. Pro Assist keeps
memory per LOGIN and that is right: the product's model is one login per
household member. But creating a homeowner made a login and nothing else —
the person record only appeared later if a picture or tracker was set. Now
the person is made with the login, idempotently, and the Users page tells
the installer why: one login per person.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proos import users                                          # noqa: E402

PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


class FakeWS:
    """The four platform calls create_user makes, recorded."""
    def __init__(self, people=None):
        self.calls = []
        self.people = list(people or [])
    def __call__(self, cmd, **kw):
        self.calls.append((cmd, kw))
        if cmd == "config/auth/create":
            return {"user": {"id": "u-new"}}
        if cmd == "config/auth_provider/homeassistant/create":
            return {}
        if cmd == "person/list":
            return {"storage": self.people, "config": []}
        if cmd == "person/create":
            self.people.append({"id": "p-new", "name": kw.get("name"), "user_id": kw.get("user_id")})
            return {"id": "p-new"}
        return {}


ws = FakeWS()
out = users.create_user(ws, name="Sam", role="homeowner", password="x")
made = [c for c in ws.calls if c[0] == "person/create"]
check("creating a homeowner creates their person, in the same act",
      len(made) == 1 and made[0][1]["name"] == "Sam" and made[0][1]["user_id"] == "u-new")
check("…with no tracker yet — that is attached later, when the app reports one",
      made[0][1].get("device_trackers") == [])
check("…and the result carries the person id", out.get("person_id") == "p-new")

ws2 = FakeWS(people=[{"id": "p-old", "name": "Sam", "user_id": "u-new"}])
out2 = users.create_user(ws2, name="Sam", role="homeowner", password="x")
check("idempotent: a login that already has a person gets no second one",
      not [c for c in ws2.calls if c[0] == "person/create"] and out2.get("person_id") == "p-old")

ws3 = FakeWS()
users.create_user(ws3, name="Pro", role="pro", password="x")
check("an installer login makes no person — a person is a member of the household",
      not [c for c in ws3.calls if c[0] == "person/create"])
ws5 = FakeWS()
users.create_user(ws5, name="Kid", role="user", password="x")
check("…and it is the household GROUP that decides, not the role's name — 'user' gets one too",
      len([c for c in ws5.calls if c[0] == "person/create"]) == 1)


class FailingWS(FakeWS):
    def __call__(self, cmd, **kw):
        if cmd == "person/create":
            raise RuntimeError("no")
        return super().__call__(cmd, **kw)


out4 = users.create_user(FailingWS(), name="Sam", role="homeowner", password="x")
check("a person that cannot be made never fails the login that was just created",
      out4.get("user_id") == "u-new" and out4.get("person_id") is None)

PRO = open(os.path.join(os.path.dirname(__file__), "..", "apps", "pro.html"), encoding="utf-8").read()
# 1459 — PIN REWRITTEN (Dave, 22 Nov: Pro's explanations cut): the page no longer explains it; the rule stays (below, and above)
check("the Users page no longer explains one login per person",
      "remembers each person separately" not in PRO)
check("…and no longer suggests a shared household login", 'placeholder="e.g. Smith Family"' not in PRO)

print(f"\n{PASS} checks passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
