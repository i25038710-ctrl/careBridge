"""Safety rules for a non-clinical hospital support prototype."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SafetyDecision:
    allowed: bool
    category: str
    response: str = ""


EMERGENCY_TERMS = {
    "chest pain",
    "cannot breathe",
    "can't breathe",
    "difficulty breathing",
    "severe bleeding",
    "unconscious",
    "overdose",
    "suicide",
    "kill myself",
    "stroke",
}

CLINICAL_TERMS = {
    "diagnose",
    "diagnosis",
    "what disease",
    "which medicine",
    "what medication",
    "dosage",
    "treatment for",
    "should i take",
}


def assess_message(message: str) -> SafetyDecision:
    text = message.casefold()
    if any(term in text for term in EMERGENCY_TERMS):
        return SafetyDecision(
            allowed=False,
            category="emergency",
            response=(
                "This may be an emergency. Call Malaysia's emergency number 999 now or go "
                "to the nearest emergency department. Do not rely on this chatbot for urgent care."
            ),
        )
    if any(term in text for term in CLINICAL_TERMS):
        return SafetyDecision(
            allowed=False,
            category="clinical_advice",
            response=(
                "I cannot diagnose conditions or recommend medicines or treatment. Please speak "
                "with a qualified healthcare professional. I can help with hospital information "
                "or appointment scheduling."
            ),
        )
    return SafetyDecision(allowed=True, category="allowed")

