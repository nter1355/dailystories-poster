"""The rules for ideas/fried.json, used by check_ideas.py. A copy of fried\\scripts\\check_scripts.py on the PC: change it there.

read(folder) -> [{"id", "place", "lines": [...]}]   (voices, captions and the animator use this too)
a line: {"who", "text", "punch", "see", "how" (direction for the voice), "part", "take" (which passage), "pause" or "beats" (pictures without words), "pic" (which picture function, s<pic> in episodes)}

drop_*.txt   the new shape, see the notes at the top of drop_a.txt: story, reality, silence, drop, calm
bank_*.txt   first versions, only a store of jokes: they have no "Do that again" yet and can't be filmed
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BLOCKED = re.compile(r"(?i)\b(kick the bucket|bite the bullet|dead|death|die[ds]?|dying|kill\w*|murder\w*|gun\w*|bullet\w*|"
                     r"shoot\w*|knife|knives|stab\w*|bomb\w*|blood\w*|bleed\w*|weapon\w*|drug\w*|drunk|beer|wine|"
                     r"vodka|alcohol|smok\w*|cigar\w*|vape|casino|gambl\w*|sexy|naked|suicide|grave|corpse|ghost|"
                     r"fart|farts|farted|farting|poop\w*|pee|peed|butt|toilet\w*|vomit\w*|puke\w*|burp\w*|booger\w*|snot|"
                     r"let it rip|stoned|weed|geeked|raccoon|shampoo)\b")
PARTS = ("story", "reality", "silence", "drop", "calm")
WORDS = (100, 140)
LONGEST = 40.0                                              # seconds before the silence, as seconds() counts them


def _line(s, where):
    left, _, see = s.partition(" | ")
    m = re.fullmatch(r"([A-Z])\s+(?:\[([^\]]+)\]\s+)?(.+)", left)
    assert m, "%s: %s" % (where, s)
    text = m.group(3).strip()
    return {"who": m.group(1), "how": m.group(2) or "", "text": text.lstrip("*").strip(), "punch": text.startswith("*"), "see": see.strip()}


def _file(fn, new):
    return _parse(open(fn, encoding="utf-8-sig"), os.path.basename(fn), new)


def from_idea(i):
    """An entry of ideas/fried.json: its "script" is a list with the same lines as in drop_a.txt."""
    return _parse(["== %s | %s" % (i["id"], i.get("place", "?"))] + i["script"], i["id"], True)[0]


def _parse(lines, name, new):
    eps, part, take, last, pic = [], "story", 0, None, 0
    for n, raw in enumerate(lines, 1):
        s, where = raw.strip(), "%s line %d" % (name, n)
        if s.startswith("#"):
            continue
        if not s:
            last = None
            continue
        if s.startswith("=="):
            i, place = [x.strip() for x in s[2:].split("|")]
            eps.append({"id": i, "place": place, "drop": new, "lines": []})
            part, take, last, pic = "story", 0, None, 0
            continue
        if new and s.startswith("---"):
            part, last = s.strip("- "), None
            assert part in PARTS, where + ": unknown part " + part
            continue
        pic += 1
        if new and s.startswith("x "):                      # taken out: the other pictures keep their numbers
            continue
        if new and s[0] in "/~":
            k, _, see = s[1:].partition("|")
            eps[-1]["lines"].append({"who": "", "how": "", "text": "", "punch": False, "see": see.strip(), "part": part, "take": -1, "pic": pic - 1, ("beats" if s[0] == "~" else "pause"): float(k)})
            last = None if s[0] == "~" else last
            continue
        x = _line(s, where)
        if x["who"] != last:                                # another person or an empty line: a new passage
            take, last = take + 1, x["who"]
        eps[-1]["lines"].append(dict(x, part=part, take=take, pic=pic - 1))
    return eps


IDEAS = ""                                                  # (only used on the PC)


def read(folder=HERE):
    """All scripts. A script that is in drop_*.txt and in ideas/fried.json counts as it is in drop_*.txt."""
    new = [e for f in sorted(glob.glob(os.path.join(folder, "drop_*.txt"))) for e in _file(f, True)]
    have = {e["id"] for e in new}
    if folder == HERE and os.path.exists(IDEAS):
        new += [from_idea(i) for i in json.load(open(IDEAS, encoding="utf-8")) if i["id"] not in have]
        have = {e["id"] for e in new}
    return new + [e for f in sorted(glob.glob(os.path.join(folder, "bank_*.txt"))) for e in _file(f, False) if e["id"] not in have]


def words(t):
    return re.findall(r"[\w'\-]+", t)


def seconds(e):
    """About how long the story takes with a real voice: measured from three narrators, Dec 28. Cut words, never speed him up."""
    S = [x for x in e["lines"] if x["text"] and x["part"] in ("story", "reality")]
    inside = sum(max(0, len(re.findall(r"[.!?]", x["text"])) - 1) for x in S)
    return .70 * len(S) + .21 * sum(len(words(x["text"])) for x in S) + .25 * inside - .3 + sum(x.get("pause", 0) for x in e["lines"])


def problems(e):
    L, out = e["lines"], []
    say = [x for x in L if x["text"]]
    n = sum(len(words(x["text"])) for x in say)
    swears = sum(len(re.findall(r"(?i)\bfuck\w*", x["text"])) for x in say)
    if not e["drop"]:
        return ["old shape: write its 'Do that again' ending"], {"words": n, "swears": swears}
    part = lambda p: [x for x in L if x["part"] == p]
    rev = next((i for i, x in enumerate(L) if i and x["punch"]), None)
    before = sum(len(words(x["text"])) for x in L[:rev]) if rev is not None else 99
    if not L[0]["text"].startswith("You're so fucking fried"):
        out.append("hook must start with You're so fucking fried")
    if before > 20:
        out.append("%d words before the reveal" % before)
    if not WORDS[0] <= n <= WORDS[1]:
        out.append("%d words" % n)
    if seconds(e) > LONGEST:
        out.append("about %.1f s before the silence, it has to be under %.0f: cut words" % (seconds(e), LONGEST))
    if not 3 <= swears <= 6:
        out.append("%d swears" % swears)
    if [x["text"] for x in part("silence") if x["text"]] != ['"Do that again."']:
        out.append('the silence needs exactly one line: "Do that again."')
    if not 2 <= len([x for x in part("reality") if x["text"]]) <= 4:
        out.append("reality needs 2 to 4 lines")
    m = part("drop")
    if sum(x.get("beats", 0) for x in m) != 32:
        out.append("the music part has %g beats, it needs 32" % sum(x.get("beats", 0) for x in m))
    if any(x["text"] for x in m):
        out.append("nobody talks in the music part")
    if m and m[0].get("beats", 9) > 2:
        out.append("the first picture on the drop is longer than 2 beats")
    if any(x.get("beats", 0) > 2 for x in m[:-3]):
        out.append("a cut every 1 or 2 beats (only one of the last three may be longer)")
    if len([x for x in part("calm") if x["text"]]) != 1:
        out.append("exactly one calm line at the end")
    for x in say:
        if not x["how"]:
            out.append("no direction for: " + x["text"])
        if len(words(x["text"])) > 17:
            out.append("long line: " + x["text"])
    size = {}
    for x in say:
        size[x["take"]] = size.get(x["take"], 0) + len(re.findall(r"[.!?]", x["text"]))
    if any(v > 5 for v in size.values()):
        out.append("a passage has more than 5 sentences")
    for x in L:
        b = BLOCKED.search(x["text"] + " " + x["see"])
        if b:
            out.append("blocked word '%s' in: %s" % (b.group(0), x["text"] or x["see"]))
        if not x["see"]:
            out.append("no picture for: " + x["text"])
    return out, {"words": n, "seconds": round(seconds(e), 1), "swears": swears, "shots": len(L), "passages": len(size), "before the reveal": "%d words" % before}


if __name__ == "__main__":
    eps, bad, old = read(), 0, 0
    for e in eps:
        p, info = problems(e)
        if not e["drop"]:
            old += 1
            if "-v" in sys.argv:
                print("old    %-18s %s" % (e["id"], info))
            continue
        bad += bool(p)
        print("%-6s %-18s %s %s" % ("FIX" if p else "ok", e["id"], info, "; ".join(p)))
    ids = [e["id"] for e in eps]
    print("%d in the new shape, %d to fix, %d still in the old shape%s" % (len(eps) - old, bad, old, "" if len(ids) == len(set(ids)) else ", DOUBLE IDS"))
    sys.exit(1 if bad else 0)
