"""Flesch-Kincaid grade with a simple syllable counter (no downloads needed)."""
import re


def syllables(word: str) -> int:
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    return max(1, len(re.findall(r"[aeiouy]{1,2}", w)))


def fk_grade(text: str) -> float:
    sentences = max(1, len(re.findall(r"[.!?](?:\s|$)", text)))
    words = re.findall(r"[A-Za-z$0-9'-]+", text)
    if not words:
        return 0.0
    syl = sum(syllables(w) for w in words if re.search(r"[A-Za-z]", w)) + sum(
        1 for w in words if not re.search(r"[A-Za-z]", w))
    return 0.39 * len(words) / sentences + 11.8 * syl / len(words) - 15.59
