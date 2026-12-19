"""Parse a call transcript into turns with timestamps.

The format is deliberately boring, so a fixture is readable and a real transcript
from any provider can be converted into it in a few lines:

    [00:04] interviewer: Describe the last thing you shipped.
    [00:09] candidate: I shipped a voice agent for a clinic, and the hard part was ...
"""

import re

TURN = re.compile(r"^\s*\[(\d{1,2}):(\d{2})(?::(\d{2}))?\]\s*([A-Za-z ]+?)\s*:\s*(.*)$")


class TranscriptError(ValueError):
    pass


def _seconds(a, b, c):
    if c is not None:
        return int(a) * 3600 + int(b) * 60 + int(c)
    return int(a) * 60 + int(b)


def parse(text):
    turns = []
    for line in text.splitlines():
        if not line.strip():
            continue
        m = TURN.match(line)
        if not m:
            continue
        speaker = m.group(4).strip().lower()
        turns.append({
            "at": _seconds(m.group(1), m.group(2), m.group(3)),
            "speaker": "candidate" if speaker.startswith("cand") else "interviewer",
            "text": m.group(5).strip(),
        })
    if not turns:
        raise TranscriptError("no turns found; expected lines like '[00:04] candidate: ...'")
    return turns


def pairs(turns):
    """Group each interviewer question with the candidate answer that follows it."""
    out = []
    for i, turn in enumerate(turns):
        if turn["speaker"] != "interviewer":
            continue
        answer = next((t for t in turns[i + 1:] if t["speaker"] == "candidate"), None)
        out.append({"question_at": turn["at"], "question": turn["text"],
                    "answer": answer["text"] if answer else "",
                    "answer_at": answer["at"] if answer else turn["at"],
                    "answer_end": _end_of(answer, turns) if answer else turn["at"]})
    return out


def _end_of(answer, turns):
    idx = turns.index(answer)
    for t in turns[idx + 1:]:
        return t["at"]
    words = len(answer["text"].split())
    return answer["at"] + max(10, int(words / 2.5))
