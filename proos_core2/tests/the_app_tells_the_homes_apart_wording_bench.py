"""THE APP TELLS THE HOMES APART — register 946. A SPELLING TEST (Swift cannot run here; the compile is the runner's).
Run: python3 tests/the_app_tells_the_homes_apart_wording_bench.py

Dave, 18 Oct 2026, the ProOS Pro app's sign-in with two boxes on his network, both "Home", no way to tell them apart and
no installer sign-in: "this is a professional app the app is what is going to be used 90% of the time. please get this
as a faultless process". READ: the app asked each found box whether it is new (register 903) but used the answer only
when exactly one box answered; its heading was "Welcome Home" (removed from the dashboard by Dave's ruling, 944).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, "..", "..", "appshell", "src", "ProOSOnboardingView.swift")
PASS, FAIL = 0, []


def check(name, cond):
    global PASS
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL.append(name)
        print("FAIL  " + name)


if not os.path.exists(KIT):
    print("NOTE  the app kit is not in this tree")
    sys.exit(0)
K = open(KIT, encoding="utf-8").read()
check("(spelling) every home found is asked whether it is new, and remembered per home — not one flag for the screen",
      "newBoxes: Set<String>" in K and "askIfNew(instance)" in K and "self.newBoxes.insert(key)" in K)
check("(spelling) the list says which home is the new box", 'model.isNew(pair.element)' in K and "New ProOS box · sign in with its installer login" in K)
check("(spelling) the new box goes to the top and is chosen — unless somebody chose by hand",
      "self.choices.insert(item, at: 0)" in K and "!self.pickedByHand" in K and "pickedByHand = true" in K)
check("(spelling) choosing the new box shows Pro's own new-box words, however many homes answered",
      "if newBox {\n                return \"This is a new box." in K and "newBox && choices.count == 1" not in K)
check("(spelling) no \"Welcome Home\": the heading is the chosen home's name (or New ProOS Box)",
      "Welcome Home" not in K and 'if newBox { return "New ProOS Box" }' in K and "choices[chosenIndex].locationName" in K)
check("(spelling) no \"your installer gave you your details\"", "installer gave you" not in K)
check("(spelling) still no address on screen (685)", 'detail: "On this network"' not in K and '"On this network"' in K
      and "internalOrExternalURL.absoluteString)" not in K.split("ProOSChoiceRow(")[1].split(")")[0])

print("\n%d checks passed, %d failed%s" % (PASS, len(FAIL), ("  " + repr(FAIL)) if FAIL else ""))
sys.exit(1 if FAIL else 0)
