from pathlib import Path
import tempfile
import unittest

from carebridge.database import HospitalDatabase


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db = HospitalDatabase(Path(self.temp_dir.name) / "test.db")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_appointment_lifecycle(self):
        first = self.db.available_slots()[0]
        reference = self.db.book("Demo Patient", first["id"])
        self.assertTrue(reference.startswith("APT-"))
        new_slot = self.db.available_slots()[0]
        self.assertTrue(self.db.reschedule(reference, new_slot["id"]))
        self.assertTrue(self.db.cancel(reference))
        self.assertFalse(self.db.cancel(reference))

    def test_ticket_creation(self):
        reference = self.db.create_ticket("Demo Staff", "Printer", "Normal", "Printer queue is stuck")
        self.assertTrue(reference.startswith("IT-"))

    def test_telegram_user_defaults_to_patient(self):
        profile = self.db.upsert_telegram_user(123, "+60 12-345 6789", "Demo User")
        self.assertEqual(profile["role_type"], "patient")
        self.assertEqual(self.db.telegram_user(123)["phone"], "+60123456789")

    def test_registered_phone_is_assigned_doctor_role(self):
        self.db.register_doctor("+60 12-345 6789", "Dr. Demo")
        profile = self.db.upsert_telegram_user(456, "+60123456789", "Telegram Name")
        self.assertEqual(profile["role_type"], "doctor")
        self.assertEqual(profile["user_alias"], "Dr. Demo")
        self.assertTrue(self.db.deactivate_doctor("+60123456789"))
        self.assertEqual(self.db.telegram_user(456)["role_type"], "patient")


if __name__ == "__main__":
    unittest.main()
