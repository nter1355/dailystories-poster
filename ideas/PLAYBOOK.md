# Playbook: what works on the two pages

`ideas/*.json` is the list of videos to make next. The video maker on the PC reads it, scores angles from the stats
files (`tools/learn.py`), renders the pick and queues it. Copies the best angle about 70% of the time, tests a
less-tried one the rest. Add ideas here; never delete used ones. Run `tools/report.py` first and
`tools/check_ideas.py` before every push.

## Findings (update these when the numbers change; small samples, so treat as bets)

2026-12-23 (views at 24 h or more unless noted)
- @the.moar.u.know: everyday_myth is still the best-supported bet, but on two videos: bananas 2,063 views, 8 saves, 31% swiped away
  in 3 s; peanuts 848 at 49 h, 38%. "lightning is hotter than the sun?" 1,195, 44%. The other twelve past 24 h: 267 to 412 views,
  48 to 60% swiped away. Too young: watermelons 338 at 7 h (46%), pencil 141 at 1 h (46%); both swiped more than bananas did.
  Bet: an everyday thing the viewer eats or owns + a flat claim that they had it wrong. Not space, history or animal trivia.
- school_myth (tongue) finished normal: 340 at 31 h, 58% swiped away. "Your teacher was wrong" did not carry it (one video).
- On this page the videos with the fewest early swipes also got the most views. On Leo they don't line up (cook: 41%, 697 views;
  pt. 8: 29%, 158 views).
- Saves and shares are too few to steer by: bananas has 8 of the saves on that page, no other video has any.
- @dailystories1355: first one 1,890 views, "my mom let him cook" 697 at 27 h (602 of them in the first 3 h), "...at work" 264 at 33 h.
  Parts 2 to 11 and "...on a date": 127 to 201. Dropping the part number did not fix it alone.
- Bet, one video so far: hooks that tell a small story (who + what he was allowed to do) beat "my friend takes everything literally
  <place>". Too young: "...at school" 124 at 9 h, "...at the airport" 226 at 3 h. Next story hooks: lt_sleepover (queued), then
  lt_dinner, lt_groceries, lt_chores, lt_dogsitter, lt_camping.
- Tests not posted yet: leo_questions, leo_music, leo_idioms, leo_stage, hidden_purpose, kitchen_science, food_origin.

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
one big per screen, and at most 3 emoji). Angles so far: everyday_myth, school_myth, comparison, animals, space, trivia, hidden_purpose, kitchen_science, food_origin.

## Always
Original jokes only. Kid-safe. No real people, brands, politics, religion, medical or safety advice. First line of each caption unique.
