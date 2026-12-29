"""python3 tools/check_ideas.py  -> run before every push. Exit code 1 = something would break or isn't allowed."""
import json, os, re, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAY = {"pop", "hold", "smash", "throw", "drop", "fly", "rain", "grow", "spin", "action", "wait", "say"}
WHO = {"boss", "coach", "agent", "mom", "maya", "teacher", "sofia"}
SCENES = {"kitchen", "bedroom", "cafe", "street", "class", "park", "gym", "airport", "lab",
          "stage", "restaurant", "office", "car", "camp", "store", "garage", "hotel", "plane"}
BAD = re.compile(r"(?i)\b(dead|death|die[ds]?|dying|kill\w*|murder\w*|gun\w*|bullet\w*|shoot\w*|knife|stab\w*|bomb\w*|blood\w*|"
                 r"weapon\w*|drug\w*|drunk|beer|wine|vodka|alcohol|smok\w*|vape|casino|gambl\w*|sexy|naked|suicide|grave|ghost|"
                 r"farts?|farting|poop\w*|pee|butt|toilet\w*|vomit\w*|puke\w*)\b")
BADE = "\U0001F52B\U0001F4A3\U0001F52A\u2694\U0001F489\U0001F48A\U0001F37A\U0001F377\U0001F6AC\u2620\U0001F351\U0001F346\U0001F4A9"
sys.path.insert(0, os.path.join(HERE, "tools"))
import fried_rules
import plan_rules
err = []
used_hooks = {}
for fn in ("leo_themes.json", "facts.json", "fried.json"):
    ideas = json.load(open(os.path.join(HERE, "ideas", fn), encoding="utf-8"))
    ids = [i["id"] for i in ideas]
    err += ["%s: duplicate id %s" % (fn, x) for x in set(ids) if ids.count(x) > 1]
    for i in ideas:
        w = i["id"]
        txt = json.dumps(i, ensure_ascii=False)
        m = BAD.search(txt)
        if m or any(e in txt for e in BADE):
            err.append("%s: blocked word or emoji %s" % (w, m.group(0) if m else ""))
        need = ["hook", "angle"] + (["caption", "end_line", "gags"] if "leo" in fn else ["caption", "place", "move", "again", "script"] if "fried" in fn else
                ["title1", "line1", "props1", "react", "title2", "line2", "props2", "title3", "line3", "props3", "punch",
                 "caption_line", "caption_detail", "tags", "sources"])
        err += ["%s: missing %s" % (w, k) for k in need if not i.get(k)]
        if len(i.get("hook", "")) > 60:
            err.append("%s: hook over 60 characters" % w)
        if re.search(r"(?i)\b(pt|part)\.?\s*\d", i.get("hook", "")):
            err.append("%s: no part numbers in hooks" % w)
        first = (i.get("caption") or i.get("caption_line") or "").strip().lower()
        if first in used_hooks:
            err.append("%s: caption's first line must be unique (same as %s)" % (w, used_hooks[first]))
        used_hooks[first] = w
        if "fried" in fn:                                   # only this series may swear, and not in its caption
            if not i["id"].startswith("fried_") or not i.get("angle", "").startswith("fried_"):
                err.append("%s: id and angle start with fried_" % w)
            if re.search(r"(?i)fuck|shit", i.get("caption", "")):
                err.append("%s: no swearing in the caption" % w)
            try:
                err += ["%s: %s" % (w, x) for x in fried_rules.problems(fried_rules.from_idea(i))[0]]
                if i.get("plan"):
                    err += ["%s: %s" % (w, x) for x in plan_rules.problems(i, fried_rules.from_idea(i)["lines"])]
            except (AssertionError, KeyError, ValueError) as e:
                err.append("%s: can't read the script: %s" % (w, e))
        elif re.search(r"(?i)fuck|shit|\bass\b|bitch|damn", txt):
            err.append("%s: swearing is only for the fried series" % w)
        for g in i.get("gags", []):
            if g.get("payoff") not in PAY or g.get("speaker") not in WHO or g.get("scene") not in SCENES:
                err.append("%s: bad payoff/speaker/scene in '%s'" % (w, g.get("phrase")))
            if g.get("payoff") not in ("action", "wait", "say") and not g.get("prop"):
                err.append("%s: '%s' needs a prop" % (w, g.get("phrase")))
        if "leo" in fn and not 3 <= len(i.get("gags", [])) <= 4:
            err.append("%s: needs 3 or 4 gags" % w)
        if fn == "facts.json" and len(i.get("sources", [])) < 2 and w not in ("fx_moon_away",):
            err.append("%s: needs 2 sources" % w)
print("\n".join(err) or "all ideas OK")
sys.exit(1 if err else 0)
