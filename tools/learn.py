"""What works -> what to make next. Plain arithmetic on the stats files, no AI.

Every idea has an "angle" (everyday_myth, leo_work, ...). The poster saves it in the stats file's "activity" column.
score(angle) = average of views / the page's median views, pulled toward 1.0 while an angle has few videos.
About 7 in 10 picks copy the best angle; the rest try the least-tested one, so it keeps finding new winners.
"""
import csv
import io
import random
import statistics

# videos posted before angles existed
LEGACY = {"f03_banana": "everyday_myth", "ai_20261217_1528": "comparison", "f05_cleopatra": "comparison",
          "f06_shark": "comparison", "ai_20261218_1533": "comparison", "ai_20261219_2139": "comparison",
          "f02_octopus": "animals", "f04_wombat": "animals", "f01_venus": "space", "ai_20261218_2132": "space",
          "ai_20261217_2136": "trivia", "ai_20261219_1545": "trivia", "ep01_literal": "leo_situation"}
MIN_HOURS = 24  # younger videos haven't settled yet


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def angle_of(row):
    if row["id"] in LEGACY:
        return LEGACY[row["id"]]
    if row.get("format") == "literal_friend":
        return "leo_numbered_part"
    return row.get("activity") or row.get("format") or "?"


def rows_from(text):
    return [r for r in csv.DictReader(io.StringIO(text or "")) if _f(r.get("hours_live")) >= MIN_HOURS]


def angle_scores(rows):
    """-> {angle: (score, number of videos)}"""
    if not rows:
        return {}
    med = max(1.0, statistics.median(_f(r["views"]) for r in rows))
    by = {}
    for r in rows:
        by.setdefault(angle_of(r), []).append(_f(r["views"]) / med)
    return {a: ((sum(v) + 1.0) / (len(v) + 1), len(v)) for a, v in by.items()}


def choose(ideas, rows, queued_angles=(), rnd=random):
    """Pick the next idea. Ideas nearer the top of the file win ties. Avoids three of one angle in a row."""
    if not ideas:
        return None, "no ideas left"
    sc = angle_scores(rows)
    angles = list(dict.fromkeys(i.get("angle", "?") for i in ideas))
    recent = list(queued_angles)[-2:]
    if len(angles) > 1 and len(recent) == 2 and recent[0] == recent[1] and recent[0] in angles:
        angles.remove(recent[0])
    waiting = {a: list(queued_angles).count(a) for a in angles}
    if rnd.random() < 0.7:
        best = max(angles, key=lambda a: sc.get(a, (1.0, 0))[0])
        why = "copying the best angle"
    else:
        best = min(angles, key=lambda a: sc.get(a, (1.0, 0))[1] + waiting[a])
        why = "testing a less-tried angle"
    s, n = sc.get(best, (1.0, 0))
    return next(i for i in ideas if i.get("angle", "?") == best), "%s: %s (score %.1f from %d videos)" % (why, best, s, n)
