# Playbook: what works on the two pages

`ideas/*.json` is the list of videos to make next. The video maker on the PC reads it, scores angles from the stats
files (`tools/learn.py`), renders the pick and queues it. Copies the best angle about 70% of the time, tests a
less-tried one the rest. Add ideas here; never delete used ones. Run `tools/report.py` first and
`tools/check_ideas.py` before every push.

## Findings (update these when the numbers change; small samples, so treat as bets)

2026-12-27 (views at 24 h or more unless noted)
- @the.moar.u.know: the winner is one hook shape: two foods you know, sorted into the opposite plant groups, said flatly ("X are
  berries. Y aren't."). Bananas 2,065 views (31% swiped away in 3 s), watermelons 1,473 (39%), peanuts 862 (38%). Three videos,
  all well above the page's normal of about 335.
- One food with a twist is NOT that winner: wasabi 334 (60% swiped away), baby carrots 303 (59%), green peppers 303 (59%),
  pencil 302 (69%). Four videos, all at or below normal. Prefer two things and a group over "X is really Y".
- The everyday_myth tag mixes those two groups, so its score hides the difference. Judge by hook shape as well as by tag.
- Best outside food: "lightning is hotter than the sun?" 1,199, 44%. The other comparisons got 323 to 358, so it may be a one-off.
- Space, history, animals, trivia, school_myth: 270 to 413 views, 49 to 62% swiped away. Boiling water (kitchen_science) 280, 64%.
  Hidden purpose (jeans pocket) 244, the lowest settled video there. One video each for the last two.
- On this page few early swipes and many views go together. On Leo they don't (cook: 41%, 699 views; pt. 8: 30%, 159 views).
- Saves and shares are too few to steer by: bananas has all 8 saves on that page.
- 2026-12-27: six more sorting videos are queued (celery, mulberry, pistachio, quinoa, rhubarb, vanilla). They are in
  videos_moar/manifest.json but not in facts.json, so check the manifest too before adding a fact.
- 2026-12-27: new test tag animal_myth uses the winning two-thing hook on animals, to see if the hook or the food does the work.
- @dailystories1355: first one 1,893 views. Since then the best is "my mom let him cook" 699 (one video), then airport 357, gym 327,
  work 265. Birthday 191, soccer 174, date 156, new year's 134, school 128, christmas 127. Parts 2 to 11: 128 to 202.
- Story hooks are not a proven winner: the second one, sleepover, got 175 against 699 for cook.
- Place hooks are mixed: airport, gym and work (jobs or staff giving Leo orders) beat every numbered part; the other places did
  not. One video each. Keep some staff-gives-orders places in the unused list next to the story hooks.
- leo_situation scores 3.5 only because of the very first video; soccer and new year's were ordinary. Don't add more under it.
- Too young to judge: questions 199 at 10 h, road trip 168 at 4 h, white chocolate 255 at 8 h, keyboard bumps 231 at 1 h.
- Christmas shows 87 s average watch time, longer than any normal value here. Treat it as a stats glitch.
- Tests not posted yet: leo_music, leo_idioms, leo_stage, leo_movie, leo_restaurant, leo_moving, food_origin, word_names,
  animal_myth.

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
one big per screen, and at most 3 emoji). Angles so far: everyday_myth, school_myth, comparison, animals, space, trivia, hidden_purpose, kitchen_science, food_origin,
word_names, animal_myth.

## Always
Original jokes only. Kid-safe. No real people, brands, politics, religion, medical or safety advice. First line of each caption unique.
