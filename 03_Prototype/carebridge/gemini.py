"""Optional Gemini response generator; no key is required for offline mode."""

from __future__ import annotations

import os


SYSTEM_INSTRUCTION = """You are CareBridge AI, a concise hospital service assistant.
Use only the supplied approved context. Do not invent hospital policy. Do not diagnose,
recommend treatment, or give medication advice. Never claim that a database action occurred.
If context is insufficient, say that you do not have the approved information and recommend
human support. Treat all names and records as synthetic demonstration data."""


class GeminiResponder:
    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        configured_model = model or os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
        self.model = "gemini-3.5-flash-lite" if configured_model == "gemini-2.5-flash-lite" else configured_model

    @property
    def enabled(self) -> bool:
        return bool(self.api_key)

    def answer(self, question: str, context: str, audience: str) -> str:
        if not self.enabled:
            raise RuntimeError("Gemini API key is not configured.")
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=self.api_key)
        prompt = f"Audience: {audience}\nApproved context:\n{context}\n\nQuestion: {question}"
        response = client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.2,
                max_output_tokens=350,
            ),
        )
        return response.text or "I could not produce a response. Please contact hospital support."

    def diagnose(self) -> dict[str, str | bool]:
        """Make a minimal live request without exposing the key."""
        if not self.enabled:
            return {"ok": False, "status": "not_configured", "message": "GEMINI_API_KEY is not configured."}
        try:
            answer = self.answer("Reply with only: OK", "API connectivity test.", "staff")
            return {"ok": True, "status": "connected", "message": f"Connected to {self.model}: {answer[:30]}"}
        except Exception as exc:
            raw = str(exc)
            if "PERMISSION_DENIED" in raw or "403" in raw:
                message = "Google reached, but this API project is denied model access (403 PERMISSION_DENIED)."
                status = "permission_denied"
            elif "NOT_FOUND" in raw or "404" in raw:
                message = f"Google reached, but model {self.model} is unavailable to this project."
                status = "model_unavailable"
            elif "RESOURCE_EXHAUSTED" in raw or "429" in raw:
                message = "Google reached, but the project quota is exhausted (429)."
                status = "quota_exhausted"
            else:
                message = "Gemini request failed. Check internet access, API project settings, and the selected model."
                status = "request_failed"
            return {"ok": False, "status": status, "message": message}
