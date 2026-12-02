"""TaalCompleet A1 Thema 6 'De kleren': explanation + practice + practice test, all in Dutch with sound."""
import random
import re

import engine as E
from engine import ApiError

from . import content as C

KEY = "taalcompleet"
ICON = "👗"
TITLE = {"en": "Dutch A1 · Theme 6: Clothes", "nl": "TaalCompleet A1 · Thema 6"}
DESC = {"en": "Practice for the TaalCompleet A1 test of theme 6 (De kleren)",
        "nl": "Oefenen voor de toets van thema 6: De kleren"}
TTS_LANG, TTS_AZURE, TTS_PIPER = "nl-NL", "nl-NL-FennaNeural", "nl_BE-nathalie-medium"
EXERCISES = {
    "woorden": ("👕 Woorden", "Kleren en sieraden: kijk, luister en kies."),
    "dehet": ("de / het", "De jas of het jas? Kies de of het."),
    "typen": ("✏️ Woorden schrijven", "Luister en schrijf het woord."),
    "luisteren": ("🎧 Luisteren", "Luister en kies wat je hoort."),
    "grammatica": ("🧩 Willen · welk/welke · spelling", "Kies het goede woord."),
    "winkel": ("🛍️ In de winkel", "Kopen, passen, kapot, wassen: wat zeg je?"),
    "klok": ("🕒 Hoe laat is het?", "Hele en halve uren."),
    "getallen": ("🔢 Grote getallen", "Duizend, miljoen, prijzen."),
    "lezen": ("📄 Lezen", "Openingstijden, een label, een bon: lees en kies."),
    "zinnen": ("🧱 Zinnen maken", "Zet de woorden in de goede volgorde."),
    "schrijven": ("📝 Schrijven", "Schrijf zelf. Daarna zie je een voorbeeld."),
    "toets": ("🎯 Oefentoets", "25 vragen door elkaar, met een cijfer."),
}
MODE_NAMES = {k: v[0] for k, v in EXERCISES.items()}
GET_ACTIONS = ("uitleg", "woordenlijst")


# ---------- items ----------
def art(w):
    return f"{w[0]} {w[1]}"


WORDS = {f"w{i}": w for i, w in enumerate(C.WOORDEN)}
_emoji_count = {}
for w in C.WOORDEN:
    _emoji_count[w[3]] = _emoji_count.get(w[3], 0) + 1
PICTURE = [k for k, w in WORDS.items() if w[3] and _emoji_count[w[3]] == 1]
QUESTIONS = {f"v{i}": q for i, q in enumerate(C.VRAGEN)}
NUMS = {f"g{i}": g for i, g in enumerate(C.GETALLEN)}
TIMES = {f"k{h}-{m}": (h, m) for h in range(1, 13) for m in (0, 30)}
READ = {f"{t['id']}-{j}": (t, v) for t in C.TEKSTEN for j, v in enumerate(t["vragen"])}
SENT = {f"z{i}": z for i, z in enumerate(C.ZINNEN)}
WRITE = {s["id"]: s for s in C.SCHRIJVEN}
SPELL = {f"s{i}": w for i, w in enumerate(C.SPELWOORDEN)}


def time_words(h, m):
    return f"{C.UREN[h - 1]} uur" if m == 0 else f"half {C.UREN[h % 12]}"


def time_sentence(h, m):
    return f"Het is {time_words(h, m)}."


def phrases():
    out = set()
    for w in C.WOORDEN:
        out |= {art(w), f"de {w[2]}"}
    out |= set(C.SPELWOORDEN)
    out |= {q["say"] for q in C.VRAGEN if q.get("say")}
    for u in C.UITLEG:
        out |= set(u["voorbeelden"])
    out |= {time_sentence(h, m) for h, m in TIMES.values()}
    out |= {g[1] for g in C.GETALLEN}
    out |= {z for z, _ in C.ZINNEN}
    return out


POOLS = {
    "woorden": lambda: list(WORDS),
    "dehet": lambda: list(WORDS),
    "typen": lambda: list(WORDS) + list(SPELL),
    "luisteren": lambda: [f"lw:{k}" for k in WORDS] + [f"lk:{k}" for k in TIMES] + [f"lg:{k}" for k in NUMS] + [f"lz:{k}" for k in SENT],
    "grammatica": lambda: [k for k, q in QUESTIONS.items() if q["deel"] in ("willen", "welk", "spelling")],
    "winkel": lambda: [k for k, q in QUESTIONS.items() if q["deel"] in ("winkel", "wassen")],
    "klok": lambda: list(TIMES),
    "getallen": lambda: list(NUMS),
    "lezen": lambda: list(READ),
    "zinnen": lambda: list(SENT),
    "schrijven": lambda: list(WRITE),
}


def others(pool, item, n):
    rest = [x for x in pool if x != item]
    return random.sample(rest, min(n, len(rest)))


def choice(q, good, wrong):
    opts = [good] + [w for w in wrong if w != good]
    opts = list(dict.fromkeys(opts))
    random.shuffle(opts)
    q.update(kind="choice", options=opts, answer=good)
    return q


def deel_of(ex, item):
    if ex in ("grammatica", "winkel"):
        return QUESTIONS[item]["deel"]
    return {"woorden": "woorden", "dehet": "dehet", "typen": "spelling", "luisteren": "woorden", "klok": "klok",
            "getallen": "getallen", "lezen": "lezen", "zinnen": "zinnen", "schrijven": "schrijven"}[ex]


def build(ex, item):
    q = {"text": "", "big": "", "why": ""}
    if ex == "woorden":
        w = WORDS[item]
        if item in PICTURE and random.random() < 0.7:
            if random.random() < 0.5:
                q.update(text="Wat is dit?", emoji=w[3], short=f"Plaatje: {art(w)}")
                return choice(q, art(w), [art(WORDS[k]) for k in others(list(WORDS), item, 3)])
            q.update(text="Luister. Welk plaatje is het?", say=art(w), listen=True, short=f"Luister: {art(w)}", emoji_opts=True)
            return choice(q, w[3], [WORDS[k][3] for k in others(PICTURE, item, 3)])
        q.update(text="Wat is dit in het Nederlands?", big=w[4], short=f"{w[4]} = {art(w)}")
        return choice(q, art(w), [art(WORDS[k]) for k in others(list(WORDS), item, 3)])
    if ex == "dehet":
        w = WORDS[item]
        plural = random.random() < 0.25
        word = w[2] if plural else w[1]
        good = "de" if plural else w[0]
        q.update(text="De of het?", big=f"___ {word}", emoji=w[3] if not plural else None, short=f"de/het: {word}",
                 why="Meervoud is altijd de." if plural else ("Dit is een het-woord. Leer het uit je hoofd!" if good == "het" else ""),
                 after_say=f"{good} {word}")
        q.update(kind="choice", options=["de", "het"], answer=good, fixed=True)
        return q
    if ex == "typen":
        if item in SPELL:
            w = SPELL[item]
            q.update(kind="type", text="Luister en schrijf het woord.", say=w, listen=True, answer=w, accept=[w], short=f"Schrijf: {w}",
                     hint=f"{len(w)} letters")
            return q
        w = WORDS[item]
        q.update(kind="type", text="Schrijf het woord, mét de of het.", emoji=w[3], say=art(w), big=w[4], answer=art(w),
                 accept=[art(w)], need_article=True, word=w[1], short=f"Schrijf: {art(w)}", hint=f"begint met '{w[1][0]}'")
        return q
    if ex == "luisteren":
        kind, k = item.split(":")
        if kind == "lw":
            w = WORDS[k]
            q.update(text="Luister. Welk woord hoor je?", say=art(w), listen=True, short=f"Luister: {art(w)}")
            return choice(q, art(w), [art(WORDS[x]) for x in others(list(WORDS), k, 3)])
        if kind == "lk":
            h, m = TIMES[k]
            q.update(text="Luister. Hoe laat is het?", say=time_sentence(h, m), listen=True, short=f"Luister: {time_words(h, m)}")
            good = f"{h}.{m:02d} uur"
            wrong = [f"{h % 12 + 1}.30 uur", f"{h}.00 uur"] if m == 30 else [f"{(h - 2) % 12 + 1}.30 uur", f"{h % 12 + 1}.00 uur"]
            wrong.append(f"{(h - 2) % 12 + 1}.00 uur")
            return choice(q, good, wrong)
        if kind == "lg":
            g = NUMS[k]
            q.update(text="Luister. Welk getal hoor je?", say=g[1], listen=True, short=f"Luister: {g[1]}")
            return choice(q, g[0], [NUMS[x][0] for x in others(list(NUMS), k, 3)])
        z = SENT[k][0]
        q.update(text="Luister. Welke zin hoor je?", say=z, listen=True, short=f"Luister: {z}")
        return choice(q, z, [SENT[x][0] for x in others(list(SENT), k, 2)])
    if ex in ("grammatica", "winkel"):
        v = QUESTIONS[item]
        q.update(big=v["q"], why=v["why"], emoji=v.get("emoji"), after_say=v.get("say"), short=v["q"])
        q = choice(q, v["answer"], v["options"][1:])
        if set(q["options"]) in ({"de", "het"}, {"Welk", "Welke"}):
            q["options"] = sorted(q["options"], key=len)
        return q
    if ex == "klok":
        h, m = TIMES[item]
        good = time_sentence(h, m)
        if m == 30:
            wrong = [f"Het is half {C.UREN[h - 1]}.", f"Het is {C.UREN[h - 1]} uur.", f"Het is half {C.UREN[(h + 1) % 12]}."]
            why = f"{h}.30 uur: een half uur vóór {C.UREN[h % 12]} uur = half {C.UREN[h % 12]}."
        else:
            wrong = [f"Het is half {C.UREN[h - 1]}.", f"Het is {C.UREN[h % 12]} uur.", f"Het is {C.UREN[(h - 2) % 12]} uur."]
            why = "De grote wijzer staat op de 12: … uur."
        if random.random() < 0.6:
            q.update(text="Hoe laat is het?", clock=[h, m], why=why, after_say=good, short=f"Klok {h}.{m:02d}")
        else:
            hh = h + 12 if random.random() < 0.5 and h < 12 else h
            q.update(text="Hoe zeg je dit?", big=f"{hh}.{m:02d} uur", why=why, after_say=good, short=f"{hh}.{m:02d} uur")
        return choice(q, good, wrong)
    if ex == "getallen":
        g = NUMS[item]
        pool = list(NUMS)
        if random.random() < 0.5:
            q.update(text="Hoe schrijf je dit getal?", big=g[0], after_say=g[1], short=f"{g[0]} = {g[1]}")
            return choice(q, g[1], [NUMS[x][1] for x in others(pool, item, 3)])
        q.update(text="Welk getal is dit?", big=g[1], say=g[1], short=f"{g[1]} = {g[0]}")
        return choice(q, g[0], [NUMS[x][0] for x in others(pool, item, 3)])
    if ex == "lezen":
        t, (vraag, good, wrong) = READ[item]
        q.update(text="Lees de tekst en beantwoord de vraag.", passage={"titel": t["titel"], "tekst": t["tekst"]}, big=vraag,
                 short=f"{t['titel']}: {vraag}")
        return choice(q, good, wrong)
    if ex == "zinnen":
        z, alts = SENT[item]
        words = re.sub(r"[.,?!]", "", z).split()
        words = [w if (w[0].isupper() and i > 0) or w in ("T-shirt",) else w.lower() for i, w in enumerate(words)]
        order = list(range(len(words)))
        while order == sorted(order):
            random.shuffle(order)
        q.update(kind="build", text="Maak een goede zin.", tiles=[words[i] for i in order], end=z[-1], answer=z, accept=[z] + alts,
                 short=f"Zin: {z}", after_say=z)
        return q
    if ex == "schrijven":
        s = WRITE[item]
        q.update(kind="write", text="Schrijf zelf. Daarna zie je een voorbeeld.", big=s["opdracht"], answer=s["voorbeeld"],
                 checklist=C.CHECKLIST, short=s["opdracht"], example_hidden=s["voorbeeld"])
        return q
    raise ApiError(400, "Onbekende oefening")


def norm_sentence(s):
    return " ".join(re.sub(r"[.,?!]", " ", E.normalize(s)).split())


def check(q, given):
    if q["kind"] == "build":
        return 2 if norm_sentence(given) in [norm_sentence(a) for a in q["accept"]] else 0
    if q["kind"] == "type":
        g = " ".join(E.normalize(given).split())
        if q.get("need_article"):
            if g == E.normalize(q["answer"]):
                return 2
            if g == E.normalize(q["word"]) or E.strip_accents(g) == E.strip_accents(E.normalize(q["answer"])):
                return 1                       # word right, but without (or wrong) de/het
            if g.split(" ", 1)[-1] == E.normalize(q["word"]):
                return 1
            return 0
        return E.check_text(given, q["accept"])
    if q["kind"] == "write":
        return 2 if given == "goed" else 0
    return 2 if given == q["answer"] else 0


def public(q):
    hide = {"answer", "accept", "why", "short", "after_say", "word"}
    return {k: v for k, v in q.items() if k not in hide}


# ---------- API ----------
def handle(action, ctx):
    con, me = ctx.con, ctx.me
    uid = me["id"]

    if action == "home":
        mu = E.module_user(con, uid, KEY)
        steps = []
        for k, (name, desc) in EXERCISES.items():
            rows = con.execute("SELECT result FROM answers WHERE user_id=? AND module=? AND mode=? ORDER BY id DESC LIMIT 20",
                               (uid, KEY, k)).fetchall()
            steps.append({"key": k, "name": name, "desc": desc, "n": len(rows),
                          "pct": round(50 * sum(r["result"] for r in rows) / len(rows)) if rows else None})
        read = {r["key"][4:] for r in con.execute("SELECT key FROM progress WHERE user_id=? AND module=? AND key LIKE 'les:%'", (uid, KEY))}
        return {"name": me["name"], "xp": mu["xp"], "streak": E.streak(con, uid, KEY), "today": E.today_count(con, uid, KEY),
                "goal": E.DAILY_GOAL, "best": mu["best"], "thema": C.THEMA, "exercises": steps,
                "uitleg": [{"id": u["id"], "titel": u["titel"], "read": u["id"] in read} for u in C.UITLEG],
                "weak_count": len(E.weak_keys(con, uid, KEY))}

    if action == "uitleg":
        return C.UITLEG

    if action == "uitleg/read":
        lid = ctx.body().get("id")
        if lid in {u["id"] for u in C.UITLEG}:
            con.execute("INSERT OR IGNORE INTO progress(user_id,module,key,box,seen,wrong,last_ts) VALUES(?,?,?,5,1,0,strftime('%s','now'))",
                        (uid, KEY, "les:" + lid))
        return {"ok": True}

    if action == "woordenlijst":
        return {"woorden": [{"lw": w[0], "woord": w[1], "mv": w[2], "emoji": w[3], "uk": w[4]} for w in C.WOORDEN],
                "werkwoorden": C.WERKWOORDEN, "bijwoorden": C.BIJWOORDEN, "kleuren": C.KLEUREN}

    if action == "question":
        b = ctx.body()
        ex, focus = b.get("ex"), b.get("focus") or "alle"
        if ex not in EXERCISES:
            raise ApiError(400, "Onbekende oefening")
        kind_ex = ex
        if ex == "toets":
            kind_ex = random.choices(["woorden", "dehet", "typen", "luisteren", "grammatica", "winkel", "klok", "getallen", "lezen", "zinnen"],
                                     weights=[12, 8, 10, 12, 14, 14, 10, 8, 8, 8])[0]
        if focus == "zwak" and ex == "toets":
            weak = [k.split(":", 1) for k in E.weak_keys(con, uid, KEY)]
            weak = [(m, i) for m, i in weak if m in POOLS and m != "schrijven" and i in POOLS[m]()]
            if weak:
                kind_ex = random.choice(weak)[0]
        seen = {x.split(":", 1)[1] for x in (b.get("seen") or []) if isinstance(x, str) and x.startswith(kind_ex + ":")}
        pool = [i for i in POOLS[kind_ex]() if i not in seen] or POOLS[kind_ex]()
        if focus == "zwak":
            weak = [k.split(":", 1)[1] for k in E.weak_keys(con, uid, KEY) if k.startswith(kind_ex + ":")]
            weak = [w for w in weak if w in pool]
            pool = weak or pool
        item = E.pick_item(con, uid, KEY, kind_ex, pool)
        q = build(kind_ex, item)
        q.update(ex=ex, kind_ex=kind_ex, item=item, deel=deel_of(kind_ex, item))
        qid = E.store_question(q, uid, KEY)
        return {"qid": qid, "deel_name": C.DELEN[q["deel"]], **public(q)}

    if action == "answer":
        b = ctx.body()
        q = E.take_question(b.get("qid"), uid, KEY, "Deze vraag is verlopen. We gaan door.")
        given = (b.get("answer") or "")[:3000]
        result = check(q, given)
        E.update_box(con, uid, KEY, f"{q['kind_ex']}:{q['item']}", result)
        E.record_answer(con, uid, KEY, q["kind_ex"], None, q["item"], q["deel"], None, q["short"],
                        given if q["kind"] != "write" else (b.get("text") or "")[:500], q["answer"], result)
        xp = {2: E.XP_CORRECT, 1: E.XP_ALMOST, 0: 0}[result]
        E.add_xp(con, uid, KEY, xp)
        return {"result": ["wrong", "almost", "correct"][result], "answer": q["answer"], "why": q.get("why", ""),
                "say": q.get("after_say") or q.get("say"), "xp_gained": xp}

    if action == "toets/finish":
        score = max(0, min(100, int(ctx.body().get("score") or 0)))
        E.add_xp(con, uid, KEY, 0, best=score)
        return {"best": max(score, E.module_user(con, uid, KEY)["best"])}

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
        return {"user": {"id": tid, "name": u["name"]}, "total": total, "pct": pct, "best": mu["best"], "xp": mu["xp"],
                "streak": E.streak(con, tid, KEY), "days": E.last14(con, tid, KEY), "delen": per("cat1", C.DELEN),
                "exercises": per("mode", {k: v[0] for k, v in EXERCISES.items() if k != "toets"}),
                "mistakes": E.recent_mistakes(con, tid, KEY, 25)}

    raise ApiError(404, "Unknown")
