"""Publish gate: is this text human enough to post?

`score` tells you how stiff the text sounds; `check` turns that into a
yes/no a script or CI job can act on. A caption, channel post, or shop
reply that scores above the bar fails the gate (CLI exit 1) instead of
slipping out in news-anchor register.
"""
from .score import score, verdict

DEFAULT_MAX = 35


def check(text, mode="whatsapp", maximum=DEFAULT_MAX):
    """Return the score result plus {'maximum', 'passed', 'verdict'}.

    Passes when score <= maximum (a text exactly at the bar passes).
    `maximum` must be a whole number from 0 to 100.
    """
    if isinstance(maximum, bool) or not isinstance(maximum, int):
        raise ValueError("maximum must be a whole number from 0 to 100")
    if not 0 <= maximum <= 100:
        raise ValueError("maximum must be a whole number from 0 to 100")
    result = score(text, mode=mode)
    result["maximum"] = maximum
    result["passed"] = result["score"] <= maximum
    result["verdict"] = verdict(result["score"])
    return result
