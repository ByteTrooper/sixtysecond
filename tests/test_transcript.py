import unittest

from sixtysecond import transcript

SAMPLE = """[00:00] interviewer: First question?
[00:05] candidate: The first answer.
[00:30] interviewer: Second question?
[00:33] candidate: The second answer.
"""


class TestTranscript(unittest.TestCase):
    def test_parse_turns(self):
        turns = transcript.parse(SAMPLE)
        self.assertEqual(len(turns), 4)
        self.assertEqual(turns[0]["speaker"], "interviewer")
        self.assertEqual(turns[1]["speaker"], "candidate")
        self.assertEqual(turns[1]["at"], 5)

    def test_hour_timestamps(self):
        turns = transcript.parse("[01:00:05] candidate: late answer")
        self.assertEqual(turns[0]["at"], 3605)

    def test_pairs(self):
        pairs = transcript.pairs(transcript.parse(SAMPLE))
        self.assertEqual(len(pairs), 2)
        self.assertEqual(pairs[0]["answer"], "The first answer.")
        self.assertEqual(pairs[0]["question_at"], 0)
        self.assertEqual(pairs[0]["answer_end"], 30)

    def test_missing_answer_gives_empty_string(self):
        pairs = transcript.pairs(transcript.parse("[00:00] interviewer: Nobody answered"))
        self.assertEqual(pairs[0]["answer"], "")

    def test_empty_input_raises(self):
        with self.assertRaises(transcript.TranscriptError):
            transcript.parse("no timestamps here")


if __name__ == "__main__":
    unittest.main()
