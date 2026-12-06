"""Pure-Python readability metrics & grade-band gate (zero external dependencies)."""

from __future__ import annotations

import re
from typing import Dict, Tuple

GRADE_BAND_TARGETS: Dict[str, Tuple[float, float]] = {
    "6-8": (0.0, 2.8),
    "9-11": (2.8, 6.0),
    "12-14": (5.5, 9.0),
}

# Common abbreviations whose periods must not be read as sentence ends.
ABBREVIATIONS: Tuple[str, ...] = (
    "Dr.", "Mr.", "Mrs.", "Ms.", "St.", "Prof.",
    "Jr.", "Sr.", "vs.", "etc.", "e.g.", "i.e.",
)

_SENTINEL = "\x00"
_ABBREVIATION_RE = re.compile(
    r"\b(?:" + "|".join(re.escape(a) for a in sorted(ABBREVIATIONS, key=len, reverse=True)) + r")",
    re.IGNORECASE,
)
_DECIMAL_RE = re.compile(r"\d+\.\d+")
_WORD_RE = re.compile(r"[A-Za-z]+(?:['-][A-Za-z]+)*|\d+(?:[.,/]\d+)*")

GRADE_STYLE_MAP: Dict[str, str] = {
    "6-8": "primary",
    "9-11": "standard",
    "12-14": "upper",
}


def count_syllables(word: str) -> int:
    """Estimate English syllable count for a single word."""
    cleaned = re.sub(r"[^a-z]", "", word.lower())
    if not cleaned:
        return 0
    if len(cleaned) <= 3:
        return 1
    # Strip silent trailing 'e' unless 'le' preceded by consonant
    if cleaned.endswith("e") and not (
        len(cleaned) > 2 and cleaned.endswith("le") and cleaned[-3] not in "aeiouy"
    ):
        cleaned = cleaned[:-1]
    groups = re.findall(r"[aeiouy]+", cleaned)
    return max(1, len(groups))


def flesch_kincaid_grade(text: str) -> Dict[str, float]:
    """Compute Flesch-Kincaid Grade Level and basic text stats."""
    stripped = text.strip()
    if not stripped:
        return {"grade": 0.0, "words": 0, "sentences": 0, "syllables": 0}

    # Shield abbreviations ("Dr.", "e.g.") and decimals ("4.5") so their periods
    # are not mistaken for sentence terminators.
    protected = _DECIMAL_RE.sub(
        lambda m: m.group(0).replace(".", _SENTINEL),
        _ABBREVIATION_RE.sub(lambda m: m.group(0).replace(".", _SENTINEL), stripped),
    )

    sentences = [s for s in re.split(r"[.!?]+", protected) if s.strip()]
    words = re.findall(_WORD_RE, stripped)
    num_sentences = max(1, len(sentences))
    num_words = len(words)
    if num_words == 0:
        return {"grade": 0.0, "words": 0, "sentences": num_sentences, "syllables": 0}

    syllables = sum(max(1, count_syllables(w)) for w in words)
    fk_grade = 0.39 * (num_words / num_sentences) + 11.8 * (syllables / num_words) - 15.59
    return {
        "grade": round(max(0.0, fk_grade), 2),
        "words": num_words,
        "sentences": num_sentences,
        "syllables": syllables,
    }


def check_readability(text: str, age_band: str = "9-11") -> Dict[str, object]:
    """Check whether text matches the target age band's Flesch-Kincaid range."""
    lo, hi = GRADE_BAND_TARGETS.get(age_band, (3.0, 6.5))
    metrics = flesch_kincaid_grade(text)
    grade = metrics["grade"]
    passed = lo <= grade <= hi
    status = "ok"
    if grade < lo:
        status = "below_band"
    elif grade > hi:
        status = "above_band"
    return {
        "age_band": age_band,
        "target_range": [lo, hi],
        "fk_grade": grade,
        "words": metrics["words"],
        "sentences": metrics["sentences"],
        "passed": passed,
        "status": status,
    }
