"""Offline demo: eight companies, the topics as they stood before 2020, and what each one won in 2020."""
import json
import sys
from importlib.resources import files
from pathlib import Path

from .awards import TOPICS
from .cli import NOTE, show
from .rank import Model, counts, rank, vector


def run_demo(folder: Path) -> int:
    try:
        model = Model.read(folder / "examples" / "model.json")
        companies = json.loads((folder / "examples" / "companies.json").read_text())
        study = json.loads((folder / "study" / "results.json").read_text())
    except FileNotFoundError as error:
        print(f"Run the demo from the project folder. Missing: {error.filename}", file=sys.stderr)
        return 2
    cards, first, top3 = [], 0, 0
    for c in companies:
        rows = rank(model, [vector(counts(p["title"], p["text"]), model.weight) for p in c["past"]])
        place = min(k for k, r in enumerate(rows, 1) if r.topic in c["next"]["topics"])
        first, top3 = first + (place == 1), top3 + (place <= 3)
        print(f"\n{c['company']}, from {len(c['past'])} earlier award{'s' if len(c['past']) > 1 else ''}")
        show(rows, c["next"]["topics"])
        cards.append({"company": c["company"], "place": place, "past": [{k: p[k] for k in ("id", "title", "year")} for p in c["past"]], "next": c["next"],
                      "rows": [{"topic": r.topic, "close": round(r.close, 3), "because": r.because} for r in rows]})
    test = study["test years 2016 to 2020"]["all"]
    print(f"\nNext award's topic came first for {first} of {len(cards)}, and in the top three for {top3}.")
    print(f"Over {test['awards']} awards from 2016 to 2020: first for {test['grantfit']['first']}. Guessing the same topic as last time: {test['same as last time']['first']}.\n{NOTE}")
    data = json.dumps({"names": TOPICS, "cards": cards, "study": study["test years 2016 to 2020"]}, separators=(",", ":")).replace("<", "\\u003c")
    out = folder / "demo" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(files("grantfit").joinpath("page.html").read_text().replace("__DATA__", data))
    print("Wrote demo/index.html")
    return 0
