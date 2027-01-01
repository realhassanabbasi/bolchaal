"""BolChaal — AI ki Roman Urdu ko insaan jaisa banao.

Deterministic AI-tell scorer + rule-based naturalizer for Roman
Urdu/Hinglish text. Zero dependencies.
"""
from .check import check
from .fix import fix
from .score import MODES, score, verdict

__version__ = "0.2.1"
__all__ = ["score", "fix", "check", "verdict", "MODES", "__version__"]
