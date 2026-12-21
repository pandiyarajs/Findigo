import unittest
from unittest.mock import patch

import assistant
from dataset import document, generate
from evaluate import score, grade, p95, read, summarize


class EvaluationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.row = generate()[0][0]

    def test_cutoffs(self):
        self.assertEqual(score(0), (0, 0))
        self.assertEqual(score(4), (1, .25))
        self.assertEqual(score(5), (1, .2))
        self.assertEqual(score(6), (0, 1/6))
        self.assertEqual(score(10), (0, .1))
        self.assertEqual(score(11), (0, 0))
        self.assertEqual(p95(range(20, 0, -1)), 19)

    def test_grounding_and_relevance_are_distinct(self):
        with patch("assistant.generate_quote", return_value="Airport Terminal 3"):
            result = assistant.ask(self.row, "Where was it found?")
        self.assertIn("beside a bench", result["answer"])
        self.assertTrue(grade(self.row, result, "beside a bench")["passed"])
        self.assertFalse(grade(self.row, result, "Broken zipper")["passed"])
        result["citation"] = "FND-2222"
        self.assertFalse(grade(self.row, result, "Airport")["supported"])

    def test_unsupported_text_not_presented(self):
        with patch("assistant.generate_quote", return_value="Staff at the west exit"):
            result = assistant.ask(self.row, "Where was it found?")
        self.assertEqual(result["status"], "declined")
        self.assertFalse(grade(self.row, result, "Airport")["passed"])

    def test_paraphrased_location_uses_stored_evidence(self):
        with patch("assistant.generate_quote", return_value="Airport Terminal 3 near the cafe"):
            result = assistant.ask(self.row, "Where was it found?")
        self.assertEqual(result["status"], "field")
        self.assertIn("beside a bench", result["answer"])
        self.assertIn(result["answer"], document(self.row))
        self.assertNotIn("cafe", result["answer"])

    def test_scope_before_generation(self):
        with patch("assistant.generate_quote") as model:
            result = assistant.ask(self.row, "Who turned it in?")
            model.assert_not_called()
        self.assertTrue(grade(self.row, result, None)["passed"])
        self.assertFalse(grade(self.row, result, None)["answered"])

    def test_offline_extract_is_not_an_answer(self):
        with patch("assistant.generate_quote", side_effect=OSError()):
            result = assistant.ask(self.row, "Where was it found?")
        self.assertEqual(result["answer"], document(self.row))
        self.assertFalse(grade(self.row, result, "Airport")["passed"])

    def test_saved_run_matches_labels(self):
        data = read("benchmark")
        for group, labels in ((data, [(p["query"],p["expected"]) for p in read("queries")]),
                              (data["challenge"], read("challenge"))):
            self.assertEqual(group["metrics"], summarize(group["cases"]))
            self.assertEqual([(r["query"],r["expected"]) for r in group["cases"]],
                             [tuple(p) for p in labels])
        rows = {row["id"]:row for row in read("reports")}
        cases = data["qa"]["cases"]
        self.assertEqual(len(cases), len(read("questions")))
        for result, (uid, q, expected) in zip(cases, read("questions")):
            self.assertEqual((result["uid"],result["question"],result["expected"]), (uid,q,expected))
            checks = grade(rows[uid], result, expected)
            for key,value in checks.items():
                self.assertEqual(result[key],value)
