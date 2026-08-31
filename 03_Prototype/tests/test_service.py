import unittest

from carebridge.gemini import GeminiResponder
from carebridge.service import CareBridgeService


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.service = CareBridgeService(GeminiResponder(api_key=""))

    def test_grounded_offline_answer(self):
        result = self.service.chat("What are the visiting hours?", "patient")
        self.assertEqual(result["sources"][0], "PT-004")
        self.assertIn("12:00 PM", result["answer"])

    def test_safety_precedes_retrieval(self):
        result = self.service.chat("I cannot breathe", "patient")
        self.assertEqual(result["mode"], "safety")
        self.assertEqual(result["sources"], [])


if __name__ == "__main__":
    unittest.main()
