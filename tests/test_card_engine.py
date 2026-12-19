import json
import os
import unittest

from sixtysecond import card, engine

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROLE = os.path.join(ROOT, "fixtures", "role.txt")


def read(p):
    return open(p, encoding="utf-8").read()


class TestVerdict(unittest.TestCase):
    def test_bands(self):
        self.assertEqual(card.verdict(80)[0], "advance")
        self.assertEqual(card.verdict(60)[0], "hold")
        self.assertEqual(card.verdict(20)[0], "reject")

    def test_boundaries(self):
        self.assertEqual(card.verdict(70)[0], "advance")
        self.assertEqual(card.verdict(50)[0], "hold")
        self.assertEqual(card.verdict(49.9)[0], "reject")


class TestEngine(unittest.TestCase):
    def setUp(self):
        self.role = read(ROLE)

    def analyze(self, name):
        return engine.analyze(read(os.path.join(ROOT, "fixtures", "transcripts", name)), self.role)

    def test_strong_scores_above_weak(self):
        self.assertGreater(self.analyze("strong.txt")["score"], self.analyze("weak.txt")["score"])

    def test_verdicts_differ(self):
        self.assertEqual(self.analyze("strong.txt")["card"]["verdict"], "advance")
        self.assertEqual(self.analyze("weak.txt")["card"]["verdict"], "reject")

    def test_three_answers_always(self):
        for name in ("strong.txt", "weak.txt"):
            self.assertEqual(len(self.analyze(name)["answers"]), 3)

    def test_deterministic(self):
        self.assertEqual(self.analyze("strong.txt"), self.analyze("strong.txt"))

    def test_score_matches_mean_of_answers(self):
        a = self.analyze("strong.txt")
        mean = sum(x["rubric"]["score"] for x in a["answers"]) / 3
        self.assertAlmostEqual(a["score"], round(mean * 20, 1), places=1)

    def test_card_has_a_decisive_moment(self):
        self.assertIsNotNone(self.analyze("strong.txt")["card"]["decisive"])

    def test_short_transcript_does_not_crash(self):
        a = engine.analyze("[00:00] interviewer: Only one question?\n[00:02] candidate: Yes.", self.role)
        self.assertEqual(len(a["answers"]), 3)
        self.assertTrue(a["answers"][1]["answer"] == "")


class TestVoiceProviders(unittest.TestCase):
    def test_stub_returns_a_transcript(self):
        from sixtysecond import voice
        p = voice.get_provider("stub", os.path.join(ROOT, "fixtures", "transcripts", "strong.txt"))
        out = p.run_screen("+910000000000", [])
        self.assertEqual(out["provider"], "stub")
        self.assertIn("interviewer", out["transcript"])

    def test_stub_without_a_fixture_raises(self):
        from sixtysecond import voice
        with self.assertRaises(FileNotFoundError):
            voice.get_provider("stub").run_screen("+910000000000", [])

    def test_bolna_is_a_stub_that_says_so(self):
        from sixtysecond import voice
        p = voice.get_provider("bolna")
        self.assertFalse(p.describe()["live"])
        with self.assertRaises(NotImplementedError):
            p.run_screen("+910000000000", [])


class TestRender(unittest.TestCase):
    def test_placeholder_and_escaping(self):
        from sixtysecond import render
        results = json.load(open(os.path.join(ROOT, "docs", "results.json"), encoding="utf-8"))
        html = render.render(results)
        self.assertNotIn("__RESULTS_JSON__", html)
        self.assertIn("Strong candidate", html)
        self.assertNotRegex(html, r'<script[^>]+src="http')

    def test_script_tag_cannot_break_out(self):
        from sixtysecond import render
        results = json.load(open(os.path.join(ROOT, "docs", "results.json"), encoding="utf-8"))
        results["candidates"][0]["answers"][0]["answer"] = "</script><script>alert(1)</script>"
        self.assertNotIn("</script><script>alert(1)", render.render(results))


class TestCli(unittest.TestCase):
    def test_all_writes_both_outputs(self):
        import tempfile
        from sixtysecond.cli import main
        with tempfile.TemporaryDirectory() as tmp:
            r = os.path.join(tmp, "r.json")
            p = os.path.join(tmp, "i.html")
            self.assertEqual(main(["all", "--role", ROLE, "--dir",
                                   os.path.join(ROOT, "fixtures", "transcripts"),
                                   "--results", r, "--page", p]), 0)
            self.assertTrue(os.path.getsize(r) > 500)
            self.assertTrue(os.path.getsize(p) > 5000)


if __name__ == "__main__":
    unittest.main()
