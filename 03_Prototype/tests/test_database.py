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


if __name__ == "__main__":
    unittest.main()
