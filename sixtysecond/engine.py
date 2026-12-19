"""Run a transcript through the rubric and produce the card."""

from . import card as card_mod
from . import questions as questions_mod
from . import rubric
from . import transcript as transcript_mod


def analyze(transcript_text, jd_text, family=None):
    turns = transcript_mod.parse(transcript_text)
    qs = questions_mod.generate(jd_text, n=3, family=family)
    pairs = transcript_mod.pairs(turns)

    answers = []
    for i, q in enumerate(qs):
        pair = pairs[i] if i < len(pairs) else None
        answer = pair["answer"] if pair else ""
        seconds = (pair["answer_end"] - pair["answer_at"]) if pair else 0
        scored = rubric.score_answer(answer, q["keywords"], seconds)
        answers.append({
            "index": i + 1,
            "question": q["text"],
            "family": q["family"],
            "keywords": q["keywords"],
            "at": pair["answer_at"] if pair else 0,
            "answer": answer,
            "rubric": scored,
        })

    total_0_5 = round(sum(a["rubric"]["score"] for a in answers) / max(1, len(answers)), 2)
    words = sum(a["rubric"]["words"] for a in answers)
    seconds = sum(a["rubric"]["seconds"] for a in answers)
    analysis = {
        "score": rubric.to_100(total_0_5),
        "score_0_5": total_0_5,
        "answers": answers,
        "delivery": {
            "words": words,
            "seconds": seconds,
            "wpm": round(words / (seconds / 60.0), 1) if seconds else 0.0,
            "filler_rate": round(sum(a["rubric"]["filler_rate"] for a in answers) / max(1, len(answers)), 1),
        },
    }
    analysis["card"] = card_mod.build(analysis)
    return analysis
