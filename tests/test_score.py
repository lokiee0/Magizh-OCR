import unittest
from magizh.score import score

class ScoreTests(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(score({"a":"  கொ\tதமிழ் "}, {"a":"கொ தமிழ்"})["overall"]["cer_pct"], 0)

    def test_missing_prediction_rejected(self):
        with self.assertRaises(ValueError):
            score({"a":"தமிழ்"}, {})

    def test_blank_ocr_counts(self):
        row = score({"a":"தமிழ்"}, {"a":""})["overall"]
        self.assertEqual(row["cer_pct"], 100)
        self.assertEqual(row["empty_predictions"], 1)

    def test_insertions_can_exceed_100_percent(self):
        self.assertEqual(score({"a":"அ"}, {"a":"அஆஇ"})["overall"]["cer_pct"], 200)

    def test_micro_average(self):
        row = score({"a":"அ", "b":"ஆஇஈ"}, {"a":"", "b":"ஆஇஈ"})["overall"]
        self.assertEqual(row["cer_pct"], 25)
