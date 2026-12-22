# Playbook: what works on the two pages

`ideas/*.json` is the list of videos to make next. The video maker on the PC reads it, scores angles from the stats
files (`tools/learn.py`), renders the pick and queues it. Copies the best angle about 70% of the time, tests a
less-tried one the rest. Add ideas here; never delete used ones. Run `tools/report.py` first and
`tools/check_ideas.py` before every push.

## Findings (update these when the numbers change; small samples, so treat as bets)

2026-12-21
- @the.moar.u.know: "bananas are berries. strawberries aren't." 2,061 views, 8 saves, only 31% swiped away in 3 s.
  "lightning is hotter than the sun?" 1,189 views, 44% swiped away. The other nine past 24 h: 264 to 406 views, 48 to 61% swiped away.
  Bet: an everyday thing the viewer owns or eats, and a flat claim that they had it wrong. Not space or animal trivia.
- @dailystories1355: "my friend takes everything literally" 1,888 views. Parts 2 to 10: 151 to 198 views; people
  watch them a bit less (8 to 13 s against 13.6 s) but swipe away about as often. Bet: part numbers and the "Leo is back" intro shut new viewers out. New format: no number,
  first joke in second one, one situation per video.
- 2026-12-21 (evening): both "best angles" (leo_situation, everyday_myth) still rest on ONE video each, so unproven. Low swipe-away
  alone doesn't bring views for Leo: pt. 8 had 29% and 158 views, the 1,888 one had 35%. The first no-number Leo and second
  everyday_myth video went up today; judge them after 24 h.
- New tests: leo_questions, leo_music, hidden_purpose, kitchen_science. lt_newyear is only good through Dec 31: delete it if unused by then.

## Leo ideas (leo_themes.json)
Hook under 60 characters, usually "my friend takes everything literally <somewhere>". 3 or 4 gags. A gag = a normal phrase that
fits the place + the literal version, understood with the sound off. Reply 1 to 3 words. `end_line` = dry last line.
- speaker: boss, coach, agent, mom, maya, teacher, sofia. scene: kitchen, bedroom, cafe, street, class, park, gym, airport.
- payoff: hold, smash, throw, drop, fly, rain, grow, spin, pop (all need `prop`: one emoji), action (`action`: jump, punch, dance,
  sleep, bow, sit...), wait ("3 HOURS LATER", he's still doing it), say (the reply is the joke).
- `angle`: short tag such as leo_work. Reuse the tag when making more of the same kind, so results add up.
- Never reuse a phrase already in this file.

## Facts (facts.json)
Every fact is checked on at least 2 reliable pages, opened that day, listed in `sources`. Never guess a number. Word it as
the sources do ("most baby carrots"). props: emoji, {"e": emoji, "mark": "yes"|"no"}, {"big": "TEXT"} (16 letters max; at most
one big per screen, and at most 3 emoji). Angles so far: everyday_myth, school_myth, comparison, animals, space, trivia.

## Always
Original jokes only. Kid-safe. No real people, brands, politics, religion, medical or safety advice. First line of each caption unique.
