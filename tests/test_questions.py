import unittest

from sixtysecond import questions


class TestQuestions(unittest.TestCase):
    def test_voice_role_picks_the_voice_family(self):
        self.assertEqual(questions.pick_family("voice agent over SIP with ASR and TTS"), "voice")

    def test_ml_role_picks_the_ml_family(self):
        self.assertEqual(questions.pick_family("LLM evaluation, model inference, RAG"), "ml")

    def test_unknown_text_falls_back_to_generic(self):
        self.assertEqual(questions.pick_family("we make coffee"), "generic")

    def test_three_questions_with_keywords(self):
        qs = questions.generate("backend service in python with postgres")
        self.assertEqual(len(qs), 3)
        for q in qs:
            self.assertTrue(q["text"].endswith("?"))
            self.assertTrue(q["keywords"])

    def test_family_override(self):
        qs = questions.generate("backend service", family="voice")
        self.assertEqual(qs[0]["family"], "voice")

    def test_questions_are_distinct(self):
        qs = questions.generate("voice agents")
        self.assertEqual(len({q["text"] for q in qs}), 3)


if __name__ == "__main__":
    unittest.main()
