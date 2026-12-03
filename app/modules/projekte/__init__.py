"""Projekte: a few questions -> a ranked list of projects to choose from -> project page with steps, family help,
(Arduino) code, and a journal with photos. Afrikaans + English."""
import json
import time

from engine import ApiError

from . import content as C

KEY = "projekte"
ICON = "🛠️"
TITLE = {"en": "Projects", "nl": "Projecten"}
DESC = {"en": "Make something real: Arduino, 3D printing, wood, nature (Afrikaans/English)",
        "nl": "Iets echts maken: Arduino, 3D-printen, hout, natuur (Afrikaans/Engels)"}
TTS_LANG, TTS_AZURE, TTS_PIPER = None, None, None
MODE_NAMES = {}
GET_ACTIONS = ("vrae", "voorstelle", "projek", "mine", "alle")
BY_ID = {p["id"]: p for p in C.PROJEKTE}
DOEN_TIPE = {"bou": "R", "elektronika": "I", "ontwerp": "A", "help": "S", "verkoop": "E", "orden": "C"}
MAX_PHOTO = 450_000


def phrases():
    return set()


def ensure(con):
    con.execute("CREATE TABLE IF NOT EXISTS projekte_antw (user_id INTEGER PRIMARY KEY, data TEXT, ts INTEGER)")
    con.execute("""CREATE TABLE IF NOT EXISTS projekte_status (user_id INTEGER, pid TEXT, status TEXT, started INTEGER, finished INTEGER,
                   PRIMARY KEY (user_id, pid))""")
    con.execute("""CREATE TABLE IF NOT EXISTS projekte_log (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, pid TEXT, ts INTEGER,
                   text TEXT, photo TEXT)""")


def get_answers(con, uid):
    r = con.execute("SELECT data FROM projekte_antw WHERE user_id=?", (uid,)).fetchone()
    return json.loads(r["data"]) if r else None


def ontdek_profile(con, uid):
    """Top interest types and age group from 'Ontdek jouself', if done."""
    try:
        from modules import ontdek as O
        O.ensure(con)
        run = O.current_run(con, uid)
        if not run:
            return None, None
        r = O.compute(con, uid, run)
        return (r["top"] if r["ready"] else None), run["groep"]
    except Exception:  # noqa
        return None, None


def rank(con, uid):
    a = get_answers(con, uid) or {}
    top, groep = ontdek_profile(con, uid)
    want_types = {DOEN_TIPE[x] for x in a.get("doen", []) if x in DOEN_TIPE}
    met, vir = set(a.get("met", [])), set(a.get("vir", []))
    if "elektronika" in a.get("doen", []):
        met |= {"arduino"}
    tyd = (a.get("tyd") or [None])[0]
    moeilik = int((a.get("moeilik") or ["2"])[0])
    order = ["middag", "naweek", "weke"]
    out = []
    for p in C.PROJEKTE:
        score, why = 0, []
        for i, letter in enumerate(p["tipes"]):
            if letter in want_types:
                score += 4 if i == 0 else 2
                why.append(("tipe", letter))
        hit = met & set(p["tags"])
        score += 3 * len(hit)
        why += [("met", m) for m in sorted(hit)]
        hv = vir & set(p["vir"])
        score += 2 * len(hv)
        why += [("vir", v) for v in sorted(hv)]
        if tyd in order:
            d = abs(order.index(tyd) - order.index(p["tyd"]))
            score += {0: 2, 1: 0, 2: -2}[d]
        score += {0: 2, 1: 0, 2: -3}[abs(moeilik - p["moeilik"])]
        if top:
            hits = [letter for letter in p["tipes"][:2] if letter in top]
            score += 2 * len(hits)
            if hits:
                why.append(("ontdek", hits[0]))
        if groep == "junior" and p["ouderdom"] == "senior":
            score -= 4
        out.append({"id": p["id"], "score": score, "why": why})
    out.sort(key=lambda x: -x["score"])
    return out, groep


def summary(p):
    return {k: p[k] for k in ("id", "emoji", "titel", "kort", "tipes", "tags", "ouderdom", "tyd", "koste", "moeilik")}


def status_map(con, uid):
    return {r["pid"]: dict(r) for r in con.execute("SELECT pid, status, started, finished FROM projekte_status WHERE user_id=?", (uid,))}


def handle(action, ctx):
    con, me = ctx.con, ctx.me
    ensure(con)
    uid = me["id"]

    if action == "home":
        st = status_map(con, uid)
        n_logs = {r["pid"]: r["n"] for r in con.execute("SELECT pid, COUNT(*) n FROM projekte_log WHERE user_id=? GROUP BY pid", (uid,))}
        mine = [{**summary(BY_ID[pid]), **s, "logs": n_logs.get(pid, 0)} for pid, s in st.items() if pid in BY_ID]
        mine.sort(key=lambda x: (x["status"] == "klaar", -(x["started"] or 0)))
        return {"name": me["name"], "answered": get_answers(con, uid) is not None, "mine": mine, "total": len(C.PROJEKTE)}

    if action == "vrae":
        return {"vrae": C.VRAE, "antwoorde": get_answers(con, uid) or {}}

    if action == "antwoorde":
        b = ctx.body()
        clean = {}
        for v in C.VRAE:
            ok = {o[0] for o in v["opts"]}
            got = [x for x in (b.get(v["id"]) or []) if x in ok]
            clean[v["id"]] = got if v["multi"] else got[:1]
        con.execute("INSERT OR REPLACE INTO projekte_antw(user_id, data, ts) VALUES(?,?,?)", (uid, json.dumps(clean), int(time.time())))
        return {"ok": True}

    if action == "voorstelle":
        ranked, groep = rank(con, uid)
        st = status_map(con, uid)
        return {"groep": groep, "list": [{**summary(BY_ID[r["id"]]), "score": r["score"], "why": r["why"],
                                          "status": st.get(r["id"], {}).get("status")} for r in ranked],
                "vrae": C.VRAE, "tyd": C.TYD, "koste": C.KOSTE}

    if action == "alle":
        return {"list": [summary(p) for p in C.PROJEKTE], "tyd": C.TYD, "koste": C.KOSTE}

    if action == "projek":
        pid = ctx.qs.get("id", [""])[0]
        if pid not in BY_ID:
            raise ApiError(404, "Projek nie gevind nie")
        u = ctx.target_user()
        st = status_map(con, u["id"]).get(pid)
        logs = [dict(r) for r in con.execute("SELECT id, ts, text, photo FROM projekte_log WHERE user_id=? AND pid=? ORDER BY ts DESC", (u["id"], pid))]
        return {"p": BY_ID[pid], "status": st, "logs": logs, "tyd": C.TYD, "koste": C.KOSTE, "vrae": C.VRAE,
                "arduino": C.ARDUINO_BASICS if "arduino" in BY_ID[pid]["tags"] else None,
                "own": u["id"] == uid, "user": {"id": u["id"], "name": u["name"]}}

    if action == "mine":
        u = ctx.target_user()
        st = status_map(con, u["id"])
        logs = {}
        for r in con.execute("SELECT pid, ts, text, photo FROM projekte_log WHERE user_id=? ORDER BY ts DESC", (u["id"],)):
            logs.setdefault(r["pid"], []).append(dict(r))
        return {"user": {"id": u["id"], "name": u["name"]},
                "list": [{**summary(BY_ID[pid]), **s, "logs": logs.get(pid, [])[:3], "n": len(logs.get(pid, []))}
                         for pid, s in st.items() if pid in BY_ID]}

    if action in ("kies", "klaar", "los"):
        pid = ctx.body().get("id")
        if pid not in BY_ID:
            raise ApiError(404, "Projek nie gevind nie")
        now = int(time.time())
        if action == "kies":
            con.execute("INSERT OR IGNORE INTO projekte_status(user_id, pid, status, started) VALUES(?,?,'besig',?)", (uid, pid, now))
            con.execute("UPDATE projekte_status SET status='besig', finished=NULL WHERE user_id=? AND pid=?", (uid, pid))
        elif action == "klaar":
            con.execute("UPDATE projekte_status SET status='klaar', finished=? WHERE user_id=? AND pid=?", (now, uid, pid))
        else:
            con.execute("DELETE FROM projekte_status WHERE user_id=? AND pid=?", (uid, pid))
        return {"ok": True}

    if action == "log":
        b = ctx.body()
        pid = b.get("id")
        if pid not in BY_ID:
            raise ApiError(404, "Projek nie gevind nie")
        text = (b.get("text") or "").strip()[:3000]
        photo = b.get("photo") or None
        if photo and (not isinstance(photo, str) or not photo.startswith("data:image/jpeg;base64,") or len(photo) > MAX_PHOTO):
            raise ApiError(400, "Foto te groot of verkeerde formaat")
        if not text and not photo:
            raise ApiError(400, "Leeg")
        con.execute("INSERT OR IGNORE INTO projekte_status(user_id, pid, status, started) VALUES(?,?,'besig',?)", (uid, pid, int(time.time())))
        con.execute("INSERT INTO projekte_log(user_id, pid, ts, text, photo) VALUES(?,?,?,?,?)", (uid, pid, int(time.time()), text, photo))
        return {"ok": True}

    if action == "log/delete":
        lid = int(ctx.body().get("log") or 0)
        con.execute("DELETE FROM projekte_log WHERE id=? AND user_id=?", (lid, uid))
        return {"ok": True}

    raise ApiError(404, "Unknown")
