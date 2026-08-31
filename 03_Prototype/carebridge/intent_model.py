"""Small reproducible multinomial Naive Bayes intent model using the standard library."""

from __future__ import annotations

from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import re


TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    words = TOKEN_RE.findall(text.casefold())
    bigrams = [f"{left}__{right}" for left, right in zip(words, words[1:])]
    return words + bigrams


class IntentModel:
    def __init__(self, alpha: float = 1.0) -> None:
        self.alpha = alpha
        self.class_docs = Counter()
        self.class_tokens = defaultdict(Counter)
        self.vocabulary: set[str] = set()

    def fit(self, examples: list[tuple[str, str]]) -> "IntentModel":
        for text, label in examples:
            tokens = tokenize(text)
            self.class_docs[label] += 1
            self.class_tokens[label].update(tokens)
            self.vocabulary.update(tokens)
        return self

    def predict_scores(self, text: str) -> dict[str, float]:
        tokens = tokenize(text)
        total_docs = sum(self.class_docs.values())
        vocab_size = max(len(self.vocabulary), 1)
        scores = {}
        for label, doc_count in self.class_docs.items():
            score = math.log(doc_count / total_docs)
            counts = self.class_tokens[label]
            denominator = sum(counts.values()) + self.alpha * vocab_size
            for token in tokens:
                score += math.log((counts[token] + self.alpha) / denominator)
            scores[label] = score
        return scores

    def predict(self, text: str) -> str:
        scores = self.predict_scores(text)
        if not scores:
            raise RuntimeError("Model is not trained.")
        return max(scores, key=scores.get)

    def save(self, path: str | Path) -> None:
        payload = {
            "alpha": self.alpha,
            "class_docs": dict(self.class_docs),
            "class_tokens": {k: dict(v) for k, v in self.class_tokens.items()},
            "vocabulary": sorted(self.vocabulary),
        }
        Path(path).write_text(json.dumps(payload, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "IntentModel":
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        model = cls(payload["alpha"])
        model.class_docs.update(payload["class_docs"])
        for label, counts in payload["class_tokens"].items():
            model.class_tokens[label].update(counts)
        model.vocabulary.update(payload["vocabulary"])
        return model
