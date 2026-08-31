from carebridge.database import HospitalDatabase
from carebridge.service import CareBridgeService
from carebridge.workflow import ChatWorkflow


class OfflineResponder:
    enabled = False


def make_workflow(tmp_path):
    db = HospitalDatabase(tmp_path / "test.db")
    return db, ChatWorkflow(db, CareBridgeService(OfflineResponder()))


def test_patient_books_and_everything_is_persisted(tmp_path):
    db, workflow = make_workflow(tmp_path)
    first = workflow.handle("Please book a Cardiology appointment", "patient", "Demo Patient A", "c1")
    assert first["pending"]["type"] == "book"
    second = workflow.handle("1", "patient", "Demo Patient A", "c1", first["pending"])
    assert second["action"].startswith("APT-")
    assert db.appointments_for_patient("Demo Patient A")[0]["status"] == "BOOKED"
    assert db.recent_actions()[0]["action_type"] == "APPOINTMENT_BOOKED"
    assert len(db.recent_messages("c1")) == 4


def test_reschedule_and_cancel_require_confirmation(tmp_path):
    db, workflow = make_workflow(tmp_path)
    slot = db.available_slots("General Medicine", 1)[0]
    reference = db.book("Demo Patient B", slot["id"])
    start = workflow.handle(f"Reschedule {reference}", "patient", "Demo Patient B", "c2")
    moved = workflow.handle("1", "patient", "Demo Patient B", "c2", start["pending"])
    assert moved["action"] == reference
    cancel = workflow.handle(f"Cancel {reference}", "patient", "Demo Patient B", "c2")
    assert cancel["pending"]["type"] == "cancel"
    confirmed = workflow.handle("yes", "patient", "Demo Patient B", "c2", cancel["pending"])
    assert confirmed["action"] == reference
    assert db.appointments_for_patient("Demo Patient B")[0]["status"] == "CANCELLED"


def test_staff_it_ticket_created_after_confirmation(tmp_path):
    db, workflow = make_workflow(tmp_path)
    first = workflow.handle("The ward printer is not working", "staff", "Demo Nurse A", "c3")
    assert first["pending"]["type"] == "ticket"
    second = workflow.handle("yes", "staff", "Demo Nurse A", "c3", first["pending"])
    assert second["action"].startswith("IT-")
    assert db.recent_tickets()[0]["category"] == "Printer"


def test_doctor_can_book_for_patient_and_view_schedule(tmp_path):
    db, workflow = make_workflow(tmp_path)
    first = workflow.handle("Book for Alex Lee in Cardiology", "doctor", "Dr. Lim", "c4")
    assert first["pending"]["patient_alias"] == "Alex Lee"
    workflow.handle("1", "doctor", "Dr. Lim", "c4", first["pending"])
    schedule = workflow.handle("Show my schedule", "doctor", "Dr. Lim", "c4")
    assert "Alex Lee" in schedule["answer"]


def test_emergency_is_blocked_without_pending_action(tmp_path):
    db, workflow = make_workflow(tmp_path)
    result = workflow.handle("I have chest pain, book an appointment", "patient", "Demo Patient", "c5")
    assert result["pending"] is None
    assert "999" in result["answer"]
    assert not db.recent_actions()
