"""Ontdek jouself: get to know your interests, abilities, values and work style, and explore careers.
Afrikaans with an English switch. Answers are kept per 'run' so the test can be repeated (e.g. every year)."""
import random
import time

import engine as E
from engine import ApiError

from . import content as C

KEY = "ontdek"
ICON = "🧭"
TITLE = {"en": "Discover yourself", "nl": "Ontdek jezelf"}
DESC = {"en": "Interests, strengths, values and careers (Afrikaans/English)",
        "nl": "Interesses, sterke punten, waarden en beroepen (Afrikaans/Engels)"}
TTS_LANG, TTS_AZURE, TTS_PIPER = None, None, None
MODE_NAMES = {}
GET_ACTIONS = ("items", "results", "beroepe")


def phrases():
    return set()


def ensure(con):
    con.execute("""CREATE TABLE IF NOT EXISTS ontdek (user_id INTEGER, run INTEGER, qid TEXT, value INTEGER, ms INTEGER, ts INTEGER,
                   PRIMARY KEY (user_id, run, qid))""")
    con.execute("""CREATE TABLE IF NOT EXISTS ontdek_runs (user_id INTEGER, run INTEGER, groep TEXT, started INTEGER,
                   PRIMARY KEY (user_id, run))""")


def current_run(con, uid):
    r = con.execute("SELECT run, groep, started FROM ontdek_runs WHERE user_id=? ORDER BY run DESC LIMIT 1", (uid,)).fetchone()
    return dict(r) if r else None


def answers(con, uid, run):
    return {r["qid"]: r for r in con.execute("SELECT qid, value, ms FROM ontdek WHERE user_id=? AND run=?", (uid, run))}


# ---------- items ----------
def rot(cells, k):
    for _ in range(k):
        cells = [(y, -x) for x, y in cells]
    return cells


def norm(cells):
    mx, my = min(x for x, _ in cells), min(y for _, y in cells)
    return sorted((x - mx, y - my) for x, y in cells)


def mirror(cells):
    return [(-x, y) for x, y in cells]


def gen_puzzles():
    """All puzzles incl. generated rotation and cube-net ones: qid -> puzzle."""
    out = {f"p{i}": dict(pz) for i, pz in enumerate(C.PUZZELS)}
    for i, (shape, lvl) in enumerate(C.ROT_SHAPES):
        out[f"rot{i}"] = {"area": "ruimte", "lvl": lvl, "kind": "rot", "shape": shape,
                          "q": C.t("Watter vorm is DIESELFDE as die eerste een, net gedraai (nie omgekeer of gespieël nie)?",
                                   "Which shape is the SAME as the first one, only turned (not flipped or mirrored)?"),
                          "why": C.t("Die ander drie is spieëlbeelde: jy sou hulle moes omdraai.", "The other three are mirror images: you would have to flip them.")}
    for i, good in enumerate(C.NET_GOOD):
        out[f"net{i}"] = {"area": "ruimte", "lvl": 3, "kind": "net", "good": good,
                          "q": C.t("Watter uitleg kan jy tot 'n kubus vou?", "Which pattern can you fold into a cube?"),
                          "why": C.t("Die ander het vlakke wat oor mekaar sou val, of te veel in een ry.", "The others have faces that would overlap, or too many in one row.")}
    return out


PUZZLES = gen_puzzles()


def build_puzzle(qid, seed):
    """Options (in display order) and index of the right answer. Deterministic per user/run."""
    pz = PUZZLES[qid]
    rnd = random.Random(seed)
    if pz.get("kind") == "rot":
        shape = pz["shape"]
        good = norm(rot(shape, rnd.choice([1, 2, 3])))
        bad = [norm(rot(mirror(shape), k)) for k in rnd.sample([0, 1, 2, 3], 3)]
        opts = [{"cells": good}] + [{"cells": c} for c in bad]
        extra = {"shape": norm(shape)}
    elif pz.get("kind") == "net":
        opts = [{"cells": pz["good"]}] + [{"cells": c} for c in C.NET_BAD]
        extra = {}
    else:
        opts = [o if isinstance(o, dict) else {"af": o, "en": o} for o in pz["opts"]]
        extra = {"svg": pz.get("svg")} if pz.get("svg") else {}
    order = list(range(len(opts)))
    rnd.shuffle(order)
    return [opts[i] for i in order], order.index(0), extra


def item_list(groep):
    junior = groep == "junior"
    interests = [f"i{i}" for i, (_, _, j) in enumerate(C.STELLINGS) if j or not junior]
    areas = {}
    for a in C.AREAS:
        ids = [q for q, pz in PUZZLES.items() if pz["area"] == a and (pz["lvl"] <= 2 if junior else True)]
        areas[a] = ids
    return {"interests": interests, "areas": areas, "values": [f"w:{k}" for k in C.WAARDES], "style": [f"s:{k}" for k, _, _ in C.STYL]}


def section_status(con, uid, run):
    il = item_list(run["groep"])
    got = answers(con, uid, run["run"])
    def cnt(ids):
        return {"done": sum(1 for i in ids if i in got), "total": len(ids)}
    secs = [{"key": "interests", **cnt(il["interests"])}]
    for a, ids in il["areas"].items():
        secs.append({"key": "area:" + a, **cnt(ids)})
    secs.append({"key": "values", **cnt(il["values"])})
    secs.append({"key": "style", **cnt(il["style"])})
    return secs


# ---------- results ----------
def compute(con, uid, run):
    il = item_list(run["groep"])
    got = answers(con, uid, run["run"])
    # interests per type 0-100
    per = {k: [] for k in C.TIPES}
    for q in il["interests"]:
        if q in got:
            per[C.STELLINGS[int(q[1:])][0]].append(got[q]["value"])
    interests = {k: round((sum(v) / len(v) - 1) * 25) if v else None for k, v in per.items()}
    # abilities: weighted by level
    abil = {}
    for a, ids in il["areas"].items():
        done = [q for q in ids if q in got]
        if not done:
            abil[a] = None
            continue
        w = sum(PUZZLES[q]["lvl"] for q in done)
        s = sum(PUZZLES[q]["lvl"] for q in done if got[q]["value"] == 1)
        selfr = got.get("self:" + a)
        abil[a] = {"pct": round(100 * s / w), "right": sum(1 for q in done if got[q]["value"] == 1), "n": len(done), "total": len(ids),
                   "self": selfr["value"] if selfr else None, "sec": round(sum(got[q]["ms"] or 0 for q in done) / 1000)}
    values = {k: got[f"w:{k}"]["value"] if f"w:{k}" in got else None for k in C.WAARDES}
    style = {k: got[f"s:{k}"]["value"] if f"s:{k}" in got else None for k, _, _ in C.STYL}
    have_int = all(v is not None for v in interests.values())
    matches = []
    if have_int:
        for c in C.BEROEPE:
            ws = [1.0, 0.6, 0.35]
            fi = sum(w * interests[l] for w, l in zip(ws, c["code"])) / sum(ws[:len(c["code"])])
            ab = [abil[a]["pct"] for a in c["abil"] if abil.get(a)]
            fa = sum(ab) / len(ab) if ab else 50
            vv = [values[v] for v in c["vals"] if values.get(v)]
            fv = (sum(vv) / len(vv) - 1) * 25 if vv else 50
            score = 0.65 * fi + 0.2 * fa + 0.15 * fv
            why = {"tipes": [l for l in c["code"] if interests[l] >= 60],
                   "abil": [a for a in c["abil"] if abil.get(a) and abil[a]["pct"] >= 60],
                   "vals": [v for v in c["vals"] if values.get(v, 0) and values[v] >= 4]}
            matches.append({"id": c["id"], "score": round(score), "why": why})
        matches.sort(key=lambda m: -m["score"])
    top = sorted([k for k in interests if interests[k] is not None], key=lambda k: -interests[k])
    return {"groep": run["groep"], "run": run["run"], "started": run["started"], "interests": interests, "top": top[:3],
            "abilities": abil, "values": values, "style": style, "matches": matches[:15], "ready": have_int}


# ---------- API ----------
def handle(action, ctx):
    con, me = ctx.con, ctx.me
    ensure(con)
    uid = me["id"]

    if action == "home":
        run = current_run(con, uid)
        return {"name": me["name"], "run": run, "sections": section_status(con, uid, run) if run else [],
                "runs": con.execute("SELECT COUNT(*) FROM ontdek_runs WHERE user_id=?", (uid,)).fetchone()[0]}

    if action == "start":
        groep = ctx.body().get("groep")
        if groep not in ("junior", "senior"):
            raise ApiError(400, "groep")
        run = current_run(con, uid)
        n = (run["run"] if run else 0) + 1
        con.execute("INSERT INTO ontdek_runs(user_id, run, groep, started) VALUES(?,?,?,?)", (uid, n, groep, int(time.time())))
        return {"run": n}

    if action == "items":
        run = current_run(con, uid)
        if not run:
            raise ApiError(400, "no run")
        sec = ctx.qs.get("section", [""])[0]
        il = item_list(run["groep"])
        got = answers(con, uid, run["run"])
        rnd = random.Random(f"{uid}-{run['run']}-{sec}")
        if sec == "interests":
            ids = list(il["interests"])
            rnd.shuffle(ids)
            items = [{"qid": q, "text": C.STELLINGS[int(q[1:])][1], "value": got[q]["value"] if q in got else None} for q in ids]
            return {"kind": "likert", "scale": [{"e": e, "t": t} for e, t in C.LIKERT], "items": items,
                    "intro": C.t("Hoe lekker sou jy dit vind om dit te doen? Daar is geen regte of verkeerde antwoorde nie. Dink nie te lank nie!",
                                 "How much would you enjoy doing this? There are no right or wrong answers. Don't think too long!")}
        if sec == "values":
            items = [{"qid": f"w:{k}", "text": v, "value": got[f"w:{k}"]["value"] if f"w:{k}" in got else None} for k, v in C.WAARDES.items()]
            return {"kind": "likert", "scale": [{"e": e, "t": t} for e, t in C.BELANGRIK], "items": items,
                    "intro": C.t("Hoe belangrik is dit vir jou in jou latere werk?", "How important is this to you in your future job?")}
        if sec == "style":
            items = [{"qid": f"s:{k}", "left": l, "right": r, "value": got[f"s:{k}"]["value"] if f"s:{k}" in got else None} for k, l, r in C.STYL]
            return {"kind": "style", "items": items,
                    "intro": C.t("Wat pas die beste by jou? Kies 'n plek tussen die twee kante.", "What suits you best? Pick a spot between the two sides.")}
        if sec.startswith("area:") and sec[5:] in C.AREAS:
            a = sec[5:]
            ids = sorted(il["areas"][a], key=lambda q: (PUZZLES[q]["lvl"], rnd.random()))
            items = []
            for q in ids:
                opts, _, extra = build_puzzle(q, f"{uid}-{run['run']}-{q}")
                it = {"qid": q, "q": PUZZLES[q]["q"], "opts": opts, "lvl": PUZZLES[q]["lvl"], "kind": PUZZLES[q].get("kind", "mc"), **extra}
                if q in got:
                    it["done"] = got[q]["value"]
                items.append(it)
            ar = C.AREAS[a]
            return {"kind": "puzzles", "area": a, "name": ar["naam"], "emoji": ar["emoji"], "about": ar["oor"],
                    "self_q": ar["self"], "self_scale": [{"e": e, "t": t} for e, t in C.SELF],
                    "self": got[f"self:{a}"]["value"] if f"self:{a}" in got else None, "items": items}
        raise ApiError(404, "section")

    if action == "answer":
        run = current_run(con, uid)
        if not run:
            raise ApiError(400, "no run")
        b = ctx.body()
        qid = str(b.get("qid") or "")
        valid = (qid.startswith("i") and qid[1:].isdigit() and int(qid[1:]) < len(C.STELLINGS)) or \
                (qid.startswith("w:") and qid[2:] in C.WAARDES) or (qid.startswith("s:") and qid[2:] in {k for k, _, _ in C.STYL}) or \
                (qid.startswith("self:") and qid[5:] in C.AREAS) or qid in PUZZLES
        if not valid:
            raise ApiError(400, "qid")
        ms = max(0, min(3_600_000, int(b.get("ms") or 0)))
        res = {}
        if qid in PUZZLES:
            opts, right, _ = build_puzzle(qid, f"{uid}-{run['run']}-{qid}")
            choice = int(b.get("choice", -1))
            value = 1 if choice == right else 0
            res = {"correct": bool(value), "right": right, "why": PUZZLES[qid].get("why")}
            exists = con.execute("SELECT value FROM ontdek WHERE user_id=? AND run=? AND qid=?", (uid, run["run"], qid)).fetchone()
            if exists:                                   # first answer counts
                return {**res, "correct": bool(exists["value"]), "again": True}
        else:
            value = max(1, min(5, int(b.get("value") or 3)))
        con.execute("INSERT OR REPLACE INTO ontdek(user_id, run, qid, value, ms, ts) VALUES(?,?,?,?,?,?)",
                    (uid, run["run"], qid, value, ms, int(time.time())))
        return {"ok": True, **res}

    if action == "results":
        u = ctx.target_user()
        run = current_run(con, u["id"])
        if not run:
            return {"user": {"id": u["id"], "name": u["name"]}, "none": True}
        r = compute(con, u["id"], run)
        prev = con.execute("SELECT run, groep, started FROM ontdek_runs WHERE user_id=? AND run<? ORDER BY run DESC LIMIT 1",
                           (u["id"], run["run"])).fetchone()
        r["previous"] = compute(con, u["id"], dict(prev))["interests"] if prev else None
        r["user"] = {"id": u["id"], "name": u["name"]}
        return r

    if action == "beroepe":
        return {"beroepe": C.BEROEPE, "tipes": C.TIPES, "areas": {k: {"emoji": v["emoji"], "naam": v["naam"]} for k, v in C.AREAS.items()},
                "waardes": C.WAARDES, "vakke": C.SUBJECTS, "routes": C.ROUTES, "styl": C.STYL}

    raise ApiError(404, "Unknown")
