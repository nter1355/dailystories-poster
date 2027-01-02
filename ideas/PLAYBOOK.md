# Playbook: what works on the two pages

`ideas/*.json` is the list of videos to make next. The video maker on the PC reads it, scores angles from the stats
files (`tools/learn.py`), renders the pick and queues it. Copies the best angle about 70% of the time, tests a
less-tried one the rest. Add ideas here; never delete used ones. Run `tools/report.py` first and
`tools/check_ideas.py` before every push.

## Findings (update these when the numbers change; small samples, so treat as bets)

2027-01-01 (views at 24 h or more unless noted; normal = the page's median, 335 on facts and 172 on Leo)
- @the.moar.u.know: the winner is one hook shape: two foods you know, sorted into the opposite plant groups, said flatly ("X are
  berries. Y aren't."). Bananas 2,067 views (31% swiped away in 3 s), watermelons 1,486 (39%), peanuts 870 (39%). Three winners out of four settled.
- One food with a twist is NOT that winner. Ten videos, 249 to 343 views, 54 to 70% swiped away: wasabi, green peppers, baby carrots,
  pencil, white chocolate, cashews, ketchup (food_origin), coffee beans, yam, brown eggs. Prefer two things and a group over "X is really Y".
- The everyday_myth tag mixes those two groups, so its score hides the difference. Judge by hook shape as well as by tag.
- 2027-01-01: the fourth, asparagus and celery, is only ordinary: 324 at 25 h, 52% swiped away. It had 35% at 1 h, so swipe numbers from
  the first hours mean little. A guess from one video: "asparagus is a stem" surprises nobody, while "bananas are berries" does.
  When writing new ones, make the FIRST half the surprising one.
- Sorting videos too young to judge: mulberry (324 at 7 h, 42%), pistachio (185 at 40 min). Waiting to post: avocado, quinoa, rhubarb,
  vanilla, and koala and ladybug (animal_myth, to see if the hook or the food does the work). Don't write more one-food twists, or
  many more sorting ones, until they have results.
- Best outside food: "lightning is hotter than the sun?" 1,200, 44%. The other five comparisons got 332 to 358, so it may be a one-off.
  Three tests copy its question hook: Venus against Mercury and Antarctica (waiting), mushrooms (unused).
- Space, history, animals, trivia, school_myth, word_names: 256 to 419 views, 50 to 63% swiped away. Boiling water (kitchen_science) 299, 66%.
  hidden_purpose is ordinary at best: keyboard bumps 344, jeans pocket 262. No more for now.
- On this page few early swipes and many views go together. On Leo they don't (cook: 41%, 699 views; pt. 8: 30%, 159 views).
- Saves and shares are too few to steer by: bananas has all 8 saves on that page.
- The PC takes the topmost unused idea of an angle, so keep two-thing hooks above one-food twists in facts.json, also when adding.
- @dailystories1355: first one 1,897 views. Since then "my mom let him cook" 699 (one video), then fried directions 690, airport 358,
  gym 328, work 265, fried gym 237, questions 216. Birthday 192, road trip 179, soccer 177, date 156, new year's 134, school 128,
  christmas 127. Parts 2 to 11: 128 to 202.
- Story hooks are not a proven winner. Of six, only cook clearly beat normal: sleepover 175, shopping 154, dog sitter 142, chores 129, band 128.
  The high leo_home score comes from cook alone.
- Place hooks are mixed: airport, gym and work (jobs or staff giving Leo orders) beat every numbered part; the other places did
  not. One video each. Keep some staff-gives-orders places in the unused list next to the story hooks.
- leo_situation scores high only because of the very first video. Don't add more under it.
- 2027-01-01: fried is one hit and three ordinary ones so far: directions 690 (8 shares, the most on the page), gym 237, airport 196,
  train station 150 (27 h). Restaurant is young but fast: 239 at 3 h.
- Most videos barely move after the first day, but not all: fried directions went 165 at 27 h, 410 at 51 h, 690 at 75 h. Judge at
  24 h, and look again at 48 h and 72 h before writing one off.
- Christmas shows 87 s average watch time, longer than any normal value here. Treat it as a stats glitch.
- Posted but too young: camping (130 at 9 h).
- Tests not posted yet: leo_idioms, leo_stage, leo_movie, leo_restaurant, leo_moving, animal_myth, and absurd_guide (three "what to do
  if your ..." videos the PC queued; their ideas are not in this folder).

## Leo ideas (leo_themes.json)
Hook under 60 characters: "my friend takes everything literally <somewhere>" or a small story ("my mom let him cook. he takes..."). 3 or 4 gags. A gag = a normal phrase that
fits the place + the literal version, understood with the sound off. Reply 1 to 3 words. `end_line` = dry last line.
- speaker: boss, coach, agent, mom, maya, teacher, sofia. scene: kitchen, bedroom, cafe, street, class, park, gym, airport,
  and since Dec 27: stage, restaurant, office, car, camp, store, garage, hotel, plane.
- payoff: hold, smash, throw, drop, fly, rain, grow, spin, pop (all need `prop`: one emoji), action (`action`: jump, punch, dance,
  sleep, bow, sit...), wait ("3 HOURS LATER", he's still doing it), say (the reply is the joke).
- `angle`: short tag such as leo_work. Reuse the tag when making more of the same kind, so results add up.
- Never reuse a phrase already in this file.

## Facts (facts.json)
Every fact is checked on at least 2 reliable pages, opened that day, listed in `sources`. Never guess a number. Word it as
the sources do ("most baby carrots"). props: emoji, {"e": emoji, "mark": "yes"|"no"}, {"big": "TEXT"} (16 letters max; at most
one big per screen, and at most 3 emoji). Angles so far: everyday_myth, school_myth, comparison, animals, space, trivia, hidden_purpose, kitchen_science, food_origin,
word_names, animal_myth.

## The fried series (fried.json): "You're so fucking fried ..."

Only on the Leo page, one a day at most; the PC mixes them so each day gets one fried and one Leo. **Only this series swears.** Leo and
the facts page stay clean, and so do the captions of the fried videos. The PC films them by itself at night, about one a night, out of a
ready-made kit of places, people, moves and shots. **`ideas/kit_list.json` is everything it has.** A script that needs something else is skipped, never faked.

### The shape is fixed, because the song is fixed
Instagram plays "Voyage Voyage (Electro Edit)" from its first second. The film is built around it (127.5 beats a minute).

| Time | What happens |
|---|---|
| 0 to 4.5 s | "You're so fucking fried ..." and the reveal. Something already moves in the first picture, and something is wrong in it |
| 4.5 to 34 s | The story gets bigger and dumber. The narrator is completely serious |
| 34 to 40 s | Snap back to reality: everybody sees what he's really doing |
| 40.0 to 41.6 s | Total silence. Somebody next to him (`again`) does the stupid thing, once. HE stares and says: "Do that again." |
| 41.65 s | THE DROP. They do it again, then he does, colour and light flip in the same picture |
| to 56.7 s | 32 beats of music video, nobody talks. One joins, then three, then everybody, then something that can't dance |
| to 58.4 s | Hard cut to calm. The switch guy, who is in every episode, flicks his light switch: the party is back, and off. HE says "Do that again." and the light goes on. The PC adds this scene by itself |

### One entry
`id` (fried_gym), `angle`, `hook` (under 60 characters, "you're so fucking fried at the gym"), `caption` (one short joke, no swearing, different
every time), `place`, `move` (the stupid thing he repeats), `again` (who does the stupid thing in the silence), `look_twice`, `script` (a list of lines),
`plan` (a list of lines: which ready-made picture belongs to which script line).
- angle: fried_out, fried_travel, fried_work, fried_errand, fried_home. Reuse them, so results add up.
- script lines: `N [direction for the voice] text | what we see`. N = narrator, other letters = people. `*` before the text = punchline.
  An empty line starts a new passage. `/ .5 | picture` = a pause. Then `--- reality`, `--- silence`, `--- drop` (`~ 2 | picture` = two beats,
  32 in all), `--- calm`. Copy the shape of fried_gym.

- plan: write one with **every new episode**, only with words from `ideas/kit_list.json`. Its first lines explain how, and it has three whole examples.
  Write the story so the kit can show it: pick `home` and `move` first. Vary the shots, never the same one three times in a row, and use the move early
  in the story, so everybody knows it when the drop comes. `tools/check_ideas.py` says what is wrong with a plan.

### Rules for a script
- 100 to 140 words, reveal after at most 20, 3 to 6 swears, no line over 17 words. `tools/check_ideas.py` checks all of it.
- What he repeats is **the stupid thing from this episode**, never a normal dance, and it reads in one second without sound.
- **He is the one who says "Do that again.", never the others.** In the silence it is one line: `O [stunned, quiet] "Do that again." | who does it, and how`. That is the person
  you'd least expect, and somebody else every time. It has to make sense: they saw him do it, now they do it. The calm line is always `O [calm, certain] "Do that again." | the switch guy`.
- Every line has a direction for the voice, like for an actor. Never slow, breathy or whispering for the narrator.
- One thing in the picture you only notice the second time.
- He's an adult (early 20s) whose brain is fried from no sleep, finals, scrolling or a double shift. No weed, drugs, alcohol or vapes, shown,
  said or hinted. No slurs, nothing sexual, no real people or brands, no love stories. No raccoon, no talking shampoo.

### Does the drop get old?
The stats note ends with `+drop` when a video has it (`fried_out+drop`). `tools/report.py` compares them with fried videos without it and says
how many of the next ones should have it.

## Always
Original jokes only. Kid-safe (only the fried series swears). No real people, brands, politics, religion, medical or safety advice. First line of each caption unique.
