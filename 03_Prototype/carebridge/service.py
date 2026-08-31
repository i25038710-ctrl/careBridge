"""Application service combining safety, retrieval, and optional generation."""

from __future__ import annotations

from .gemini import GeminiResponder
from .knowledge import retrieve
from .safety import assess_message


class CareBridgeService:
    def __init__(self, responder: GeminiResponder | None = None) -> None:
        self.responder = responder or GeminiResponder()
        self.last_generation_error: str | None = None

    def chat(self, message: str, audience: str) -> dict:
        if audience not in {"staff", "patient"}:
            raise ValueError("Audience must be 'staff' or 'patient'.")
        safety = assess_message(message)
        if not safety.allowed:
            return {"answer": safety.response, "sources": [], "mode": "safety", "category": safety.category}

        matches = retrieve(message, audience)
        if not matches:
            return {
                "answer": "I do not have approved information for that request. Please contact hospital support.",
                "sources": [],
                "mode": "offline",
                "category": "no_match",
            }
        sources = [article.article_id for article, _ in matches]
        context = "\n\n".join(f"[{article.article_id}] {article.title}: {article.content}" for article, _ in matches)
        if self.responder.enabled:
            try:
                answer = self.responder.answer(message, context, audience)
                mode = "gemini"
                self.last_generation_error = None
            except Exception as exc:
                self.last_generation_error = type(exc).__name__
                answer = self._offline_answer(matches)
                mode = "offline-fallback"
        else:
            answer = self._offline_answer(matches)
            mode = "offline"
        return {"answer": answer, "sources": sources, "mode": mode, "category": "knowledge"}

    @staticmethod
    def _offline_answer(matches) -> str:
        return matches[0][0].content
