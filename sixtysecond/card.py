"""Build the recruiter card: a verdict, the three moments that earned it, and the one that decided it."""

VERDICTS = [
    (70, "advance", "Advance to a real conversation."),
    (50, "hold", "Hold. Worth a second screen, not a slot yet."),
    (0, "reject", "Reject. The answers did not show the work."),
]


def verdict(score_100):
    for floor, key, line in VERDICTS:
        if score_100 >= floor:
            return key, line
    return VERDICTS[-1][1], VERDICTS[-1][2]


def build(analysis):
    answers = analysis["answers"]
    ranked = sorted(answers, key=lambda a: a["rubric"]["score"], reverse=True)
    key, line = verdict(analysis["score"])

    strengths = [{
        "question": a["question"],
        "at": a["at"],
        "quote": _quote(a["answer"]),
        "why": _reason_best(a),
    } for a in ranked[:3] if a["rubric"]["score"] >= 3.5]

    # An answer can earn a place or need pressing on, never both. The card reads as
    # broken the moment the same quote appears under two opposite headings.
    earned = {s["at"] for s in strengths}
    risks = [{
        "question": a["question"],
        "at": a["at"],
        "quote": _quote(a["answer"]),
        "why": _reason_worst(a),
    } for a in ranked[::-1][:3] if a["rubric"]["score"] < 3.5 and a["at"] not in earned]

    median = sorted(a["rubric"]["score"] for a in answers)[len(answers) // 2] if answers else 0
    decisive = max(answers, key=lambda a: abs(a["rubric"]["score"] - median)) if answers else None

    return {
        "verdict": key,
        "verdict_line": line,
        "score": analysis["score"],
        "strengths": strengths,
        "risks": risks,
        "decisive": {
            "question": decisive["question"],
            "at": decisive["at"],
            "quote": _quote(decisive["answer"]),
            "score": decisive["rubric"]["score"],
            "why": ("This answer sat furthest from the candidate's own average, which is what a "
                    "recruiter ends up remembering."),
        } if decisive else None,
        "delivery": analysis["delivery"],
    }


def _quote(answer, limit=180):
    a = " ".join(answer.split())
    if len(a) <= limit:
        return a
    return a[:limit].rsplit(" ", 1)[0] + "..."


def _reason_best(a):
    c = a["rubric"]["criteria"]
    if c["specificity"] >= 4:
        return "Concrete numbers, so the claim can be checked."
    if c["coverage"] >= 4:
        return "Hit the parts of the question that matter."
    if c["structure"] >= 4:
        return "Answered in order: problem, action, result."
    return "Clear enough to follow, without the specifics a screen wants."


def _reason_worst(a):
    c = a["rubric"]["criteria"]
    if c["specificity"] <= 1:
        return "No number anywhere, so the size of the work is unknowable."
    if c["coverage"] <= 2:
        return "Missed what the question was actually asking."
    if c["pace"] <= 2:
        return f"Delivered at {a['rubric']['wpm']} words a minute, which is hard to follow."
    if c["length"] <= 2:
        return f"{a['rubric']['words']} words is not enough to show the work."
    return "Thin on the detail that would separate this from anyone else's answer."
