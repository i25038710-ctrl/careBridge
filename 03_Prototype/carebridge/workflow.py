"""Natural-language scheduling and IT workflow with explicit confirmations."""

from __future__ import annotations

import re
from typing import Any

from .database import HospitalDatabase
from .safety import assess_message
from .service import CareBridgeService


REFERENCE_RE = re.compile(r"\bAPT-[A-F0-9]{8}\b", re.I)
CLINICS = ("Cardiology", "General Medicine", "Dermatology")


class ChatWorkflow:
    def __init__(self, db: HospitalDatabase, service: CareBridgeService) -> None:
        self.db = db
        self.service = service

    @staticmethod
    def _clinic(text: str) -> str | None:
        lowered = text.casefold()
        for clinic in CLINICS:
            if clinic.casefold() in lowered:
                return clinic
        if "general" in lowered:
            return "General Medicine"
        if "heart" in lowered or "cardio" in lowered:
            return "Cardiology"
        if "skin" in lowered or "derma" in lowered:
            return "Dermatology"
        return None

    @staticmethod
    def _format_slots(slots: list[dict]) -> str:
        if not slots:
            return "No matching appointment slots are currently available."
        return "\n".join(f"{index}. {slot['starts_at']} - {slot['clinic']} - {slot['doctor']}" for index, slot in enumerate(slots, 1))

    def handle(self, message: str, role: str, user_alias: str, conversation_id: str, pending: dict[str, Any] | None = None) -> dict:
        text = message.strip()
        lowered = text.casefold()
        self.db.save_message(conversation_id, role, user_alias, "user", text)

        if pending:
            result = self._continue_pending(text, lowered, role, user_alias, conversation_id, pending)
        else:
            result = self._start_request(text, lowered, role, user_alias, conversation_id)

        self.db.save_message(conversation_id, role, user_alias, "assistant", result["answer"])
        return result

    def _continue_pending(self, text, lowered, role, user_alias, conversation_id, pending):
        if lowered in {"no", "cancel", "stop", "never mind", "nevermind"}:
            return {"answer": "The pending action was discarded. No database change was made.", "pending": None, "action": None}

        action = pending["type"]
        if action in {"book", "reschedule"}:
            match = re.search(r"\b([1-5])\b", lowered)
            if not match:
                return {"answer": "Reply with the number of the slot you want, or say cancel.", "pending": pending, "action": None}
            index = int(match.group(1)) - 1
            slots = pending["slots"]
            if index >= len(slots):
                return {"answer": "That slot number is not in the list. Choose one of the displayed numbers.", "pending": pending, "action": None}
            slot = slots[index]
            if action == "book":
                reference = self.db.book(pending["patient_alias"], slot["id"])
                details = f"Booked {slot['clinic']} with {slot['doctor']} at {slot['starts_at']} for {pending['patient_alias']}"
                self.db.log_action(conversation_id, user_alias, "APPOINTMENT_BOOKED", reference, details)
                return {"answer": f"Appointment booked successfully. Reference: {reference}. {details}.", "pending": None, "action": reference}
            if self.db.reschedule(pending["reference"], slot["id"]):
                details = f"Rescheduled to {slot['clinic']} with {slot['doctor']} at {slot['starts_at']}"
                self.db.log_action(conversation_id, user_alias, "APPOINTMENT_RESCHEDULED", pending["reference"], details)
                return {"answer": f"Appointment {pending['reference']} was rescheduled. {details}.", "pending": None, "action": pending["reference"]}
            return {"answer": "The active appointment reference was not found. No change was made.", "pending": None, "action": None}

        if action == "cancel" and lowered in {"yes", "confirm", "yes cancel", "confirm cancellation"}:
            reference = pending["reference"]
            if self.db.cancel(reference):
                self.db.log_action(conversation_id, user_alias, "APPOINTMENT_CANCELLED", reference, "Appointment cancelled through chat confirmation")
                return {"answer": f"Appointment {reference} was cancelled and its slot was released.", "pending": None, "action": reference}
            return {"answer": "The active appointment reference was not found. No change was made.", "pending": None, "action": None}

        if action == "ticket" and lowered in {"yes", "confirm", "create ticket", "yes create ticket"}:
            reference = self.db.create_ticket(user_alias, pending["category"], pending["urgency"], pending["summary"])
            self.db.log_action(conversation_id, user_alias, "IT_TICKET_CREATED", reference, pending["summary"])
            return {"answer": f"IT ticket {reference} was created and stored in the database.", "pending": None, "action": reference}

        return {"answer": "Please confirm with yes, or say cancel.", "pending": pending, "action": None}

    def _start_request(self, text, lowered, role, user_alias, conversation_id):
        safety = assess_message(text)
        if not safety.allowed:
            return {"answer": safety.response, "pending": None, "action": None}

        reference_match = REFERENCE_RE.search(text)
        reference = reference_match.group(0).upper() if reference_match else None

        if any(word in lowered for word in ("cancel appointment", "cancel booking", "cancel my")) or ("cancel" in lowered and reference):
            if not reference:
                return {"answer": "Please include the appointment reference, for example: cancel appointment APT-1234ABCD.", "pending": None, "action": None}
            return {"answer": f"Confirm cancellation of {reference} by replying yes. Reply cancel to keep it.", "pending": {"type": "cancel", "reference": reference}, "action": None}

        if any(word in lowered for word in ("reschedule", "change appointment", "move appointment", "different appointment")):
            if not reference:
                return {"answer": "Please provide the appointment reference you want to reschedule.", "pending": None, "action": None}
            clinic = self._clinic(text)
            slots = self.db.available_slots(clinic, 5)
            return {"answer": "Choose a new slot by replying with its number:\n" + self._format_slots(slots), "pending": {"type": "reschedule", "reference": reference, "slots": slots}, "action": None}

        if any(word in lowered for word in ("book", "appointment", "schedule a visit", "see a doctor")) and not any(word in lowered for word in ("my appointments", "show appointments", "doctor schedule")):
            clinic = self._clinic(text)
            if not clinic:
                return {"answer": "Which clinic do you need: Cardiology, General Medicine, or Dermatology?", "pending": None, "action": None}
            patient_alias = user_alias
            if role in {"doctor", "staff"}:
                patient_match = re.search(r"\bfor\s+([A-Za-z][A-Za-z ]{1,40}?)(?=\s+(?:in|at|with|on)\b|$)", text, re.I)
                if patient_match:
                    patient_alias = patient_match.group(1).strip()
            slots = self.db.available_slots(clinic, 5)
            return {"answer": f"Available {clinic} slots for {patient_alias}:\n{self._format_slots(slots)}\nReply with the slot number to book, or say cancel.", "pending": {"type": "book", "patient_alias": patient_alias, "slots": slots}, "action": None}

        if any(phrase in lowered for phrase in ("my appointments", "show my bookings", "appointment history")):
            appointments = self.db.appointments_for_patient(user_alias)
            if not appointments:
                return {"answer": "No appointments are stored for your alias.", "pending": None, "action": None}
            lines = [f"{a['reference']}: {a['starts_at']} - {a['clinic']} - {a['doctor']} - {a['status']}" for a in appointments]
            return {"answer": "Your stored appointments:\n" + "\n".join(lines), "pending": None, "action": None}

        if role == "doctor" and any(phrase in lowered for phrase in ("my schedule", "doctor schedule", "today's schedule", "appointments for dr")):
            doctor_name = user_alias.replace("Dr.", "").strip()
            appointments = self.db.appointments_for_doctor(doctor_name)
            if not appointments:
                return {"answer": "No booked appointments are stored for this doctor alias.", "pending": None, "action": None}
            lines = [f"{a['starts_at']} - {a['patient_alias']} - {a['reference']}" for a in appointments]
            return {"answer": "Doctor schedule:\n" + "\n".join(lines), "pending": None, "action": None}

        if role in {"doctor", "staff"} and ("ticket" in lowered or any(term in lowered for term in ("printer", "wifi", "password", "email"))):
            category = "Printer" if "printer" in lowered else "Network" if "wifi" in lowered or "network" in lowered else "Account access" if "password" in lowered else "Email" if "email" in lowered else "Other"
            knowledge = self.service.chat(text, "staff")
            answer = knowledge["answer"]
            pending = {"type": "ticket", "category": category, "urgency": "Normal", "summary": text}
            return {"answer": f"{answer}\n\nWould you like me to create an IT ticket for this issue? Reply yes or cancel.", "pending": pending, "action": None}

        knowledge = self.service.chat(text, "staff" if role in {"doctor", "staff"} else "patient")
        return {"answer": knowledge["answer"], "pending": None, "action": None}
