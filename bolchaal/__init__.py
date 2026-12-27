"""BolChaal — AI ki Roman Urdu ko insaan jaisa banao.

Deterministic AI-tell scorer + rule-based naturalizer for Roman
Urdu/Hinglish text. Zero dependencies.
"""
from .fix import fix
from .score import MODES, score, verdict

__version__ = "0.1.0"
__all__ = ["score", "fix", "verdict", "MODES", "__version__"]
