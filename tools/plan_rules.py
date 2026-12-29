"""Checks the "plan" of an entry in ideas/fried.json against ideas/kit_list.json. Used by check_ideas.py.

A plan says which ready-made picture belongs to every script line. The PC films only what is in the kit and never fakes the rest.
"""
import json
import os

KIT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ideas", "kit_list.json")
KEYS = {"act", "act2", "face", "face2", "thing", "second", "world", "light", "fx", "motion", "sign", "turn", "view", "front", "whip", "hold"}
HEAD = {"home", "move", "again", "thing", "little", "group", "things", "last"}


def load(path=KIT):
    k = json.load(open(path, encoding="utf-8"))
    part = lambda name: next(v for n, v in k.items() if n.startswith(name))
    return {"places": set(part("places")), "people": set(part("people")), "groups": set(part("groups")), "hats": set(part("hats")),
            "furniture": set(part("furniture")), "moves": part("moves"), "shots": set(part("shots")), "acts": set(part("acts")),
            "faces": set(part("faces")), "light": set(part("light")), "fx": set(part("fx")), "motion": set(part("motion")) | {"lead"},
            "never": next(x for x in k["how_to_add_an_episode"] if "Not allowed:" in x).split("Not allowed:")[1]}


def problems(idea, lines, K=None):
    """lines = the script lines as fried_rules reads them. -> what is wrong with idea["plan"] (empty = good)"""
    K, bad, have, head = K or load(), [], [], {}
    known = {"act": K["acts"] | set(K["moves"]), "face": K["faces"], "world": K["places"], "light": K["light"], "fx": K["fx"], "motion": K["motion"]}
    known.update(act2=known["act"], face2=K["faces"])

    def thing(where, t):
        w = t.split("+")
        if t in K["furniture"] or t.startswith("sign:") or w[0] in K["people"] and all(h in K["hats"] for h in w[1:]):
            return
        if t.isascii():
            bad.append("plan %s: the kit has no '%s'" % (where, t))
        elif t.replace("\ufe0f", "") in K["never"]:
            bad.append("plan %s: %s isn't allowed" % (where, t))

    for row in idea["plan"]:
        w = row.split()
        if not w:
            continue
        if "=" in w[0]:
            head.update(q.split("=", 1) for q in w if "=" in q)
            continue
        if not w[0].isdigit() or len(w) < 2:
            bad.append("plan: can't read '%s'" % row)
            continue
        n = int(w[0])
        have.append(n)
        if w[1] not in K["shots"] and w[1] != "again":
            bad.append("plan %d: no shot called %s" % (n, w[1]))
        for q in w[2:]:
            k, is_key, v = q.partition("=")
            if not is_key:
                for p in q.split(","):
                    if p not in K["groups"]:
                        thing(n, p)
            elif k not in KEYS:
                bad.append("plan %d: what is %s?" % (n, k))
            elif k in ("thing", "second"):
                thing(n, v)
            elif k in known and v not in known[k]:
                bad.append("plan %d: %s is unknown" % (n, q))
    bad += ["plan line 1: what is %s?" % k for k in head if k not in HEAD]
    bad += ["plan line 1: %s= is missing" % k for k in ("home", "move", "again") if k not in head]
    if head.get("home") and head["home"] not in K["places"]:
        bad.append("plan line 1: no place called " + head["home"])
    if head.get("move") and head["move"] not in K["moves"]:
        bad.append("plan line 1: no move called " + head["move"])
    elif "needs a thing" in K["moves"].get(head.get("move"), "") and not head.get("thing"):
        bad.append("plan line 1: this move needs thing=")
    for k in ("again", "thing", "little", "last", "group", "things"):
        for t in filter(None, head.get(k, "").split(",")):
            thing("line 1", t)
    want = [x["pic"] for x in lines if x["part"] != "drop"]
    if sorted(have) != want:
        bad.append("plan: needs exactly one line for each of %s, it has %s" % (want, sorted(have)))
    return bad
