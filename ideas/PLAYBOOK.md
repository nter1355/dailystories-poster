# Playbook: what works on the two pages

`ideas/*.json` is the list of videos to make next. The video maker on the PC reads it, scores angles from the stats
files (`tools/learn.py`), renders the pick and queues it. Copies the best angle about 70% of the time, tests a
less-tried one the rest. Add ideas here; never delete used ones. Run `tools/report.py` first and
`tools/check_ideas.py` before every push.

## Findings (update these when the numbers change; small samples, so treat as bets)

2026-12-22 (views at 24 h or more unless noted)
- @the.moar.u.know: everyday_myth now has two videos, both above normal: bananas 2,062 views, 8 saves, 31% swiped away in 3 s;
  peanuts 831 at 25 h, 37%. Still only two, but the best-supported bet we have. "lightning is hotter than the sun?" 1,190, 44%.
  The other ten past 24 h: 266 to 407 views, 48 to 61% swiped away.
  Bet: an everyday thing the viewer eats or owns + a flat claim that they had it wrong. Not space, history or animal trivia.
- On this page the videos with the fewest early swipes also got the most views. On Leo they don't line up (pt. 8: 29%, 158 views).
- @dailystories1355: "my friend takes everything literally" 1,889 views is still one video, so leo_situation is unproven.
  Parts 2 to 11: 127 to 199 views. Dropping the part number did not fix it alone: "...on a date" got 155 at 25 h.
- Watch, too young to judge: "my mom let him cook. he takes everything literally" (leo_home) 602 views at 3 h, while "...at work" had 202
  at 9 h. Bet to test: hooks that tell a small story (who + what he was allowed to do) beat "my friend takes everything
  literally <place>". lt_groceries, lt_chores, lt_camping use it.
- Tests not posted yet: leo_questions, leo_music, leo_idioms, hidden_purpose, kitchen_science. school_myth (tongue) was 305 at 7 h.

## Leo ideas (leo_themes.json)
Hook under 60 characters: "my friend takes everything literally <somewhere>" or a small story ("my mom let him cook. he takes..."). 3 or 4 gags. A gag = a normal phrase that
fits the place + the literal version, understood with the sound off. Reply 1 to 3 words. `end_line` = dry last line.
- speaker: boss, coach, agent, mom, maya, teacher, sofia. scene: kitchen, bedroom, cafe, street, class, park, gym, airport.
- payoff: hold, smash, throw, drop, fly, rain, grow, spin, pop (all need `prop`: one emoji), action (`action`: jump, punch, dance,
  sleep, bow, sit...), wait ("3 HOURS LATER", he's still doing it), say (the reply is the joke).
- `angle`: short tag such as leo_work. Reuse the tag when making more of the same kind, so results add up.
- Never reuse a phrase already in this file.

## Facts (facts.json)
Every fact is checked on at least 2 reliable pages, opened that day, listed in `sources`. Never guess a number. Word it as
the sources do ("most baby carrots"). props: emoji, {"e": emoji, "mark": "yes"|"no"}, {"big": "TEXT"} (16 letters max; at most
one big per screen, and at most 3 emoji). Angles so far: everyday_myth, school_myth, comparison, animals, space, trivia, hidden_purpose, kitchen_science.

## Always
Original jokes only. Kid-safe. No real people, brands, politics, religion, medical or safety advice. First line of each caption unique.
