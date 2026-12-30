"""Writes the demo files: eight companies drawn at random from 2020, and the topics as they stood before 2020."""
import json
import random
from pathlib import Path

from grantfit.awards import group, load
from grantfit.rank import build
from grantfit.study import cases

YEAR = 2020
awards = load(Path("data/awards.jsonl"))
drawn = random.Random(4).sample(cases(awards, YEAR), 8)
mine = {a.id for c in drawn for a in group(awards)[c.company]}
build(awards, YEAR, frozenset(mine)).save(Path("examples/model.json"))
short = lambda a: {"id": a.id, "title": a.title, "year": a.day.year, "topics": a.topics}
out = [{"company": c.award.company, "past": [short(a) | {"text": a.text} for a in c.past], "next": short(c.award)} for c in drawn]
Path("examples/companies.json").write_text(json.dumps(out, indent=1) + "\n")
