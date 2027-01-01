"""Same text, four modes: register expectations change the score.

Run from the repo root:  python3 examples/modes.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from bolchaal import MODES, score

TEXT = ("Kal subah nau bajay class hogi aur sab students waqt par "
        "hazir honge lazmi tor par.")

print("Text: %s" % TEXT)
for mode in MODES:
    result = score(TEXT, mode=mode)
    tells = ", ".join(f["tell"] for f in result["findings"]) or "-"
    print("  %-9s %3d/100  %s" % (mode, result["score"], tells))
print("WhatsApp/caption expect chat particles; student/customer forgive more.")
