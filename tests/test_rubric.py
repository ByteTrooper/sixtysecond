import unittest

from sixtysecond import rubric


class TestRubric(unittest.TestCase):
    def test_weights_sum_to_one(self):
        self.assertAlmostEqual(sum(rubric.WEIGHTS.values()), 1.0, places=6)

    def test_coverage_full_when_keywords_present(self):
        self.assertEqual(rubric.coverage("latency turn call", ["latency", "turn", "call"]), 5.0)

    def test_coverage_zero_when_nothing_matches(self):
        self.assertEqual(rubric.coverage("nothing relevant", ["latency", "turn"]), 0.0)

    def test_specificity_ladder(self):
        self.assertEqual(rubric.specificity("no numbers at all"), 0.0)
        self.assertEqual(rubric.specificity("one 40 percent"), 2.0)
        self.assertEqual(rubric.specificity("40 percent and 2 seconds"), 3.5)
        self.assertEqual(rubric.specificity("40 percent, 2 seconds, 3 models"), 5.0)

    def test_structure_needs_a_cause_or_result(self):
        self.assertEqual(rubric.structure("We did a thing. It was fine."), 1.0)
        self.assertEqual(rubric.structure("We did a thing. It was fine. Then we stopped."), 2.5)
        self.assertEqual(rubric.structure("We changed it so i could measure. It got faster."), 5.0)

    def test_sequencing_words_alone_do_not_earn_full_marks(self):
        self.assertLess(rubric.structure("Then we did it because it was needed."), 5.0)

    def test_length_band(self):
        self.assertEqual(rubric.length(" ".join(["word"] * 60)), 5.0)
        self.assertEqual(rubric.length(" ".join(["word"] * 10)), 1.0)

    def test_pace_band(self):
        self.assertEqual(rubric.pace(140, 60)[0], 5.0)
        self.assertEqual(rubric.pace(300, 60)[0], 1.5)

    def test_zero_seconds_does_not_divide_by_zero(self):
        self.assertEqual(rubric.pace(50, 0)[0], 1.0)

    def test_filler_rate(self):
        self.assertGreater(rubric.filler_rate("um, uh, you know, kind of"), 10.0)
        self.assertEqual(rubric.filler_rate("I measured it and shipped it"), 0.0)

    def test_score_answer_is_bounded(self):
        s = rubric.score_answer("latency turn call 40 percent 2 seconds so i measured", ["latency", "turn"], 30)
        self.assertGreaterEqual(s["score"], 0.0)
        self.assertLessEqual(s["score"], 5.0)

    def test_to_100(self):
        self.assertEqual(rubric.to_100(4.5), 90.0)


if __name__ == "__main__":
    unittest.main()
