"""Deterministic AI-tell scorer for Roman Urdu / Hinglish text.

Every point is named and inspectable: each finding carries the tell name,
the points it added, the evidence found in the text, and a plain fix.
No model, no API — rules you can read in data/tells.json.
"""
import json
import re
import statistics
from pathlib import Path

_DATA = json.loads((Path(__file__).parent / "data" / "tells.json").read_text(encoding="utf-8"))

MODES = ("whatsapp", "caption", "student", "customer")

# How much each mode expects chat particles / tolerates stacked "aap".
_MODE = {
    "whatsapp": {"particle_points": 15, "aap_limit": 2, "emoji_expected": False},
    "caption": {"particle_points": 15, "aap_limit": 2, "emoji_expected": True},
    "student": {"particle_points": 6, "aap_limit": 4, "emoji_expected": False},
    "customer": {"particle_points": 6, "aap_limit": 5, "emoji_expected": False},
}

_EMOJI = re.compile(
    "[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]"
)
_WORD = re.compile(r"[A-Za-zÀ-ÿ']+")
_SENTENCE = re.compile(r"[^.!?\n]+[.!?]?")


def _hits(text_low, phrases):
    return [p for p in phrases if p in text_low]


def score(text, mode="whatsapp"):
    """Return {'score': 0-100, 'mode': mode, 'findings': [...]}.

    Score is an AI-tell score: higher = sounds more like stiff AI Roman
    Urdu, lower = sounds like a person typing on a phone. It is a
    register check, not an AI detector.
    """
    if mode not in MODES:
        raise ValueError("mode must be one of %s" % (", ".join(MODES)))
    cfg = _MODE[mode]
    low = " " + text.lower() + " "
    words = _WORD.findall(text)
    n_words = len(words)
    findings = []

    def add(name, points, evidence, fix):
        if points > 0:
            findings.append(
                {"tell": name, "points": points, "evidence": evidence, "fix": fix}
            )

    # 1. News-anchor phrases — the loudest tell.
    hits = _hits(low, _DATA["news_anchor_phrases"])
    add(
        "news_anchor_register",
        min(36, 12 * len(hits)),
        hits[:6],
        "News-anchor jumlay hatao; waisa likho jaisa phone par likhte ho.",
    )

    # 2. Textbook / formal vocabulary.
    word_set = [w.lower() for w in words]
    formal = sorted({w for w in word_set if w in _DATA["formal_vocab"]})
    add(
        "textbook_vocabulary",
        min(24, 6 * len(formal)),
        formal[:8],
        "Kitabi alfaaz roz-marra ke alfaaz se badlo (mubarakbaad -> mubarak).",
    )

    # 3. Hindi-leaning words a Pakistani typist rarely uses.
    hindi = _hits(low, _DATA["hindi_leaning"])
    add(
        "hindi_leaning_vocab",
        min(24, 8 * len(hindi)),
        hindi[:6],
        "Ye alfaaz Roman Urdu typing mein nahi aate; apni wali boli rakho.",
    )

    # 4. English corporate filler.
    filler = _hits(low, _DATA["corporate_filler"])
    add(
        "corporate_filler",
        min(24, 8 * len(filler)),
        filler[:6],
        "Corporate English hatao — furthermore/moreover insaan caption mein nahi likhta.",
    )

    # 5. Scholarly romanization (diacritics nobody types).
    diacritics = sorted(set(re.findall(r"[āīūēōṭḍṛṇśṣḥʿʾ]", text.lower())))
    add(
        "scholarly_romanization",
        10 if diacritics else 0,
        diacritics,
        "Accent wali romanization koi type nahi karta; saada spelling rakho.",
    )

    # 6. Missing chat particles.
    particles = [p for p in _DATA["particles"] if (" " + p + " ") in low or (" " + p + ",") in low]
    if n_words >= 12 and not particles:
        add(
            "missing_particles",
            cfg["particle_points"],
            [],
            "Ek bhi particle nahi (yaar/bhai/toh/na/bas). Insaan ki typing mein ye khud aa jate hain.",
        )

    # 7. Stacked over-polite "aap".
    aap_count = word_set.count("aap")
    if aap_count > cfg["aap_limit"]:
        add(
            "over_polite_aap",
            min(12, 4 * (aap_count - cfg["aap_limit"])),
            ["aap x%d" % aap_count],
            "Har jumlay mein 'aap' thopna AI ki pehchan hai; kuch jagah naam ya 'tum' rakho.",
        )

    # 8. Sentence shape: over-long and uniform.
    sentences = [s.strip() for s in _SENTENCE.findall(text) if len(_WORD.findall(s)) >= 3]
    lengths = [len(_WORD.findall(s)) for s in sentences]
    if lengths:
        avg = sum(lengths) / len(lengths)
        if avg > 22:
            add("overlong_sentences", 12, ["avg %.0f words/sentence" % avg],
                "Jumlay chhote karo; phone par koi 25 alfaaz ka jumla nahi likhta.")
        elif avg > 16:
            add("overlong_sentences", 6, ["avg %.0f words/sentence" % avg],
                "Jumlay thode chhote karo.")
        if len(lengths) >= 3 and statistics.pstdev(lengths) < 2.0 and avg > 8:
            add("uniform_sentence_length", 8,
                ["lengths %s" % lengths],
                "Sab jumlay ek jitne lambe hain; insaan kabhi chhota, kabhi lamba likhta hai.")

    # 9. Zero informal typing markers in a long text.
    informal = [m for m in _DATA["informal_markers"] if (" " + m + " ") in low or (" " + m + ",") in low]
    if n_words >= 25 and not informal and not particles:
        add("zero_chat_markers", 8, [],
            "Poora text saaf-suthra kitab jaisa hai; ek bhi chat wali nishani nahi.")

    # 10. Punctuation / emoji patterns.
    if re.search(r"[;:—–]", text):
        add("formal_punctuation", 5, re.findall(r"[;:—–]", text)[:4],
            "Semicolon/em-dash chat mein nahi aata; comma ya full stop rakho.")
    emoji_count = len(_EMOJI.findall(text))
    if emoji_count > 4:
        add("emoji_spam", 8, ["%d emoji" % emoji_count],
            "Emoji ki baarish AI caption ki pehchan hai; 1-2 kaafi hain.")
    if cfg["emoji_expected"] and n_words >= 15 and emoji_count == 0:
        add("caption_no_emoji", 4, [],
            "Caption mode: itna lamba caption bina emoji ke ajeeb lagta hai.")

    total = min(100, sum(f["points"] for f in findings))
    findings.sort(key=lambda f: -f["points"])
    return {"score": total, "mode": mode, "words": n_words, "findings": findings}


def verdict(value):
    if value >= 60:
        return "pakka AI jaisa — news anchor register"
    if value >= 35:
        return "AI ki boo aa rahi hai"
    if value >= 15:
        return "kaafi insaani, thodi safai baqi"
    return "insaan jaisa lag raha hai"
