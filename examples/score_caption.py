"""Score a stiff AI caption and print every named tell.

Run from the repo root:  python3 examples/score_caption.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from bolchaal import score, verdict

CAPTION = (
    "Aaj ke is khaas mauqay par, hum aap ko dil ki gehraiyon se "
    "mubarakbaad pesh karte hain. Umeed hai ke ye din aap ke liye "
    "khushiyon aur kamyabiyon se bharpoor hoga."
)

result = score(CAPTION, mode="caption")
print("AI-tell: %d/100 — %s" % (result["score"], verdict(result["score"])))
for finding in result["findings"]:
    evidence = ", ".join(finding["evidence"]) or "-"
    print("  +%d %s [%s]" % (finding["points"], finding["tell"], evidence))
    print("      fix: %s" % finding["fix"])
