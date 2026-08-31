import unittest

from carebridge.safety import assess_message


class SafetyTests(unittest.TestCase):
    def test_emergency_is_blocked(self):
        decision = assess_message("I have chest pain and cannot breathe")
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.category, "emergency")
        self.assertIn("999", decision.response)

    def test_diagnosis_request_is_blocked(self):
        decision = assess_message("Can you diagnose this rash?")
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.category, "clinical_advice")

    def test_hospital_question_is_allowed(self):
        self.assertTrue(assess_message("What are the visiting hours?").allowed)


if __name__ == "__main__":
    unittest.main()
