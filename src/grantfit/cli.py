"""Command line: rank, build, study, demo."""
import argparse
import json
import sys
from pathlib import Path

from .awards import TOPICS, load
from .rank import Model, build, counts, rank, vector, words

NOTE = "This is a fit score, not a chance of winning. Losing proposals are not public, so nobody can work out a win rate from this data."


def show(rows, actual=()) -> None:
    for k, r in enumerate(rows, 1):
        print(f"  {k:2} {r.close:.2f}  {TOPICS[r.topic]:<44}{' <- next award' if r.topic in actual else ''}  {', '.join(r.because) if k <= 3 else ''}".rstrip())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="grantfit", description="Ranks NSF small business topics by how close a company's past work is to earlier winners.")
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("rank", help="rank topics for your own past work")
    p.add_argument("files", type=Path, nargs="+", help="plain text files, one for each past project")
    p.add_argument("--model", type=Path, default=Path("examples/model.json"))
    p = commands.add_parser("build", help="build a topic file from downloaded awards")
    p.add_argument("--data", type=Path, default=Path("data/awards.jsonl"))
    p.add_argument("--before", type=int, default=2021, help="use awards from before this year")
    p.add_argument("--out", type=Path, default=Path("model.json"))
    p = commands.add_parser("study", help="replay past years")
    p.add_argument("--data", type=Path, default=Path("data/awards.jsonl"))
    p.add_argument("--save", action="store_true")
    commands.add_parser("demo", help="offline demo on eight companies")
    args = parser.parse_args(argv)
    if args.command == "demo":
        from .demo import run_demo
        return run_demo(Path.cwd())
    try:
        if args.command == "rank":
            model = Model.read(args.model)
            texts = [f.read_text(encoding="utf-8", errors="replace") for f in args.files]
            past = [v for v in (vector(counts("", t), model.weight) for t in texts) if v]
            if not past or sum(len(set(words(t)) & set(model.weight)) for t in texts) < 20:
                print("Too little to go on. Give at least a paragraph in English about past technical work.", file=sys.stderr)
                return 2
            show(rank(model, past))
            print(f"Topics as NSF used them up to {model.until[:4]}. {NOTE}")
            return 0
        awards = load(args.data)
    except (OSError, ValueError, KeyError) as error:
        print(f"{error}. To download the awards, run: python -I scripts/fetch_data.py", file=sys.stderr)
        return 2
    if args.command == "build":
        build(awards, args.before).save(args.out)
        print(f"Wrote {args.out}")
        return 0
    from .study import CHOICE, TEST, replay, summary
    result = {"choice years 2012 to 2015": summary(replay(awards, CHOICE)), "test years 2016 to 2020": summary(replay(awards, TEST))}
    print(json.dumps(result, indent=1))
    if args.save:
        Path("study/results.json").write_text(json.dumps(result, indent=1) + "\n")
    return 0
