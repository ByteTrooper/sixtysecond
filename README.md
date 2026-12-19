# sixtysecond

A 60 second voice screen: three questions generated from the role, a rubric that scores the answers, and a card a recruiter can act on.

**Live page:** https://bytetrooper.github.io/sixtysecond/

## The problem

The first hiring screen is a phone call that wastes both sides. A recruiter asks the same five questions and writes notes nobody reads. A candidate who is right for the job gives a flat answer to a question they were not expecting and never hears why it ended there.

Sixty seconds of speech is enough to separate someone who did the work from someone who has read about it. What it is not enough for is a judgement. So this measures the answer against the question, scores delivery as well as content, and prints the arithmetic so a human can disagree with a number instead of arguing with a vibe.

## What it does

- Generates three questions from the role text, by picking the family the posting belongs to and using that family's questions.
- Parses a transcript with timestamps into question and answer pairs.
- Scores each answer on five criteria with published weights.
- Builds a recruiter card: a verdict, the three moments that earned it, the three to press on, and the single answer that decided it.
- Renders the whole thing to one static page with two candidates side by side.

## The rubric

| Criterion | Weight | What it measures |
| --- | --- | --- |
| Coverage | 0.35 | How much of what the question asked about is actually in the answer |
| Specificity | 0.25 | Numbers. Zero numbers scores zero, three or more scores five |
| Structure | 0.15 | Whether the answer names a cause or a result, not just a sequence |
| Length | 0.10 | 40 to 120 words is the band. Shorter is a fragment, longer is a monologue |
| Pace | 0.15 | Words per minute. 110 to 170 is the band |

The overall score is the mean across answers, scaled to 100. Verdict bands: 70 and above advance, 50 to 69 hold, below 50 reject.

Two choices worth defending:

- **Delivery is scored.** A voice screen measures whether you can answer out loud in the time given. Pace and filler rate are what a recruiter notices before they notice the content, so pretending they are not part of the screen would make the tool a worse copy of a form.
- **Sequencing words do not earn structure marks.** "Then" and "because" are words anyone uses while saying nothing. Full marks require a cause or a result: "so i", "which took", "the result", "the lesson". This is the difference between the two fixture candidates, and it is the criterion that catches an answer that sounds organised but says nothing.

## Run it in one command

```bash
python3 -m sixtysecond all
```

That scores every transcript in `fixtures/transcripts/` against `fixtures/role.txt` and writes `docs/results.json` plus `docs/index.html`. Python 3.10 or newer, standard library only.

One transcript, human readable:

```bash
python3 -m sixtysecond score --transcript fixtures/transcripts/strong.txt --role fixtures/role.txt
```

The three questions a role produces:

```bash
python3 -m sixtysecond questions --role fixtures/role.txt
```

## What is mocked

- **The phone call.** `sixtysecond/voice.py` defines the provider interface. `StubProvider` returns a recorded transcript, which is what the demo runs on. `BolnaProvider` raises with instructions: the Bolna account exists and the credits are real, but the API shape was not verifiable from here, so it is not guessed at. Everything downstream of the provider is exercised by the fixtures, so a working adapter is a small file rather than a refactor.
- **The transcripts are written fixtures.** `fixtures/transcripts/strong.txt` and `weak.txt` are not real calls. They exist so the rubric can be seen working on the same three questions with two different people, and the page labels them as fixtures.
- **The role is real.** `fixtures/role.txt` is a live posting fetched from a public job board on 19 December 2026, with the URL in `fixtures/README.md`.
- **Keyword coverage can be gamed by repeating the question.** An answer that parrots the question's own words scores on coverage. That is why specificity and structure carry 40 percent of the weight between them: parroting scores badly on both.
- **No model call anywhere.** Transcript in, arithmetic out, same card every time.

## Tests

```bash
python3 -m unittest discover -s tests
```

38 tests, standard library `unittest`, no network. They cover family detection, transcript parsing including hour timestamps and missing answers, every rubric criterion at its boundaries, the verdict bands, determinism, the provider stubs, the render step and the CLI end to end.

## Layout

```
sixtysecond/
  questions.py  role families, their questions and their keywords
  transcript.py parse turns with timestamps into question and answer pairs
  rubric.py     five criteria, weights, and the arithmetic
  card.py       the verdict, the moments, and the one that decided it
  engine.py     run a transcript through the rubric and build the card
  voice.py      the provider seam: stub by default, Bolna documented but not guessed
  render.py     one static page
  cli.py        questions, score, all, render
fixtures/       a real posting, a role card, two written transcripts
docs/           generated results.json and index.html (GitHub Pages)
tests/          38 tests, no network
```

## License

MIT. See `LICENSE`.
