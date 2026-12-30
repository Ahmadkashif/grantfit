"""Reads saved NSF awards and finds the topic, the company and the earlier work for each one."""
import json
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

# NSF programme reference codes that its small business programme used as topics, mostly from 2011 to 2020.
TOPICS = {"8029": "Manufacturing", "8030": "Chemical technology", "8031": "Education products", "8032": "Software services and applications", "8033": "Hardware and software integration",
          "8034": "Hardware components", "8035": "Hardware devices", "8038": "Biotechnology", "8039": "Information, communication and computing", "8042": "Health and safety"}
SUFFIX = re.compile(r"\b(?:inc|incorporated|llc|l l c|corp|corporation|co|company|ltd|limited|lp|llp|pbc|the)\b")


@dataclass(frozen=True)
class Award:
    id: str
    company: str
    uei: str
    day: date
    title: str
    text: str
    topics: tuple[str, ...]
    phase: int  # 1, 2, or 0 if the title does not say


def company_key(name: str) -> str:
    """One spelling for one company: "Acme Labs, Inc." and "ACME LABS LLC" are the same."""
    flat = re.sub(r"[^a-z0-9]+", " ", name.lower().replace("'", "")).strip()
    short = " ".join(SUFFIX.sub(" ", flat).split())
    return short or flat


def parse(row: dict) -> Award:
    month, day, year = map(int, row["date"].split("/"))
    codes = [c.strip() for c in (row.get("progRefCode") or "").split(",")]
    title = re.sub(r"\s+", " ", row["title"]).strip()
    phase = 2 if re.search(r"Phase\s*(?:II|2)\b", title, re.I) else 1 if re.search(r"Phase\s*(?:IB?|1)\b", title, re.I) else 0
    return Award(row["id"], row["awardeeName"], row.get("ueiNumber") or "", date(year, month, day), title, row.get("abstractText") or "", tuple(c for c in codes if c in TOPICS), phase)


def load(path: Path) -> list[Award]:
    with path.open(encoding="utf-8") as f:
        return sorted((parse(json.loads(line)) for line in f if line.strip()), key=lambda a: (a.day, a.id))


def group(awards: list[Award]) -> dict[str, list[Award]]:
    """Awards by company. Two awards are joined by the same id number or the same name."""
    parent: dict[str, str] = {}

    def root(x: str) -> str:
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a in awards:
        name = "name:" + company_key(a.company)
        if a.uei:
            parent[root("uei:" + a.uei)] = root(name)
        else:
            root(name)
    out: dict[str, list[Award]] = {}
    for a in awards:
        out.setdefault(root("name:" + company_key(a.company)), []).append(a)
    return out
