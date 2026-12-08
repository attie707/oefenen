"""Spreken A1: answer the examiner's questions out loud, get Gemini feedback, shadow sentences, mock speaking test.
Recordings are sent to Gemini for feedback and NOT stored; only the transcript and feedback are kept."""
import datetime
import json
import random
import re
import time

from engine import ApiError

from . import ai
from . import content as C

KEY = "spreken"
ICON = "🗣️"
TITLE = {"en": "Dutch speaking A1", "nl": "Spreken A1"}
DESC = {"en": "Practise the speaking test: answer out loud and get feedback", "nl": "Oefen de spreektoets: antwoord hardop en krijg feedback"}
TTS_LANG, TTS_AZURE, TTS_PIPER = "nl-NL", "nl-NL-FennaNeural", "nl_BE-nathalie-medium"
MODE_NAMES = {"vraag": "Vraag", "nazeg": "Nazeggen", "examen": "Oefentoets"}
GET_ACTIONS = ("profiel", "vragen", "nazeggen", "examen", "geschiedenis")
BY_ID = {v[0]: v for v in C.VRAGEN}
MIMES = ("audio/webm", "audio/ogg", "audio/mp4", "audio/wav", "audio/mpeg")


def ensure(con):
    con.execute("CREATE TABLE IF NOT EXISTS spreken_profiel (user_id INTEGER PRIMARY KEY, data TEXT)")
    con.execute("""CREATE TABLE IF NOT EXISTS spreken_poging (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, ts INTEGER, kind TEXT,
                   qid TEXT, prompt TEXT, transcript TEXT, score INTEGER, fb TEXT, exam INTEGER)""")


def phrases():
    out = set(C.NAZEGGEN)
    for _, _, q, qu, _, ex, _ in C.VRAGEN:
        out.add(q)
        if qu:
            out.add(qu)
        if "{" not in ex:
            out.add(ex)
    return out


def profile(con, uid):
    r = con.execute("SELECT data FROM spreken_profiel WHERE user_id=?", (uid,)).fetchone()
    return json.loads(r["data"]) if r else {}


def render(tpl, p):
    """Fill an example answer with the learner's details. Missing details become [ … ]."""
    def v(k, label):
        x = (p.get(k) or "").strip()
        return x or f"[{label}]"
    n = p.get("kinderen")
    try:
        n = int(n)
    except (TypeError, ValueError):
        n = None
    getrouwd = (p.get("getrouwd") or "").lower()
    names = (p.get("kindernamen") or "").strip()
    vals = {
        "naam": v("naam", "je naam"), "land": v("land", "land"), "stad": v("stad", "stad"), "woonplaats": v("woonplaats", "woonplaats"),
        "sinds": v("sinds", "jaar"), "talen": v("talen", "talen"), "leren": v("leren", "een jaar"), "hobby": v("hobby", "hobby's"),
        "eten": v("eten", "eten"), "kleur": v("kleur", "kleur"), "woning": "appartement" if p.get("woning") == "appartement" else "huis",
        "spelling": " - ".join(ch.upper() for ch in (p.get("naam") or "").strip()) or "[spel je naam]",
        "getrouwd_zin": "Ik ben getrouwd." if getrouwd == "ja" else ("Ik ben niet getrouwd." if getrouwd == "nee" else "[Ik ben (niet) getrouwd.]"),
        "getrouwd_antw": "Ja, ik ben getrouwd." if getrouwd == "ja" else ("Nee, ik ben niet getrouwd." if getrouwd == "nee" else "[Ja/Nee, ik ben (niet) getrouwd.]"),
        "kinderen_zin": ("Ik heb geen kinderen." if n == 0 else "Ik heb één kind." if n == 1 else
                         f"Ik heb {C.TELWOORD[n] if n < len(C.TELWOORD) else n} kinderen." if n else "[Ik heb … kinderen.]"),
        "kinderen_antw": ("Nee, ik heb geen kinderen." if n == 0 else "Ja, ik heb één kind." if n == 1 else
                          f"Ja, ik heb {C.TELWOORD[n] if n < len(C.TELWOORD) else n} kinderen." if n else "[Ja/Nee, ik heb … kinderen.]"),
        "kindernamen_zin": (f"Ze heten {names}." if n and n > 1 else f"Hij of zij heet {names}." if n == 1 else "") if names else "",
        "metwie_zin": ("Ik woon met mijn man en mijn kinderen." if getrouwd == "ja" and n else "Ik woon met mijn man." if getrouwd == "ja"
                       else "Ik woon met mijn kinderen." if n else "Ik woon alleen."),
        "werk_zin": f"Ja, ik werk als {p['werk'].strip()}." if (p.get("werk") or "").strip() else "Nee, ik werk nu niet. Ik leer Nederlands.",
        "vandaag": C.DAGEN[datetime.date.today().weekday()],
    }
    out = tpl.format(**vals)
    return re.sub(r"\s+", " ", out).strip()


def personal_answers(p):
    return {render(ex, p) for _, _, _, _, _, ex, _ in C.VRAGEN}


def tts_ok(con, me, text):
    """Allow the voice to read this user's own example answers and Gemini's improved versions of her answers."""
    if not text or len(text) > 400 or "[" in text:
        return False
    ensure(con)
    if text in personal_answers(profile(con, me["id"])):
        return True
    for r in con.execute("SELECT fb FROM spreken_poging WHERE user_id=? ORDER BY id DESC LIMIT 200", (me["id"],)):
        try:
            if json.loads(r["fb"]).get("beter") == text:
                return True
        except Exception:  # noqa
            pass
    return False


def question_dict(v, p):
    qid, topic, q, qu, uk, ex, kw = v
    return {"id": qid, "topic": topic, "q": q, "q_u": qu, "uk": uk, "voorbeeld": render(ex, p), "kw": kw}


def handle(action, ctx):
    con, me = ctx.con, ctx.me
    ensure(con)
    uid = me["id"]

    if action == "home":
        p = profile(con, uid)
        stats = {}
        for r in con.execute("""SELECT qid, kind, score FROM spreken_poging WHERE user_id=? AND score IS NOT NULL ORDER BY id DESC""", (uid,)):
            t = BY_ID[r["qid"]][1] if r["qid"] in BY_ID else "nazeg"
            s = stats.setdefault(t, [])
            if len(s) < 10:
                s.append(r["score"])
        days = (datetime.date.fromisoformat(C.TOETS_DATUM) - datetime.date.today()).days
        n = con.execute("SELECT COUNT(*) FROM spreken_poging WHERE user_id=?", (uid,)).fetchone()[0]
        today = con.execute("SELECT COUNT(*) FROM spreken_poging WHERE user_id=? AND ts>=?",
                            (uid, int(time.mktime(datetime.date.today().timetuple())))).fetchone()[0]
        return {"name": me["name"], "profiel_ok": bool(p.get("naam") and p.get("land") and p.get("woonplaats")),
                "days_left": days if days >= 0 else None, "toets_datum": C.TOETS_DATUM, "total": n, "today": today,
                "topics": [{"key": k, "emoji": e, "name": nl, "uk": uk, "n": sum(1 for v in C.VRAGEN if v[1] == k),
                            "avg": round(sum(stats[k]) / len(stats[k]), 1) if stats.get(k) else None} for k, (e, nl, uk) in C.ONDERWERPEN.items()],
                "nazeg_avg": round(sum(stats["nazeg"]) / len(stats["nazeg"]), 1) if stats.get("nazeg") else None}

    if action == "profiel":
        return {"velden": [{"key": k, "label": l, "uk": u, "ph": ph, "type": t} for k, l, u, ph, t in C.VELDEN], "data": profile(con, uid)}

    if action == "profiel/save":
        b = ctx.body()
        data = {k: str(b.get(k) or "").strip()[:120] for k, *_ in C.VELDEN}
        con.execute("INSERT OR REPLACE INTO spreken_profiel(user_id, data) VALUES(?,?)", (uid, json.dumps(data)))
        return {"ok": True}

    if action == "vragen":
        topic = ctx.qs.get("topic", [""])[0]
        p = profile(con, uid)
        return {"topic": topic, "info": C.ONDERWERPEN.get(topic),
                "vragen": [question_dict(v, p) for v in C.VRAGEN if v[1] == topic or topic == "alle"]}

    if action == "nazeggen":
        p = profile(con, uid)
        own = [render(ex, p) for qid, *_, ex, _ in C.VRAGEN if qid in ("k1", "k4", "k6", "k7", "k8", "f2", "w1")]
        own = [s for s in own if "[" not in s]
        return {"zinnen": own + list(C.NAZEGGEN), "klanken": C.KLANKEN}

    if action == "examen":
        p = profile(con, uid)
        pick = ["k9", random.choice(["k1", "k2"]), "k4", "k6", random.choice(["k7", "k8"])]
        pick.append(random.choice(["f1", "f2", "f3"]))
        pick.append(random.choice(["w1", "w2", "d1", "d3", "r2"]))
        rest = [v[0] for v in C.VRAGEN if v[0] not in pick and v[1] not in ("kennis",)]
        pick.append(random.choice(rest))
        qs = []
        for qid in pick:
            d = question_dict(BY_ID[qid], p)
            d["formal"] = bool(d["q_u"]) and random.random() < 0.5
            qs.append(d)
        return {"exam": int(time.time()), "vragen": qs}

    if action == "feedback":
        b = ctx.body()
        audio, mime = b.get("audio") or "", (b.get("mime") or "audio/webm").split(";")[0]
        if mime not in MIMES or not audio or len(audio) > 580_000:
            raise ApiError(400, "Opname ontbreekt of is te lang (max. 1 minuut).")
        kind = b.get("kind")
        p = profile(con, uid)
        try:
            if kind == "nazeg":
                sentence = (b.get("sentence") or "").strip()
                allowed = set(C.NAZEGGEN) | personal_answers(p)
                if sentence not in allowed:
                    raise ApiError(400, "Onbekende zin")
                fb = ai.feedback_shadow(sentence, audio, mime)
                qid, prompt = "nazeg", sentence
            else:
                qid = b.get("qid")
                if qid not in BY_ID:
                    raise ApiError(400, "Onbekende vraag")
                d = question_dict(BY_ID[qid], p)
                prompt = d["q_u"] if b.get("formal") and d["q_u"] else d["q"]
                fb = ai.feedback_answer(prompt, d["voorbeeld"], audio, mime, d["kw"])
                kind = "examen" if b.get("exam") else "vraag"
        except ai.FeedbackError as e:
            raise ApiError(503, str(e))
        score = fb.get("score")
        score = max(1, min(10, int(score))) if isinstance(score, (int, float)) else None
        fb["score"] = score
        exam = int(b.get("exam")) if str(b.get("exam") or "").isdigit() else None
        con.execute("INSERT INTO spreken_poging(user_id, ts, kind, qid, prompt, transcript, score, fb, exam) VALUES(?,?,?,?,?,?,?,?,?)",
                    (uid, int(time.time()), kind, qid, prompt, (fb.get("transcriptie") or "")[:1000], score, json.dumps(fb), exam))
        return fb

    if action == "geschiedenis":
        u = ctx.target_user()
        rows = con.execute("SELECT id, ts, kind, qid, prompt, transcript, score, fb FROM spreken_poging WHERE user_id=? ORDER BY id DESC LIMIT 100",
                           (u["id"],)).fetchall()
        out = []
        for r in rows:
            fb = json.loads(r["fb"] or "{}")
            out.append({"id": r["id"], "ts": r["ts"], "kind": r["kind"], "prompt": r["prompt"], "transcript": r["transcript"],
                        "score": r["score"], "beter": fb.get("beter"), "verbeter": fb.get("verbeter") or [], "uitspraak": fb.get("uitspraak") or [],
                        "tip": fb.get("tip")})
        return {"user": {"id": u["id"], "name": u["name"]}, "pogingen": out}

    raise ApiError(404, "Unknown")
