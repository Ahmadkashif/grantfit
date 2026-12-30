# grantfit

A small company can write only a few grant proposals a year, and it is hard to see which topics suit its work. grantfit compares the company's past work with what earlier winners in each topic wrote about, and ranks ten topics from the US National Science Foundation (NSF), closest first.

**It gives a fit score, not a chance of winning.** Losing proposals are not public, so nobody can work out a win rate from public data.

![The demo page](demo/screenshot.png)

## Quick start

```sh
uv run grantfit demo                          # offline, under a second, writes demo/index.html
uv run grantfit rank project1.txt project2.txt   # one plain text file for each past project
```

## How it works

1. Each award summary becomes a list of weighted words. Rare words count more. Words such as "SBIR" or "commercial potential", which appear in nearly every summary, are dropped.
2. For each topic, the word lists of all earlier winners are averaged into one profile.
3. The company's own past projects are averaged in the same way.
4. Topics are ranked by how much the two profiles overlap (cosine similarity). The tool shows the shared words behind each place.

It uses word counts only, with the Python standard library. There is no language model and no API key.

## Measured results

The study replays past years. It ranks topics from a company's earlier awards only, then looks at the topic of the Phase I award that the company won next. The method was chosen on 2012 to 2015. It was then scored on 117 awards to 116 companies from 2016 to 2020.

| Topic of the next award | grantfit | Same topic as last time | Topic with most winners |
|---|---|---|---|
| Ranked first | **73 of 117** (62%) | 69 of 117 (59%) | 36 of 117 (31%) |
| In the top three | **103 of 117** (88%) | 94 of 117 (80%) | 83 of 117 (71%) |

**Over all awards, it does not clearly beat a simple guess.** The lead over "same topic as last time" could be luck. The 95% range for the lead runs from -7 to +15 points for first place, and from -1 to +16 points for the top three. In 2012 to 2015 the lead was much larger (60% against 37%), partly because many earlier awards then had no topic on record.

It helps where the simple guess has nothing to go on:

| 2016 to 2020 | grantfit | Same topic as last time | Topic with most winners |
|---|---|---|---|
| Company moved to a topic it had not won in, ranked first | **18 of 45** | 3 of 45 | 8 of 45 |
| The same, in the top three | **34 of 45** | 22 of 45 | 23 of 45 |
| Company had no topic on record yet, in the top three | **17 of 19** | 10 of 19 | 10 of 19 |

Two notes on this second table. A company cannot know in advance that it will move to a new topic, so the first two rows show where the method helps and are not a rule for when to use it. The last row can be known in advance, but it was added after the first scoring and has only 19 awards.

As a check on the method's ceiling, the same ranking was given the text of the new award itself. It put the right topic first 73 times, no more than with past work. So the limit is the word counts and the overlap between topics, more than the company's record.

To repeat the study: `python -I scripts/fetch_data.py` (about 35 minutes, one request at a time), then `uv run grantfit study` (about 40 seconds).

## Limits

- The data shows only winners. A company may have won in a topic because it kept trying there. The score cannot tell fit from habit.
- It can be tested only on companies that won at least twice. For a first-time applicant, it is untested.
- **The ten topics are the ones that NSF used from about 2011 to 2020.** NSF has since changed how it labels awards. Check the current topic list before you plan a proposal.
- Several topics overlap, such as hardware components and hardware devices. Some awards have more than one topic, and any of them counts as right.
- It covers NSF only, not the small business programmes of other agencies.
- `examples/model.json` holds the topics as they stood before 2020, without the eight demo companies. Use `uv run grantfit build` for a newer one.
- This is not legal or financial advice.

## Data sources

NSF Award Search, public domain. See [DATA_LICENSES.md](DATA_LICENSES.md).
