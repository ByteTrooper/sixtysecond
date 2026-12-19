"""Three questions, generated from the role rather than picked from a list.

A screen is only worth running if the questions are about the job. Each family has
a question that cannot be answered with a definition, and a fallback that works
from whatever the posting asks for.
"""

FAMILIES = {
    "voice": [
        "Walk me through the last time a caller changed their mind halfway through a booking. What did your system do?",
        "Where does your voice pipeline lose the most latency, and what did you change about it?",
        "How do you test that a voice agent handles a language switch mid-sentence?",
    ],
    "backend": [
        "Describe a service you own end to end. What breaks first when traffic doubles?",
        "Tell me about a time you made something faster. What did you measure before and after?",
        "How do you decide what to test when you have one day before a release?",
    ],
    "ml": [
        "Tell me about an evaluation you built. What did it catch that a human review missed?",
        "Describe a model you shipped and then had to change. What told you it was wrong?",
        "How do you separate a retrieval problem from a generation problem when the answer is bad?",
    ],
    "data": [
        "Describe a pipeline you built that failed quietly. How did you find out?",
        "Tell me about a schema change you had to make on live data. How did you do it?",
        "How do you decide whether a number in a dashboard is trustworthy?",
    ],
    "frontend": [
        "Tell me about a page you made fast. What was slow before, and what did you change?",
        "Describe a state bug that only appeared in production. How did you track it down?",
        "How do you decide what to cut when a design will not fit the deadline?",
    ],
    "generic": [
        "Describe the last thing you shipped. What was your part, specifically?",
        "Tell me about a decision you got wrong. What would you do differently?",
        "What is the hardest bug you have debugged, and how did you find it?",
    ],
}

FAMILY_SIGNALS = {
    "voice": ["voice", "speech", "asr", "tts", "telephony", "sip", "call", "webrtc", "audio"],
    "ml": ["machine learning", "model", "llm", "training", "inference", "nlp", "rag", "evaluation"],
    "data": ["pipeline", "etl", "warehouse", "spark", "airflow", "analytics", "dbt"],
    "frontend": ["react", "frontend", "css", "typescript", "ui", "browser"],
    "backend": ["backend", "service", "api", "database", "postgres", "distributed", "queue"],
}

KEYWORDS = {
    "voice": ["latency", "turn", "barge", "call", "asr", "tts", "language", "intent", "confirm"],
    "backend": ["latency", "throughput", "queue", "database", "cache", "deploy", "test", "p99"],
    "ml": ["eval", "precision", "recall", "baseline", "prompt", "retrieval", "judge", "label"],
    "data": ["schema", "backfill", "lineage", "check", "alert", "partition", "index"],
    "frontend": ["render", "bundle", "state", "paint", "layout", "cache", "request"],
    "generic": ["shipped", "measured", "changed", "result", "team", "deadline", "decision"],
}


def pick_family(text):
    low = " " + (text or "").lower() + " "
    best, score = "generic", 0
    for family, signals in FAMILY_SIGNALS.items():
        hits = sum(1 for s in signals if s in low)
        if hits > score:
            best, score = family, hits
    return best


def generate(jd_text, n=3, family=None):
    """Return n questions for this role, each with the keywords a good answer touches."""
    fam = family or pick_family(jd_text)
    pool = FAMILIES.get(fam, FAMILIES["generic"])
    questions = []
    for q in pool[:n]:
        questions.append({"text": q, "family": fam, "keywords": KEYWORDS.get(fam, KEYWORDS["generic"])})
    return questions
