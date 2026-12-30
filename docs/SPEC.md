# grantfit: spec

**User.** The owner of a small research company that can write only a few grant proposals a year.

**Core idea.** The US National Science Foundation (NSF) publishes every small business award with a summary and its topic. Compare the company's past work with what earlier winners in each topic wrote about, and rank the topics by closeness. Losing proposals are not public, so this is a fit score and never a chance of winning.

## Acceptance criteria

1. Given one or more texts about past work, the tool ranks ten NSF topics, closest first, and shows the words that drive each place.
2. A ranking for a given year uses only awards from before that year. The company's own awards never count as earlier winners.
3. Awards to one company are joined when the name is written in different ways or the id number is the same.
4. Too little text, or a missing or broken file, gives a clear message and no ranking.
5. The method is chosen on 2012 to 2015 and scored on 2016 to 2020, against "same topic as last time" and "topic with most winners", with a range for the lead.
6. Every output with a ranking says that it is a fit score and not a chance of winning.
7. The demo runs offline and shows companies drawn at random, misses included.

## Out of scope

- A win rate or a forecast of success.
- Other agencies.
- Reading current calls for proposals.
