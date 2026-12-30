"""Downloads NSF small business awards, 2003 to 2025, from the NSF Award Search API.

Run it with: python -I scripts/fetch_data.py
It asks for one page at a time, waits between requests, and carries on where it stopped.
Names, emails and phone numbers of people are dropped before anything is saved.
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.nsf.gov/services/v1/awards.json"
PROGRAMS = {"537100": "SBIR Phase I", "150500": "STTR Phase I", "537300": "SBIR Phase II", "159100": "STTR Phase II"}
KEEP = ("id", "title", "abstractText", "awardeeName", "ueiNumber", "date", "startDate", "program", "progEleCode", "progRefCode", "fundProgramName", "transType", "estimatedTotalAmt")
YEARS = range(2003, 2026)
FOLDER = Path(__file__).resolve().parents[1] / "data"


def page(code: str, year: int, offset: int) -> dict:
    query = urllib.parse.urlencode({"ProgEleCode": code, "dateStart": f"01/01/{year}", "dateEnd": f"12/31/{year}", "rpp": 25, "offset": offset})
    request = urllib.request.Request(f"{API}?{query}", headers={"User-Agent": "public-data-fetch"})
    with urllib.request.urlopen(request, timeout=60) as answer:
        body = json.load(answer)["response"]
    time.sleep(1)
    return body


def main() -> None:
    parts = FOLDER / "parts"
    parts.mkdir(parents=True, exist_ok=True)
    for code in sys.argv[1:] or PROGRAMS:
        for year in YEARS:
            out = parts / f"{code}-{year}.json"
            if out.exists():
                continue
            rows, total = [], 1
            while len(rows) < total:
                body = page(code, year, len(rows))
                total = body["metadata"]["totalCount"]
                if not body["award"]:
                    break
                rows += body["award"]
            if len(rows) != total:
                raise SystemExit(f"{code} {year}: expected {total} awards, got {len(rows)}")
            out.write_text(json.dumps([{k: r.get(k, "") for k in KEEP} for r in rows]))
            print(PROGRAMS.get(code, code), year, total, flush=True)
    seen = {}
    for path in sorted(parts.glob("*.json")):
        for r in json.loads(path.read_text()):
            seen[r["id"]] = r
    with (FOLDER / "awards.jsonl").open("w") as f:
        f.writelines(json.dumps(r) + "\n" for r in sorted(seen.values(), key=lambda r: r["id"]))
    print(len(seen), "awards")


if __name__ == "__main__":
    main()
