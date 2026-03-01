from __future__ import annotations

"""Lightweight, non-ML helpers for analysing job descriptions.

These functions deliberately use simple heuristics (token counting, truncation)
so that the app works entirely offline without external AI dependencies.
They are meant to be easy to understand and later replace with real NLP/LLM calls.
"""

from collections import Counter
from typing import Iterable, List, Tuple


STOPWORDS = {
    "and",
    "or",
    "the",
    "a",
    "an",
    "to",
    "in",
    "of",
    "for",
    "with",
    "on",
    "as",
    "by",
    "at",
    "is",
    "are",
    "be",
    "this",
    "that",
    "you",
    "we",
    "our",
    "will",
    "your",
    "us",
    "from",
    "skills",
    "experience",
    "team",
    "work",
    "role",
    "job",
    "position",
    "responsibilities",
    "requirements",
}


def _tokenize(text: str) -> Iterable[str]:
    """Yield normalised word-like tokens from raw text.

    This is intentionally conservative: we keep only alphanumerics and basic
    separators, so that the same logic behaves predictably across JDs.
    """
    word = []
    for ch in text.lower():
        if ch.isalnum() or ch in "-_":
            word.append(ch)
        else:
            if word:
                yield "".join(word)
                word = []
    if word:
        yield "".join(word)
def extract_keywords(text: str, top_n: int = 10) -> List[Tuple[str, int]]:
    """Return the `top_n` most frequent non-stopword tokens from the text."""
    tokens = [
        t
        for t in _tokenize(text)
        if t not in STOPWORDS and not t.isdigit() and len(t) > 2
    ]
    counts = Counter(tokens)
    return counts.most_common(top_n)
def summarize_job(text: str, max_chars: int = 400) -> str:
    """Build a short, readable summary from the first non-bullet lines."""
    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
        and not line.strip().startswith(("-", "*", "•"))
    ]
    if not lines:
        lines = [text.strip()]

    summary = " ".join(lines)
    if len(summary) <= max_chars:
        return summary
    return summary[: max_chars - 3].rstrip() + "..."

