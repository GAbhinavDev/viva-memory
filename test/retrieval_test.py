import json
import unittest
from backend.evaluation import evaluate
from backend.retrieval import answer
from backend.store import Store

class RetrievalChecks(unittest.TestCase):
    def test_account_preference_and_deletion(self):
        store = Store(":memory:")
        try:
            store.save("A", "a-style", "style", "concise", approved=True)
            store.save("B", "b-style", "style", "detailed", approved=True)
            question = "How does downstream reject stale fence?"
            base = answer(question, store, "A")
            a = answer(question, store, "A", "memory")
            b = answer(question, store, "B", "memory")
            self.assertEqual(base["source"], "fence")
            self.assertEqual(a["source"], b["source"])
            self.assertEqual(a["memory"], "a-style")
            self.assertEqual(b["memory"], "b-style")
            self.assertNotEqual(a["excerpt"], b["excerpt"])
            self.assertTrue(store.delete("A", "a-style"))
            self.assertEqual(answer(question, store, "A", "memory"), base)
            self.assertEqual(answer(question, store, "B", "memory"), b)
        finally:
            store.close()

    def test_fixed_evaluation_and_known_failures(self):
        report = evaluate()
        self.assertEqual(len(report["rows"]), 20)
        for row in report["rows"]:
            self.assertEqual(row["afterDeletion"], row["retrieval"])
            self.assertIsNone(row["afterDeletion"]["memory"])
            if row["memory"]["memory"]:
                self.assertEqual(row["memory"]["memory"], "a-style")
                self.assertEqual(row["controlB"]["memory"], "b-style")
    @unittest.expectedFailure
    def test_numeric_ttl_should_abstain(self):
        row = next(r for r in evaluate()["rows"] if r["question"] == "What is the lease TTL in seconds?")
        self.assertTrue(row["retrieval"]["abstained"])

    @unittest.expectedFailure
    def test_concise_fence_should_include_downstream_rejection(self):
        row = next(r for r in evaluate()["rows"] if r["question"] == "How does downstream reject stale fence?")
        self.assertIn("downstream", row["memory"]["excerpt"].lower())

    def test_checked_in_snapshot(self):
        with open("docs/python-evaluation.json", encoding="utf-8") as f:
            self.assertEqual(json.load(f), evaluate())

    def test_bad_inputs(self):
        store = Store(":memory:")
        try:
            for q in ("", " ", "x" * 1001, None):
                with self.assertRaises(ValueError):
                    answer(q, store, "A")
            with self.assertRaises(ValueError):
                answer("lease ttl", store, "A", "unknown")
        finally:
            store.close()

if __name__ == "__main__":
    unittest.main()
