"""Normalize and match practice answers (punctuation ignored, accents forgiven).

static/js/practice.js mirrors these functions; keep the two in step.
"""

from __future__ import annotations

import re
import unicodedata


_WS = re.compile(r"\s+")
# Keep letters/digits (incl. Catalan accents and l·l), spaces, apostrophes, hyphens.
_DROP = re.compile(r"[^\w\s'·-]+", re.UNICODE)
# Phone keyboards type a curly apostrophe (l’estació); treat it as '.
_APOSTROPHES = re.compile("[\u2018\u2019\u02bc`\u00b4]")


def normalize_answer(value: str) -> str:
    text = _APOSTROPHES.sub("'", (value or "").strip())
    # One code per accented letter, however the keyboard sent it.
    text = unicodedata.normalize("NFKC", text)
    text = _DROP.sub("", text)
    return _WS.sub(" ", text).casefold()


def fold_special(text: str) -> str:
    """Replace special characters with plain ones: à -> a, ç -> c, l·l -> ll."""
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(
        c for c in decomposed if c != "·" and unicodedata.category(c) != "Mn"
    )


def answers_for_item(item: dict) -> list[str]:
    if item.get("answers"):
        return [str(a) for a in item["answers"]]
    if item.get("answer") is not None:
        return [str(item["answer"])]
    return []


def answers_match(user_value: str, accepted: list[str]) -> bool:
    needle = normalize_answer(user_value)
    return any(normalize_answer(item) == needle for item in accepted)


def check_answer(user_value: str, accepted: list[str]) -> tuple[str, str | None]:
    """Check a typed answer; return the result and the accepted answer it matched.

    Every result but "wrong" counts as right:
    - "exact": spelled right, no special characters in the answer
    - "exact_special": spelled right, special characters included
    - "missed_special": right once special characters are ignored
    - "extra_special": as above, but the answer has no special characters
    """
    needle = normalize_answer(user_value)
    for entry in accepted:
        target = normalize_answer(entry)
        if target == needle:
            special = fold_special(target) != target
            return ("exact_special" if special else "exact"), entry
    for entry in accepted:
        target = normalize_answer(entry)
        if fold_special(target) == fold_special(needle):
            special = fold_special(target) != target
            return ("missed_special" if special else "extra_special"), entry
    return "wrong", None
