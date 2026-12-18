"""A small deterministic checker for claims against a reference policy."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "for", "from",
    "in", "into", "is", "it", "of", "on", "or", "the", "their", "this",
    "to", "unless", "within", "with",
}
NEGATION_WORDS = {"not", "no", "never", "cannot", "can't", "won't", "don't"}
CONTRACTIONS = {"can't": "can not", "won't": "will not", "don't": "do not"}


def split_sentences(text: str) -> list[str]:
    """Split text on sentence-ending punctuation and newlines."""
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+|\n+", text) if part.strip()]


def normalize(text: str) -> str:
    text = text.lower().replace("’", "'")
    for contraction, expanded in CONTRACTIONS.items():
        text = re.sub(rf"\b{re.escape(contraction)}\b", expanded, text)
    return text


def key_words(text: str) -> set[str]:
    return {word for word in re.findall(r"[a-z]+|\d+(?:\.\d+)?", normalize(text)) if word not in STOPWORDS}


def negation_present(text: str) -> bool:
    words = set(re.findall(r"[a-z]+(?:'[a-z]+)?", normalize(text)))
    return bool(words & NEGATION_WORDS)


def numbers(text: str) -> set[str]:
    """Return numeric values, including common number words from zero to ninety-nine."""
    words = re.findall(r"[a-z]+|\d+(?:\.\d+)?", normalize(text))
    found = {word for word in words if re.fullmatch(r"\d+(?:\.\d+)?", word)}
    small = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
             "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
             "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14,
             "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
             "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40,
             "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
    i = 0
    while i < len(words):
        word = words[i]
        if word in small:
            value = small[word]
            if value in {20, 30, 40, 50, 60, 70, 80, 90} and i + 1 < len(words) and words[i + 1] in small and 1 <= small[words[i + 1]] <= 9:
                value += small[words[i + 1]]
                i += 1
            found.add(str(value))
        i += 1
    return found


def check_claim(reference: str, claim: str) -> dict[str, object]:
    """Score one claim against its best matching reference sentence."""
    sentences = split_sentences(reference)
    claim_terms = key_words(claim)

    if not sentences:
        return {"claim": claim, "verdict": "unsupported", "score": 0.0, "evidence": None}

    def score(sentence: str) -> float:
        sentence_terms = key_words(sentence)
        return len(claim_terms & sentence_terms) / len(claim_terms) if claim_terms else 0.0

    evidence = max(sentences, key=score)
    best_score = score(evidence)
    verdict = "supported" if best_score >= 0.8 else "unclear" if best_score >= 0.4 else "unsupported"

    claim_numbers, evidence_numbers = numbers(claim), numbers(evidence)
    if claim_numbers and evidence_numbers and claim_numbers != evidence_numbers:
        verdict = "unsupported"
    if negation_present(claim) != negation_present(evidence):
        verdict = "unsupported"

    return {"claim": claim, "verdict": verdict, "score": round(best_score, 3), "evidence": evidence}


def check_answer(reference: str, answer: str) -> list[dict[str, object]]:
    return [check_claim(reference, claim) for claim in split_sentences(answer)]


def main() -> None:
    parser = argparse.ArgumentParser(description="Check answer claims against a policy text file.")
    parser.add_argument("reference", type=Path, help="Path to reference text")
    parser.add_argument("answer", help="Answer text to check")
    args = parser.parse_args()
    print(json.dumps(check_answer(args.reference.read_text(encoding="utf-8"), args.answer), indent=2))


if __name__ == "__main__":
    main()
