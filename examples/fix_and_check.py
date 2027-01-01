"""Fix a stiff caption, then gate it with check() before posting.

Run from the repo root:  python3 examples/fix_and_check.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from bolchaal import check, fix

CAPTION = (
    "Aaj ke is khaas mauqay par, hum aap ko dil ki gehraiyon se "
    "mubarakbaad pesh karte hain. Umeed hai ke ye din aap ke liye "
    "khushiyon aur kamyabiyon se bharpoor hoga."
)

before = check(CAPTION, mode="caption")
print("Before: %d/100 — %s" % (before["score"], "PASS" if before["passed"] else "FAIL"))

fixed = fix(CAPTION, mode="caption")
print("Fixed:  %s" % fixed["text"])
for suggestion in fixed["suggestions"]:
    print("  suggestion: %s" % suggestion)

after = check(fixed["text"], mode="caption")
print("After:  %d/100 — %s (bar %d)" % (
    after["score"], "PASS" if after["passed"] else "FAIL", after["maximum"]))
