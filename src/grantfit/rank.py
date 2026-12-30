"""Ranks topics for a company by how close its past work is to earlier winners. Word counts only, no language model."""
import json
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from .awards import TOPICS, Award

STOP = set("""a about all also an and any are as at be been both but by can could each for from further has have how if in into is it its may more most new not of on one or other our over such than that the their them there
these they this those through to under up use used using was were which while who will with within would award project research proposal proposed small business innovation technology transfer sbir sttr phase ii ib broader impact
impacts commercial potential reflects nsf statutory mission deemed worthy support evaluation foundation intellectual merit review criteria objective objectives develop development company market""".split())

Vector = dict[str, float]


def words(text: str) -> list[str]:
    out = []
    for w in re.findall(r"[a-z][a-z0-9]+", text.lower()):
        if len(w) > 4 and w.endswith("ies"):
            w = w[:-3] + "y"
        elif len(w) > 3 and w.endswith("s") and not w.endswith(("ss", "us", "is")):
            w = w[:-1]
        if w not in STOP and len(w) > 1:
            out.append(w)
    return out


def unit(v: Vector) -> Vector:
    size = math.sqrt(sum(x * x for x in v.values()))
    return {k: x / size for k, x in v.items()} if size else {}


def dot(a: Vector, b: Vector) -> float:
    if len(a) > len(b):
        a, b = b, a
    return sum(x * b[k] for k, x in a.items() if k in b)


def idf(counts: list[Counter]) -> Vector:
    seen = Counter(w for c in counts for w in c)
    return {w: math.log(len(counts) / n) for w, n in seen.items() if n > 1}


def vector(count: Counter, weight: Vector) -> Vector:
    return unit({w: (1 + math.log(n)) * weight[w] for w, n in count.items() if w in weight})


def centre(vectors: list[Vector]) -> Vector:
    total: Vector = {}
    for v in vectors:
        for w, x in v.items():
            total[w] = total.get(w, 0.0) + x
    return unit(total)


KEEP = 1500  # words kept for each topic


@dataclass
class Model:
    """What earlier winners in each topic wrote about."""
    weight: Vector
    topics: dict[str, Vector]
    winners: dict[str, int]  # recent Phase I awards in each topic
    until: str

    def save(self, path: Path) -> None:
        used = {w for v in self.topics.values() for w in v}
        small = lambda v: {w: round(x, 4) for w, x in sorted(v.items())}
        path.write_text(json.dumps({"until": self.until, "winners": self.winners, "weight": small({w: x for w, x in self.weight.items() if w in used}), "topics": {t: small(v) for t, v in self.topics.items()}}, separators=(",", ":")) + "\n")

    @classmethod
    def read(cls, path: Path) -> "Model":
        d = json.loads(path.read_text())
        return cls(d["weight"], d["topics"], d["winners"], d["until"])


@dataclass
class Row:
    topic: str
    close: float  # 0 to 1
    because: list[str]


def counts(title: str, text: str) -> Counter:
    return Counter(words(f"{title} {title} {text}"))


def trim(v: Vector, keep: int = KEEP) -> Vector:
    return unit(dict(sorted(v.items(), key=lambda kv: (-kv[1], kv[0]))[:keep]))


def rank(model: Model, past: list[Vector]) -> list[Row]:
    """Topics, closest first. `past` holds one vector for each piece of the company's past work."""
    me = centre(past)
    rows = []
    for topic, v in model.topics.items():
        shared = sorted(((x * v[w], w) for w, x in me.items() if w in v), reverse=True)
        rows.append(Row(topic, sum(s for s, _ in shared), [w for _, w in shared[:5]]))
    return sorted(rows, key=lambda r: (-r.close, r.topic))


def build(awards: list[Award], until: int, skip: frozenset[str] = frozenset(), ready: dict[str, Counter] | None = None, weight: Vector | None = None) -> Model:
    """Uses only awards from before the year `until`. `skip` holds award ids to leave out of the topics."""
    old = [a for a in awards if a.day.year < until and a.id not in skip]
    ready = ready or {a.id: counts(a.title, a.text) for a in old}
    weight = weight or idf([ready[a.id] for a in old])
    vectors = {a.id: vector(ready[a.id], weight) for a in old if a.topics}
    topics = {t: trim(centre([vectors[a.id] for a in old if t in a.topics])) for t in TOPICS}
    recent = Counter(t for a in old if a.phase == 1 and a.day.year >= until - 3 for t in a.topics)
    return Model(weight, topics, {t: recent[t] for t in TOPICS}, f"{until - 1}-12-31")
