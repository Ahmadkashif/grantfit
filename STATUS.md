# Status: done

- **Tests:** `26 passed`
- **Demo:** `uv run grantfit demo`

| # | Criterion | Evidence |
|---|---|---|
| 1 | Ranks ten topics with reasons | `test_the_closest_topic_comes_first_with_its_words`, `test_the_topic_with_most_winners_does_not_win_by_size` |
| 2 | No looking ahead, no comparing with itself | `test_later_awards_change_nothing`, `test_a_company_is_not_compared_with_itself` |
| 3 | Company names joined | `test_one_company_with_many_spellings` |
| 4 | Bad input | `test_too_little_text_gives_no_ranking`, `test_missing_and_broken_files` |
| 5 | Scored on later years against two guesses | `study/results.json`, `test_cases_need_an_award_from_an_earlier_year`, `test_random_labels_give_no_lead`, `test_saved_results_say_what_the_readme_says` |
| 6 | Says that it is not a chance of winning | `test_ranking_says_it_is_not_a_chance`, `test_demo_is_offline_and_self_contained` |
| 7 | Offline demo, random companies | `test_demo_is_offline_and_self_contained`, `scripts/make_examples.py` |

## Known gaps

- Over all awards the lead over "same topic as last time" is not proven: 73 against 69 of 117.
- Winners only. No win rate is possible.
- Topic labels are from 2011 to 2020. NSF labels awards differently now.
- After the 2016 to 2020 scoring, the ranking was not changed. A split for companies with no topic on record was added to the report, and a split by size of lead was dropped because it did not help: a clear lead was right 65% of the time and a close one 61%.
