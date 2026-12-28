"""python3 tools/report.py  -> what is working on each page, and how many videos and ideas are left."""
import csv, json, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "tools"))
import learn
for name, vids, posted, stats, ideas in (
        ("dailystories1355", "videos", "posted.json", "stats.csv", ("leo_themes.json", "fried.json")),
        ("the.moar.u.know", "videos_moar", "posted_the_moar_u_know.json", "stats_the_moar_u_know.csv", ("facts.json",))):
    p = lambda *a: os.path.join(HERE, *a)
    text = open(p(stats), encoding="utf-8").read()
    man = json.load(open(p(vids, "manifest.json"), encoding="utf-8"))
    done = {x["id"] for x in json.load(open(p(posted), encoding="utf-8"))}
    used = {m.get("idea_id") or m.get("fact_id") for m in man}
    print("\n== @%s" % name)
    print("angle scores (1.0 = this page's normal):")
    for a, (s, n) in sorted(learn.angle_scores(learn.rows_from(text)).items(), key=lambda kv: -kv[1][0]):
        print("  %.2f  %-20s %d video(s)" % (s, a, n))
    rows = list(csv.DictReader(text.splitlines()))
    rows.sort(key=lambda r: -learn._f(r["views"]))
    print("videos, best first (views | swiped away in first 3s % | avg watch s | saves | shares | hours live):")
    for r in rows:
        print("  %5s | %5s | %4.1f | %2s | %2s | %5s | %s" % (r["views"], r["reels_skip_rate"], learn._f(
            r["ig_reels_avg_watch_time"]) / 1000, r["saved"], r["shares"], r["hours_live"], r["hook"]))
    print("waiting to post:", [m["hook"] for m in man if m["id"] not in done and not m.get("skip")])
    for fn in ideas:
        print("unused ideas in %s:" % fn, [i["id"] for i in json.load(open(p("ideas", fn), encoding="utf-8")) if i["id"] not in used])
    d = learn.drop_compare(learn.rows_from(text))
    if d["with"][1]:
        print("fried with 'Do that again': %d views (%d videos), without: %d (%d). Share of the next ones that should have it: %.2f" % (*d["with"], *d["without"], d["use"]))
