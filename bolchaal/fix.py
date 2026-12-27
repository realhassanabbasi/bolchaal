"""Rule-based naturalizer: stiff phrase -> how people actually type.

Deterministic replacements from data/tells.json, longest phrase first.
This is v0.1 rules, not an LLM rewrite — it fixes the known stiff
phrases and tells you what to add by hand (particles, voice).
"""
import json
import re
from pathlib import Path

_DATA = json.loads((Path(__file__).parent / "data" / "tells.json").read_text(encoding="utf-8"))
_REPLACEMENTS = sorted(
    _DATA["replacements"].items(), key=lambda kv: -len(kv[0])
)

_PARTICLE_SUGGESTIONS = {
    "whatsapp": ["yaar", "bhai", "bas", "toh", "na"],
    "caption": ["bas", "sach mein", "wallah", "toh"],
    "student": ["bas", "zara", "toh"],
    "customer": ["bas", "zara"],
}


def fix(text, mode="whatsapp"):
    """Return {'text': rewritten, 'changes': [...], 'suggestions': [...]}."""
    out = text
    changes = []
    for stiff, natural in _REPLACEMENTS:
        pattern = re.compile(re.escape(stiff), re.IGNORECASE)
        match = pattern.search(out)
        if not match:
            continue
        replacement = natural
        # Keep sentence-start capital.
        if match.start() == 0 or out[: match.start()].rstrip().endswith((".", "!", "?", "\n")):
            replacement = replacement[:1].upper() + replacement[1:]
        out = pattern.sub(lambda m: replacement, out)
        changes.append("%s -> %s" % (stiff, natural or "(hata diya)"))

    # Clean up damage from removals: double spaces, space before punctuation.
    out = re.sub(r" {2,}", " ", out)
    out = re.sub(r" ([,.!?])", r"\1", out).strip()
    if out:
        out = out[:1].upper() + out[1:]

    suggestions = []
    low = " " + out.lower() + " "
    if not any((" " + p + " ") in low for p in _DATA["particles"]):
        picks = ", ".join(_PARTICLE_SUGGESTIONS.get(mode, _PARTICLE_SUGGESTIONS["whatsapp"]))
        suggestions.append(
            "Ek particle apne haath se jodo jahan natural lage: %s" % picks
        )
    if len(out.split()) > 40:
        suggestions.append("Text lamba hai; ek jumla kaat do, caption chhota acha lagta hai.")
    return {"text": out, "changes": changes, "suggestions": suggestions}
