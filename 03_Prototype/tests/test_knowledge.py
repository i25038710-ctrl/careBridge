import unittest

from carebridge.knowledge import retrieve


class KnowledgeTests(unittest.TestCase):
    def test_role_filtering_and_retrieval(self):
        results = retrieve("How do I reset my password?", "staff")
        self.assertTrue(results)
        self.assertEqual(results[0][0].article_id, "IT-001")
        self.assertTrue(all(article.audience == "staff" for article, _ in results))

    def test_unknown_query_returns_empty(self):
        self.assertEqual(retrieve("volcanic geology", "patient"), [])


if __name__ == "__main__":
    unittest.main()
