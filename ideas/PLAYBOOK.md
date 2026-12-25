# Playbook: what works on the two pages

`ideas/*.json` is the list of videos to make next. The video maker on the PC reads it, scores angles from the stats
files (`tools/learn.py`), renders the pick and queues it. Copies the best angle about 70% of the time, tests a
less-tried one the rest. Add ideas here; never delete used ones. Run `tools/report.py` first and
`tools/check_ideas.py` before every push.

## Findings (update these when the numbers change; small samples, so treat as bets)

2026-12-24 (views at 24 h or more unless noted)
- @the.moar.u.know: the winner is narrower than everyday_myth. It is a food you know put in the wrong plant group, said flatly in the
  hook: bananas 2,063 views (31% swiped away in 3 s), watermelons 1,415 at 31 h (39%), peanuts 858 (38%). Three videos, all well
  above the page's normal of about 340.
- everyday_myth alone does not carry it: pencil got 280 at 25 h with 69% swiped away, the worst on the page. Too young: baby
  carrots 264 at 7 h (54%). So keep to foods, and say the surprise in the hook.
- Best outside food: "lightning is hotter than the sun?" 1,199, 44%. The other comparisons got 317 to 349, so it may be a one-off.
- Space, history, animals, trivia and school_myth (tongue, 347): 267 to 412 views, 49 to 61% swiped away.
- On this page few early swipes and many views go together. On Leo they don't (cook: 41%, 697 views; pt. 8: 29%, 158 views).
- Saves and shares are too few to steer by: bananas has all 8 saves on that page.
- @dailystories1355: first one 1,890 views. Since then the best is "my mom let him cook" 697 (one video), then airport 336 at 27 h,
  work 264. Date 155, school 126. Parts 2 to 11: 127 to 201. Too young: gym 284 at 3 h, christmas 126 at 10 h.
- Corrected: place hooks are not all weak. Airport and work beat every numbered part, date and school did not. Story hooks still
  rest on one video (cook). Next checks: lt_sleepover and lt_chores (leo_home), lt_dogsitter, all queued.
- Christmas shows 88 s average watch time, longer than any normal value here. Treat it as a stats glitch.
- Tests not posted yet: leo_party, leo_questions, leo_music, leo_idioms, leo_stage, leo_movie, hidden_purpose, kitchen_science, food_origin.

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
