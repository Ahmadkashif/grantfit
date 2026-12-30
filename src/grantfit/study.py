"""Replays past years: rank topics from a company's earlier awards, then look at the topic of its next award."""
import random
from collections import Counter
from dataclasses import dataclass

from .awards import TOPICS, Award, group
from .rank import build, counts, idf, rank, vector

CHOICE, TEST = range(2012, 2016), range(2016, 2021)


@dataclass
class Case:
    company: str
    award: Award
    past: list[Award]


def cases(awards: list[Award], year: int) -> list[Case]:
    """Phase I awards of the year with a topic, to a company that had won before the year began."""
    out = []
    for key, mine in group(awards).items():
        past = [a for a in mine if a.day.year < year]
        out += [Case(key, a, past) for a in mine if past and a.day.year == year and a.phase == 1 and a.topics]
    return sorted(out, key=lambda c: c.award.id)


def place(order: list[str], topics: tuple[str, ...]) -> int:
    return min(order.index(t) for t in topics) + 1


def replay(awards: list[Award], years: range) -> list[dict]:
    ready = {a.id: counts(a.title, a.text) for a in awards}
    out = []
    for year in years:
        weight = idf([ready[a.id] for a in awards if a.day.year < year])
        for c in cases(awards, year):
            # The company's own awards never count as "earlier winners"
            model = build(awards, year, frozenset(a.id for a in c.past), ready, weight)
            rows = rank(model, [vector(ready[a.id], weight) for a in c.past])
            popular = sorted(TOPICS, key=lambda t: (-model.winners[t], t))
            before = Counter(t for a in c.past for t in a.topics)
            last = next((a.topics for a in reversed(c.past) if a.topics), ())
            same = sorted(TOPICS, key=lambda t: (t not in last, -before[t], popular.index(t)))
            out.append({"id": c.award.id, "company": c.company, "year": year, "new_topic": not set(before) & set(c.award.topics), "no_topic_yet": not before,
                        "grantfit": place([r.topic for r in rows], c.award.topics), "same as last time": place(same, c.award.topics), "most winners": place(popular, c.award.topics),
                        "reads the new award": place([r.topic for r in rank(model, [vector(ready[c.award.id], weight)])], c.award.topics)})
    return out


# The last one is not a rival. It is given the text of the award that we try to predict, so it shows the most that word counts could do.
METHODS = ("grantfit", "same as last time", "most winners", "reads the new award")


def score(found: list[dict]) -> dict:
    n = max(len(found), 1)
    return {"awards": len(found), "companies": len({f["company"] for f in found}),
            **{m: {"first": sum(f[m] == 1 for f in found), "top3": sum(f[m] <= 3 for f in found), "first_share": round(sum(f[m] == 1 for f in found) / n, 3), "top3_share": round(sum(f[m] <= 3 for f in found) / n, 3)} for m in METHODS}}


def lead(found: list[dict], other: str, top: int, rounds: int = 2000) -> list[float]:
    """95% range for our lead over another method, in share of awards. Draws whole companies, because one company can win many times."""
    by: dict[str, list[int]] = {}
    for f in found:
        by.setdefault(f["company"], []).append((f["grantfit"] <= top) - (f[other] <= top))
    if not by:
        return [0.0, 0.0]
    groups, rng, leads = [by[k] for k in sorted(by)], random.Random(1), []
    for _ in range(rounds):
        drawn = [x for g in rng.choices(groups, k=len(groups)) for x in g]
        leads.append(sum(drawn) / len(drawn))
    leads.sort()
    return [round(leads[int(rounds * 0.025)], 3), round(leads[int(rounds * 0.975)], 3)]


def part(found: list[dict]) -> dict:
    return score(found) | {"lead_over": {m: {"first": lead(found, m, 1), "top3": lead(found, m, 3)} for m in METHODS[1:3]}}


def summary(found: list[dict]) -> dict:
    return {"all": part(found), "no topic on record": part([f for f in found if f["no_topic_yet"]]), "topic new to the company": part([f for f in found if f["new_topic"]]),
            "by_year": {str(y): score([f for f in found if f["year"] == y]) for y in sorted({f["year"] for f in found})}}
