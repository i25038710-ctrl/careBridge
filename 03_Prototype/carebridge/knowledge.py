"""Small transparent retrieval layer for approved fictional knowledge articles."""

from dataclasses import dataclass
import math
import re
from typing import Iterable


TOKEN_RE = re.compile(r"[a-z0-9]+")
STOPWORDS = {"a", "an", "and", "are", "do", "for", "how", "i", "is", "my", "of", "the", "to", "what"}


@dataclass(frozen=True)
class Article:
    article_id: str
    audience: str
    title: str
    content: str


ARTICLES = (
    Article("IT-001", "staff", "Password reset", "Use the staff self-service portal and select Forgot Password. Verify your staff ID and registered second factor. If the account remains locked after 15 minutes, create an IT ticket."),
    Article("IT-002", "staff", "Hospital Wi-Fi", "Staff should connect to CAREBRIDGE-STAFF using their hospital account. Forget the network and reconnect after a password change. Guest devices must use CAREBRIDGE-GUEST."),
    Article("IT-003", "staff", "Printer troubleshooting", "Confirm the printer is powered on, check for a paper or toner warning, and verify the selected printer name. Restart the print queue once. Create an IT ticket if confidential documents remain stuck."),
    Article("IT-004", "staff", "Email access", "Hospital email requires the staff account and multi-factor authentication. Never approve an unexpected sign-in request. Report suspicious prompts to IT security."),
    Article("PT-001", "patient", "Clinic hours", "Specialist clinics operate Monday to Friday from 8:30 AM to 5:00 PM, excluding public holidays. Appointment availability varies by clinic."),
    Article("PT-002", "patient", "Appointment preparation", "Bring a photo ID, appointment confirmation, referral letter when applicable, and a current medication list. Arrive 20 minutes before the appointment."),
    Article("PT-003", "patient", "Rescheduling", "Appointments can be rescheduled when another slot is available. Use the Appointment tab and provide the synthetic booking reference used in this demonstration."),
    Article("PT-004", "patient", "Visiting hours", "General ward visiting hours are 12:00 PM to 2:00 PM and 5:00 PM to 8:00 PM. Units may impose additional infection-control restrictions."),
    Article("PT-005", "patient", "Billing support", "For billing questions, contact the billing counter during business hours. This prototype does not display balances or process payments."),
)


def _tokens(text: str) -> set[str]:
    return set(TOKEN_RE.findall(text.casefold())) - STOPWORDS


def retrieve(query: str, audience: str, limit: int = 3) -> list[tuple[Article, float]]:
    query_tokens = _tokens(query)
    if not query_tokens:
        return []
    candidates: Iterable[Article] = (a for a in ARTICLES if a.audience == audience)
    scored: list[tuple[Article, float]] = []
    for article in candidates:
        article_tokens = _tokens(f"{article.title} {article.content}")
        overlap = len(query_tokens & article_tokens)
        if overlap:
            score = overlap / math.sqrt(len(query_tokens) * len(article_tokens))
            scored.append((article, score))
    ranked = sorted(scored, key=lambda item: item[1], reverse=True)
    if not ranked:
        return []
    best_score = ranked[0][1]
    return [item for item in ranked if item[1] >= best_score * 0.6][:limit]
