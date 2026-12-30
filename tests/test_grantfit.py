import json
import random
from collections import Counter
from datetime import date
from pathlib import Path

import pytest

from grantfit import cli
from grantfit.awards import TOPICS, Award, company_key, group, parse
from grantfit.rank import Model, build, counts, rank, vector, words
from grantfit.study import cases, lead, place, replay, score

ROOT = Path(__file__).resolve().parents[1]
BIO, SOFT = "8038", "8032"
LAB = "enzyme protein cell gene vaccine antibody bacteria"
CODE = "cloud server browser compiler database encryption login"


def award(n, company, year, text, topics=(), phase=1, uei=""):
    return Award(str(n), company, uei, date(year, 6, 1), "", text, tuple(topics), phase)


def world():
    old = [award(k, f"Bio {k}", 2012, LAB, [BIO]) for k in range(4)] + [award(10 + k, f"Soft {k}", 2012, CODE, [SOFT]) for k in range(6)]
    filler = [award(20 + k, f"Other {k}", 2012, "steel weld furnace alloy", ["8029"]) for k in range(4)]
    return old + filler


def ranked(model, *texts):
    return rank(model, [vector(counts("", t), model.weight) for t in texts])


# 1. Ranking
def test_the_closest_topic_comes_first_with_its_words():
    rows = ranked(build(world(), 2013), "We made an antibody and a vaccine from one protein.")
    assert rows[0].topic == BIO and set(rows[0].because) == {"antibody", "vaccine", "protein"}
    assert len(rows) == 10 and rows[0].close > rows[1].close == 0


def test_the_topic_with_most_winners_does_not_win_by_size():
    model = build(world(), 2013)
    assert model.winners[SOFT] > model.winners[BIO]
    assert ranked(model, LAB)[0].topic == BIO


def test_words_join_plurals_and_drop_programme_language():
    assert words("The SBIR Phase I batteries, sensors and glass: commercial potential") == ["battery", "sensor", "glass"]


# 2. No looking ahead
def test_later_awards_change_nothing():
    late = [award(50 + k, f"Late {k}", 2013, LAB, [SOFT]) for k in range(50)]
    assert build(world(), 2013) == build(world() + late, 2013)


def test_a_company_is_not_compared_with_itself():
    mine = award(90, "Mine Inc", 2011, "zebra quokka " + LAB, ["8031"])
    nxt = award(91, "Mine LLC", 2013, LAB, [BIO])
    found, = replay([mine, *world(), nxt], range(2013, 2014))
    assert found["grantfit"] == 1 and found["same as last time"] > 1 and found["new_topic"]


# 3. Companies
def test_one_company_with_many_spellings():
    a, b, c, d = award(1, "Acme Labs, Inc.", 2010, ""), award(2, "ACME LABS LLC", 2011, "", uei="U1"), award(3, "Acme Research", 2012, "", uei="U1"), award(4, "Acme Labs West", 2012, "")
    assert sorted(len(g) for g in group([a, b, c, d]).values()) == [1, 3]
    assert company_key("The Company, Inc.") == "the company inc"  # nothing left without the common words


@pytest.mark.parametrize("title,phase", [("SBIR Phase I: X", 1), ("SBIR Phase II: X", 2), ("STTR PHASE I:X", 1), ("SBIR Phase IB: X", 1), ("Workshop", 0), ("SBIR Phase I: Follow-on to Phase II work", 2)])
def test_phase_from_title(title, phase):
    assert parse({"id": "1", "date": "06/30/2015", "title": title, "awardeeName": "A", "progRefCode": "5371, 8038, 9150"}).phase == phase


def test_only_known_topic_codes_are_kept():
    assert parse({"id": "1", "date": "06/30/2015", "title": "x", "awardeeName": "A", "progRefCode": "5371, 8038, 9150"}).topics == (BIO,)
    assert parse({"id": "1", "date": "06/30/2015", "title": "x", "awardeeName": "A", "progRefCode": None}).topics == ()


# 4. Bad input
@pytest.mark.parametrize("text", ["", "hello", "我们制造电池", "the and of " * 50])
def test_too_little_text_gives_no_ranking(text, tmp_path, capsys):
    (tmp_path / "a.txt").write_text(text)
    assert cli.main(["rank", str(tmp_path / "a.txt"), "--model", str(ROOT / "examples" / "model.json")]) == 2
    out = capsys.readouterr()
    assert "Too little" in out.err and not out.out


def test_missing_and_broken_files(tmp_path, capsys):
    (tmp_path / "m.json").write_text("{")
    assert cli.main(["rank", str(tmp_path / "none.txt"), "--model", str(ROOT / "examples" / "model.json")]) == 2
    assert cli.main(["rank", str(ROOT / "README.md"), "--model", str(tmp_path / "m.json")]) == 2
    assert cli.main(["study", "--data", str(tmp_path / "none.jsonl")]) == 2


# 5. Study
def test_cases_need_an_award_from_an_earlier_year():
    a = [award(1, "A", 2015, "", [BIO]), award(2, "A", 2015, "", [BIO]), award(3, "A", 2016, "", [BIO]), award(4, "A", 2016, "", [BIO], phase=2), award(5, "A", 2016, ""), award(6, "B", 2016, "", [BIO])]
    assert [c.award.id for c in cases(a, 2016)] == ["3"] and cases(a, 2015) == []


def test_random_labels_give_no_lead():
    rng = random.Random(3)
    old = [award(k, f"C{k}", 2010 + k % 4, " ".join(rng.choices((LAB + " " + CODE).split(), k=5)), [rng.choice(list(TOPICS))]) for k in range(300)]
    new = [award(1000 + k, f"C{k}", 2014, "", [rng.choice(list(TOPICS))]) for k in range(300)]
    s = score(replay(old + new, range(2014, 2015)))
    assert abs(s["grantfit"]["first_share"] - 0.1) < 0.06


def test_place_and_lead():
    assert place(["a", "b", "c"], ("c", "b")) == 2
    same = [{"company": str(k), "grantfit": 1, "x": 1} for k in range(9)]
    better = [{"company": str(k), "grantfit": 1, "x": 5} for k in range(9)]
    assert lead(same, "x", 1) == [0, 0] and lead(better, "x", 1) == [1, 1] and lead([], "x", 1) == [0, 0]


def test_saved_results_say_what_the_readme_says():
    r = json.loads((ROOT / "study" / "results.json").read_text())["test years 2016 to 2020"]["all"]
    text = (ROOT / "README.md").read_text()
    assert f"{r['grantfit']['first']} of {r['awards']}" in text and f"{r['same as last time']['first']} of {r['awards']}" in text
    low, high = r["lead_over"]["same as last time"]["first"]
    assert low < 0 < high and "could be luck" in text


# 6 and 7. Wording and demo
def test_ranking_says_it_is_not_a_chance(tmp_path, capsys):
    (tmp_path / "a.txt").write_text("We build battery electrodes from carbon and lithium, test the catalyst and polymer membrane, and measure chemical reaction rates, corrosion, energy density, temperature and pressure in a pilot reactor.")
    assert cli.main(["rank", str(tmp_path / "a.txt"), "--model", str(ROOT / "examples" / "model.json")]) == 0
    out = capsys.readouterr().out
    assert "not a chance of winning" in out and "Chemical technology" in out.splitlines()[0]


def test_model_file_keeps_the_ranking(tmp_path):
    model = build(world(), 2013)
    model.save(tmp_path / "m.json")
    assert [r.topic for r in ranked(Model.read(tmp_path / "m.json"), LAB)] == [r.topic for r in ranked(model, LAB)]


def test_demo_is_offline_and_self_contained(tmp_path, monkeypatch, capsys):
    for name in ("examples", "study"):
        (tmp_path / name).symlink_to(ROOT / name)
    monkeypatch.chdir(tmp_path)
    assert cli.main(["demo"]) == 0
    page = (tmp_path / "demo" / "index.html").read_text()
    assert "__DATA__" not in page and "<link" not in page and "src=" not in page and "not a chance of winning" in page


def test_examples_hold_no_contact_details():
    text = (ROOT / "examples" / "companies.json").read_text()
    assert "@" not in text and "phone" not in text.lower().replace("smartphone", "")
    assert all(p["year"] < c["next"]["year"] == 2020 for c in json.loads(text) for p in c["past"])
