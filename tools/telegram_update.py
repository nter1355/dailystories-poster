"""Texts Narek on Telegram: one summary after the nightly stats refresh, and at most one problem alert a day.

Run by the GitHub Action after every posting pass. Needs the TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID secrets;
without them it does nothing. It never changes posts, stats or ideas.   --dry-run prints instead of sending.
"""
import csv, datetime as dt, json, os, re, sys, urllib.error, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(HERE, "telegram_state.json")
PAGES = (("dailystories1355", "videos", "posted.json", "stats.csv", "leo_themes.json"),
         ("the.moar.u.know", "videos_moar", "posted_the_moar_u_know.json", "stats_the_moar_u_know.csv", "facts.json"))
PROBLEM = re.compile(r"FAILED|STOPPED|NOT WORKING|Traceback|Nothing left to post|error|expired|couldn't", re.I)
DRY = "--dry-run" in sys.argv


def load(path, default):
    try:
        with open(os.path.join(HERE, path), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def send(text):
    if DRY:
        print(text + "\n")
        return True
    token, chat = os.environ["TELEGRAM_BOT_TOKEN"].strip(), os.environ["TELEGRAM_CHAT_ID"].strip()
    data = urllib.parse.urlencode({"chat_id": chat, "text": text[:4000], "disable_web_page_preview": "true"}).encode()
    try:
        with urllib.request.urlopen("https://api.telegram.org/bot%s/sendMessage" % token, data, timeout=30):
            return True
    except urllib.error.HTTPError as e:
        why = {401: "the bot token is wrong", 404: "the bot token is wrong", 403: "press Start in the bot's chat first",
               400: "the chat ID is wrong, or you haven't pressed Start in the bot's chat"}.get(e.code, "try again later")
        print("::warning::Telegram said no (%d): %s" % (e.code, why))
    except Exception as e:  # never print the address: it contains the token
        print("::warning::Couldn't reach Telegram (%s)" % type(e).__name__)
    return False


def log_text():
    try:
        with open(os.path.join(HERE, "autopost-log.txt"), encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def summary(day):
    out = ["Reels update, %s" % day]
    for name, vids, posted, stats, ideas in PAGES:
        out.append("\n@%s" % name)
        try:
            with open(os.path.join(HERE, stats), encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
        except OSError:
            rows = []
        if rows:
            best = max(rows, key=lambda r: num(r["views"]))
            out.append('Best ever: "%s", %s views' % (best["hook"], format(int(num(best["views"])), ",")))
            for r in sorted((r for r in rows if num(r["hours_live"]) < 24), key=lambda r: -num(r["views"])):
                out.append('New: "%s", %s views after %dh' % (r["hook"], format(int(num(r["views"])), ","), num(r["hours_live"])))
        man = load(os.path.join(vids, "manifest.json"), [])
        done = {x["id"] for x in load(posted, [])}
        used = {m.get("idea_id") or m.get("fact_id") for m in man}
        waiting = sum(1 for m in man if m["id"] not in done and not m.get("skip"))
        unused = sum(1 for i in load(os.path.join("ideas", ideas), []) if i["id"] not in used)
        out.append("%d videos waiting, %d unused ideas" % (waiting, unused))
        if waiting < 3 and unused:
            out.append('⚠️ Running low. On your PC, open B:\\LocalAI\\reels and double-click "3 - START REEL FACTORY".')
        elif waiting < 3:
            out.append("⚠️ Running low, and there are no ideas left. Ask Claude for more.")
    bad = sum(1 for l in log_text().splitlines() if l.startswith("[" + day) and "FAILED" in l)
    out.append("\n" + ("⚠️ %d failed post(s) that day" % bad if bad else "No failed posts."))
    return "\n".join(out)


def problem():
    """-> what went wrong in this pass, or ''"""
    if os.environ.get("POST_OUTCOME", "success") != "skipped":
        last = log_text().rsplit("\n===== ", 1)[-1]
        hits = [l for l in last.splitlines()[1:] if PROBLEM.search(l)]
        if hits:
            return hits[-1][:400]
    if os.environ.get("JOB_STATUS") == "failure":
        return "The posting job on GitHub failed. Open the Actions tab in the repo to see why."
    return ""


def main():
    if not DRY and not (os.environ.get("TELEGRAM_BOT_TOKEN") and os.environ.get("TELEGRAM_CHAT_ID")):
        print("Telegram isn't set up yet, skipping.")
        return
    state = load(STATE, {})
    before = dict(state)
    today, day = str(dt.date.today()), load("cloud_state.json", {}).get("stats_day")
    bad = problem()
    if bad and state.get("alert_day") != today and send("⚠️ Reels problem\n" + bad):
        state["alert_day"] = today
    if day and state.get("summary_day") != day and send(summary(day)):
        state["summary_day"] = day
    if state != before and not DRY:
        with open(STATE, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)


if __name__ == "__main__":
    main()
