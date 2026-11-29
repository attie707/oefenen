"""Aardrijkskunde (Dutch): theme 'Oceanen' WQ1-WQ6, practice for the test. Content in content.py."""
import datetime
import random
import re

import engine as E
from engine import ApiError

from . import content as C

KEY = "aardrijkskunde"
ICON = "🌊"
TITLE = {"en": "Geography: Oceans", "nl": "Aardrijkskunde: Oceanen"}
DESC = {"en": "Oceans, ecosystems, El Niño, plastic, climate and plates (WQ1–WQ6)",
        "nl": "Oceanen, ecosystemen, El Niño, plastic, klimaat en platen (WQ1–WQ6)"}
TTS_LANG, TTS_AZURE, TTS_PIPER = None, None, None
EXERCISES = {
    "begrippen": ("Begrippen kiezen", "Kies het goede begrip bij de uitleg, of de goede uitleg bij het begrip."),
    "typen": ("Begrippen typen", "Lees de uitleg en typ zelf het begrip. Dat is het echte werk!"),
    "vragen": ("Toetsvragen", "Vragen op R-, T1-, T2- en I-niveau, met uitleg na elk antwoord."),
    "volgorde": ("Zet in volgorde", "Hoe ontstaat een gyre, een wantij, El Niño…? Zet de stappen goed."),
    "kaart": ("Kaart", "Oceanen, gyres, plekken uit de naslag en Europa aanwijzen."),
    "toets": ("Oefentoets", "20 vragen door elkaar, met een cijfer aan het eind."),
}
MODE_NAMES = {k: v[0] for k, v in EXERCISES.items()}
LEVELS = {"R": "R · weten", "T1": "T1 · toepassen", "T2": "T2 · toepassen (nieuw)", "I": "I · inzicht"}


def phrases():
    return set()


# ---------- items ----------
def _plastic_questions():
    out = []
    years = sorted({y for _, y in C.PLASTIC})
    for name, y in C.PLASTIC:
        wrong = random.Random(name).sample([v for v in years if v != y] + [y * 10, max(2, y // 10)], 3)
        out.append({"wq": "wq4", "lvl": "R", "type": "mc", "q": f"Hoe lang duurt het voordat dit afbreekt: {name.lower()}?",
                    "answer": f"{y} jaar", "options": [f"{y} jaar"] + [f"{v} jaar" for v in wrong],
                    "why": "De levensduur van plastic: tas 20, wegwerpbeker 30, rietje 200, 6-pack ringen 400, flesje en bekertje 450, "
                           "koffiecup, luier en tandenborstel 500 jaar."})
    return out


QUESTIONS = {f"v{i}": q for i, q in enumerate(C.VRAGEN + _plastic_questions())}
TERMS = {f"b{i}": {"term": t, "uitleg": u, "wq": wq, "alts": alts} for i, (t, u, wq, alts) in enumerate(C.BEGRIPPEN)}
ORDERS = {f"o{i}": {"wq": wq, "q": q, "steps": steps} for i, (wq, q, steps) in enumerate(C.VOLGORDE)}
PLACES = {k: {"name": n, "map": m, "group": g, "wq": wq} for k, (n, m, g, wq) in C.KAART.items()}


def wq_of(ex, item):
    return {"begrippen": TERMS, "typen": TERMS, "vragen": QUESTIONS, "volgorde": ORDERS, "kaart": PLACES}[ex][item]["wq"]


def pool_for(ex, focus):
    src = {"begrippen": TERMS, "typen": TERMS, "vragen": QUESTIONS, "volgorde": ORDERS, "kaart": PLACES}[ex]
    if ex == "kaart" and focus in C.KAART_GROEPEN:
        return [k for k, p in PLACES.items() if p["group"] == focus]
    if focus in C.WQ:
        return [k for k, v in src.items() if v["wq"] == focus]
    return list(src)


def simple(s):
    return re.sub(r"[\s\-–]+", " ", E.normalize(s)).strip()


def days_left():
    d = (datetime.date.fromisoformat(C.TOETS_DATUM) - datetime.date.today()).days
    return d if d >= 0 else None


# ---------- building one question ----------
def build(ex, item):
    if ex == "begrippen":
        t = TERMS[item]
        same = [k for k, v in TERMS.items() if v["wq"] == t["wq"] and k != item]
        other = [k for k in TERMS if k != item and k not in same]
        distr = random.sample(same, min(3, len(same)))
        distr += random.sample(other, 3 - len(distr))
        if random.random() < 0.6:
            opts = [TERMS[k]["term"] for k in distr] + [t["term"]]
            q = {"kind": "choice", "text": "Welk begrip hoort bij deze uitleg?", "big": t["uitleg"], "answer": t["term"], "why": ""}
        else:
            opts = [TERMS[k]["uitleg"] for k in distr] + [t["uitleg"]]
            q = {"kind": "choice", "text": "Wat betekent dit begrip?", "big": t["term"], "answer": t["uitleg"], "why": "", "long": True}
        random.shuffle(opts)
        q["options"] = opts
        q["prompt_short"] = f"Begrip: {t['term']}"
        return q
    if ex == "typen":
        t = TERMS[item]
        first = t["term"][0]
        words = len(t["term"].split())
        hint = f"begint met '{first.upper()}'" + (f", {words} woorden" if words > 1 else "") + f", {len(t['term'].replace(' ', ''))} letters"
        return {"kind": "type", "text": "Welk begrip is dit? Typ het.", "big": t["uitleg"], "hint": hint, "answer": t["term"],
                "accept": [t["term"]] + t["alts"], "why": "", "prompt_short": f"Typ: {t['uitleg'][:60]}…"}
    if ex == "vragen":
        v = QUESTIONS[item]
        opts = list(v["options"])
        if v["type"] != "tf":
            random.shuffle(opts)
        return {"kind": "choice", "text": "", "big": v["q"], "options": opts, "answer": v["answer"], "why": v.get("why", ""),
                "lvl": v["lvl"], "tf": v["type"] == "tf", "prompt_short": v["q"]}
    if ex == "volgorde":
        o = ORDERS[item]
        items = list(o["steps"])
        while items == o["steps"]:
            random.shuffle(items)
        return {"kind": "order", "text": "Zet in de goede volgorde. Tik de stappen aan, van eerst naar laatst.", "big": o["q"],
                "items": items, "answer": o["steps"], "why": "", "prompt_short": o["q"]}
    if ex == "kaart":
        p = PLACES[item]
        group = [k for k, x in PLACES.items() if x["group"] == p["group"]]
        if random.random() < 0.5:
            return {"kind": "mapclick", "text": "Tik op de goede stip:", "big": p["name"], "map": p["map"], "dots": group,
                    "answer": item, "answer_name": p["name"], "why": "", "prompt_short": f"Waar ligt: {p['name']}"}
        others = [k for k in group if k != item]
        opts = [PLACES[k]["name"] for k in random.sample(others, min(3, len(others)))] + [p["name"]]
        random.shuffle(opts)
        return {"kind": "mapchoice", "text": "Wat ligt bij de oranje stip?", "big": "", "map": p["map"], "dots": group, "highlight": item,
                "options": opts, "answer": p["name"], "why": "", "prompt_short": f"Kaart: {p['name']}"}
    raise ApiError(400, "Onbekende oefening")


def check(q, given):
    if q["kind"] == "type":
        g = simple(given)
        if g in [simple(a) for a in q["accept"]]:
            return 2
        if E.strip_accents(g) in [E.strip_accents(simple(a)) for a in q["accept"]]:
            return 1
        return 0
    if q["kind"] == "order":
        return 2 if given.split("\n") == q["answer"] else 0
    if q["kind"] == "mapclick":
        return 2 if given == q["answer"] else 0
    return 2 if given == q["answer"] else 0


def public(q):
    hide = {"answer", "accept", "why", "prompt_short", "answer_name"}
    return {k: v for k, v in q.items() if k not in hide}


# ---------- API ----------
def handle(action, ctx):
    con, me = ctx.con, ctx.me
    uid = me["id"]

    if action == "home":
        mu = E.module_user(con, uid, KEY)
        steps = {}
        for ex in EXERCISES:
            rows = con.execute("SELECT result FROM answers WHERE user_id=? AND module=? AND mode=? ORDER BY id DESC LIMIT 20",
                               (uid, KEY, ex)).fetchall()
            steps[ex] = {"n": len(rows), "pct": round(50 * sum(r["result"] for r in rows) / len(rows)) if rows else None}
        wqs = []
        for k, name in C.WQ.items():
            rows = con.execute("SELECT result FROM answers WHERE user_id=? AND module=? AND cat1=? ORDER BY id DESC LIMIT 30",
                               (uid, KEY, k)).fetchall()
            wqs.append({"key": k, "name": name, "n": len(rows),
                        "pct": round(50 * sum(r["result"] for r in rows) / len(rows)) if rows else None})
        return {"name": me["name"], "xp": mu["xp"], "streak": E.streak(con, uid, KEY), "today": E.today_count(con, uid, KEY),
                "goal": E.DAILY_GOAL, "best": mu["best"], "days_left": days_left(), "toets_datum": C.TOETS_DATUM,
                "exercises": [{"key": k, "name": v[0], "desc": v[1], **steps[k]} for k, v in EXERCISES.items()],
                "wqs": wqs, "groups": [{"key": k, "name": v[0]} for k, v in C.KAART_GROEPEN.items()],
                "counts": {"begrippen": len(TERMS), "vragen": len(QUESTIONS), "volgorde": len(ORDERS), "kaart": len(PLACES)},
                "weak_count": len(E.weak_keys(con, uid, KEY))}

    if action == "begrippen":                      # word list to read
        return [{"term": t["term"], "uitleg": t["uitleg"], "wq": t["wq"]} for t in TERMS.values()]

    if action == "kaart":
        return {"names": {k: p["name"] for k, p in PLACES.items()},
                "groups": [{"key": g, "name": n, "map": m, "places": [k for k, p in PLACES.items() if p["group"] == g]}
                           for g, (n, m) in C.KAART_GROEPEN.items()]}

    if action == "question":
        b = ctx.body()
        ex, focus = b.get("ex"), b.get("focus") or "alle"
        if ex not in EXERCISES:
            raise ApiError(400, "Onbekende oefening")
        kind_ex = ex
        if ex == "toets":
            kind_ex = random.choices(["vragen", "begrippen", "typen", "volgorde", "kaart"], weights=[50, 18, 14, 9, 9])[0]
        note = None
        if focus == "zwak":
            weak = [k.split(":", 1) for k in E.weak_keys(con, uid, KEY)]
            weak = [(m, i) for m, i in weak if m in ("begrippen", "typen", "vragen", "volgorde", "kaart")]
            if ex != "toets":
                weak = [(m, i) for m, i in weak if m == ex]
            if weak:
                kind_ex, item = random.choice(weak)
            else:
                note = "Je hebt (nog) geen moeilijke vragen hier. Knap! We doen alles door elkaar."
                item = E.pick_item(con, uid, KEY, kind_ex, pool_for(kind_ex, "alle"))
        else:
            seen = {x.split(":", 1)[1] for x in (b.get("seen") or []) if isinstance(x, str) and x.startswith(kind_ex + ":")}
            pool = pool_for(kind_ex, focus) or pool_for(kind_ex, "alle")
            pool = [i for i in pool if i not in seen] or pool
            item = E.pick_item(con, uid, KEY, kind_ex, pool)
        q = build(kind_ex, item)
        q.update(ex=ex, kind_ex=kind_ex, item=item, wq=wq_of(kind_ex, item))
        qid = E.store_question(q, uid, KEY)
        return {"qid": qid, "ex": ex, "kind_ex": kind_ex, "item": item, "wq": q["wq"], "wq_name": C.WQ[q["wq"]].split(" · ")[0],
                "note": note, **public(q)}

    if action == "answer":
        b = ctx.body()
        q = E.take_question(b.get("qid"), uid, KEY, "Vraag verlopen, we gaan door met een nieuwe")
        given = (b.get("answer") or "")[:2000]
        result = check(q, given)
        E.update_box(con, uid, KEY, f"{q['kind_ex']}:{q['item']}", result)
        expected = "\n".join(q["answer"]) if q["kind"] == "order" else q.get("answer_name") or q["answer"]
        shown = PLACES[given]["name"] if q["kind"] == "mapclick" and given in PLACES else given
        E.record_answer(con, uid, KEY, q["kind_ex"], q.get("lvl"), q["item"], q["wq"], q.get("lvl") or q["kind_ex"],
                        q["prompt_short"], shown.replace("\n", " → "), expected.replace("\n", " → "), result)
        xp = {2: E.XP_CORRECT, 1: E.XP_ALMOST, 0: 0}[result]
        E.add_xp(con, uid, KEY, xp)
        return {"result": ["wrong", "almost", "correct"][result], "answer": q["answer"], "why": q.get("why", ""),
                "given": given, "xp_gained": xp, "today": E.today_count(con, uid, KEY), "goal": E.DAILY_GOAL}

    if action == "toets/finish":
        b = ctx.body()
        score = max(0, min(100, int(b.get("score") or 0)))
        E.add_xp(con, uid, KEY, 0, best=score)
        return {"ok": True, "best": max(score, E.module_user(con, uid, KEY)["best"])}

    if action == "stats":
        u = ctx.target_user()
        tid = u["id"]
        total, pct = E.totals(con, tid, KEY)
        def per(col, names):
            rows = {r["k"]: r for r in con.execute(f"SELECT {col} k, COUNT(*) n, SUM(result) s FROM answers "
                                                   "WHERE user_id=? AND module=? GROUP BY k", (tid, KEY))}
            return [{"key": k, "name": n, "n": rows[k]["n"] if k in rows else 0,
                     "pct": round(50 * rows[k]["s"] / rows[k]["n"]) if k in rows else None} for k, n in names.items()]
        mu = E.module_user(con, tid, KEY)
        return {"user": {"id": tid, "name": u["name"]}, "total": total, "pct": pct, "xp": mu["xp"], "best": mu["best"],
                "streak": E.streak(con, tid, KEY), "days": E.last14(con, tid, KEY),
                "wqs": per("cat1", C.WQ), "levels": per("level", LEVELS),
                "exercises": per("mode", {k: v[0] for k, v in EXERCISES.items() if k != "toets"}),
                "mistakes": E.recent_mistakes(con, tid, KEY, 25)}

    raise ApiError(404, "Unknown")


GET_ACTIONS = ("begrippen", "kaart")
