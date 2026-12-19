"""Command line entry point.

    python -m sixtysecond questions --role fixtures/role.txt
    python -m sixtysecond score --transcript fixtures/transcripts/strong.txt --role fixtures/role.txt
    python -m sixtysecond all
"""

import argparse
import json
import os
import sys
from datetime import datetime, timezone

from . import engine
from . import questions as questions_mod
from . import render as render_mod


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _role_meta(path):
    meta_path = os.path.join(os.path.dirname(os.path.abspath(path)), "role.json")
    if os.path.exists(meta_path):
        return json.load(open(meta_path, encoding="utf-8"))
    return {"title": os.path.basename(path), "company": "", "url": "", "family": None}


def cmd_questions(args):
    text = _read(args.role)
    fam = args.family or questions_mod.pick_family(text)
    for i, q in enumerate(questions_mod.generate(text, family=args.family), start=1):
        print(f"Q{i}. {q['text']}")
    print(f"\nfamily: {fam}")
    return 0


def cmd_score(args):
    result = engine.analyze(_read(args.transcript), _read(args.role), family=args.family)
    if args.json:
        print(json.dumps(result, indent=1))
        return 0
    c = result["card"]
    print(f"score {result['score']}/100: {c['verdict']}. {c['verdict_line']}\n")
    for a in result["answers"]:
        print(f"Q{a['index']} {a['rubric']['score']}/5  {a['question']}")
        for k, v in a["rubric"]["criteria"].items():
            print(f"    {k:<12} {v}")
        print()
    print(f"delivery: {result['delivery']['wpm']} wpm, {result['delivery']['filler_rate']} fillers per 100 words")
    return 0


def cmd_all(args):
    role_path = args.role or "fixtures/role.txt"
    tdir = args.dir or "fixtures/transcripts"
    out = args.results or "docs/results.json"
    role_text = _read(role_path)
    meta = _role_meta(role_path)
    qs = questions_mod.generate(role_text, family=args.family or meta.get("family"))

    labels = {"strong": "Strong candidate (fixture)", "weak": "Weak candidate (fixture)"}
    candidates = []
    for name in sorted(os.listdir(tdir)):
        if not name.endswith(".txt"):
            continue
        stem = os.path.splitext(name)[0]
        a = engine.analyze(_read(os.path.join(tdir, name)), role_text, family=args.family or meta.get("family"))
        candidates.append({
            "label": labels.get(stem, stem.replace("-", " ").title()),
            "file": f"{tdir}/{name}",
            "score": a["score"],
            "verdict": a["card"]["verdict"],
            "delivery": a["delivery"],
            "answers": a["answers"],
            "card": a["card"],
        })
    candidates.sort(key=lambda c: -c["score"])

    results = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "role": {
            "title": meta.get("title", ""), "company": meta.get("company", ""),
            "url": meta.get("url", ""), "family": qs[0]["family"] if qs else "generic",
            "questions": [{"text": q["text"]} for q in qs],
        },
        "candidates": candidates,
    }
    with open(out, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=1)
    print(f"wrote {out}: {len(candidates)} screens")
    for c in candidates:
        print(f"  {c['score']:>5}  {c['verdict']:<8} {c['label']}")

    page = args.page or "docs/index.html"
    print(f"wrote {render_mod.render_to_file(results, page)}")
    return 0


def cmd_render(args):
    print(f"wrote {render_mod.render_to_file(json.load(open(args.results, encoding='utf-8')), args.out)}")
    return 0


def build_parser():
    p = argparse.ArgumentParser(prog="sixtysecond", description="A 60 second voice screen with a rubric.")
    sub = p.add_subparsers(dest="cmd", required=True)

    q = sub.add_parser("questions", help="show the three questions a role produces")
    q.add_argument("--role", required=True)
    q.add_argument("--family")
    q.set_defaults(func=cmd_questions)

    s = sub.add_parser("score", help="score one transcript")
    s.add_argument("--transcript", required=True)
    s.add_argument("--role", required=True)
    s.add_argument("--family")
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_score)

    a = sub.add_parser("all", help="score every transcript and render the page")
    a.add_argument("--role")
    a.add_argument("--dir")
    a.add_argument("--results")
    a.add_argument("--page")
    a.add_argument("--family")
    a.set_defaults(func=cmd_all)

    r = sub.add_parser("render", help="render a results file")
    r.add_argument("--results", required=True)
    r.add_argument("--out", required=True)
    r.set_defaults(func=cmd_render)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.func(args)
