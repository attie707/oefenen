"""House SA admin: Tshwane municipal invoice -> split between Flat and House -> payments/outstanding -> spreadsheet + email.
Private: only admins and the usernames in HUIS_USERS (comma separated, in /etc/oefenen-tts.env) can see it.
Personal data (addresses, e-mails, invoices) live only in the database / data folder, never in the code."""
import base64
import datetime
import io
import json
import os
import re
import subprocess
import tempfile
import time

from engine import ApiError

KEY = "huis"
ICON = "🏠"
TITLE = {"en": "House SA admin", "nl": "Huis SA administratie"}
DESC = {"en": "Tshwane invoice, split Flat/House, payments, spreadsheet and email", "nl": "Tshwane-factuur, verdeling, betalingen, spreadsheet en e-mail"}
TTS_LANG, TTS_AZURE, TTS_PIPER = None, None, None
MODE_NAMES = {}
GET_ACTIONS = ("data", "xlsx", "pdf", "email", "settings", "mail/status", "invoice/pending")
DATA_DIR = os.path.join(os.environ.get("DATA_DIR", "/var/lib/oefenen"), "huis")
PARTS = ("flat", "house")


def visible(user):
    allowed = {u.strip().lower() for u in os.environ.get("HUIS_USERS", "").split(",") if u.strip()}
    return user["role"] == "admin" or user["username"].lower() in allowed


def phrases():
    return set()


def ensure(con):
    con.execute("""CREATE TABLE IF NOT EXISTS huis_invoice (id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT UNIQUE, invoice_no TEXT,
                   due TEXT, waste REAL, water REAL, sanitation REAL, rates REAL, total REAL, meter_prev REAL, meter_curr REAL,
                   people_flat INTEGER, people_house INTEGER, opening_flat REAL, opening_house REAL, pdf TEXT, created INTEGER)""")
    con.execute("""CREATE TABLE IF NOT EXISTS huis_payment (id INTEGER PRIMARY KEY AUTOINCREMENT, part TEXT, invoice_id INTEGER,
                   date TEXT, amount REAL, note TEXT, created INTEGER)""")
    con.execute("CREATE TABLE IF NOT EXISTS huis_rent (id INTEGER PRIMARY KEY AUTOINCREMENT, part TEXT, date TEXT, amount REAL, month INTEGER)")
    con.execute("CREATE TABLE IF NOT EXISTS huis_settings (k TEXT PRIMARY KEY, v TEXT)")
    os.makedirs(DATA_DIR, exist_ok=True)


DEFAULTS = {"people_flat": "2", "people_house": "3", "agent_name": "", "agent_email": "", "cc": "", "signature": "", "property": ""}


def settings(con):
    s = dict(DEFAULTS)
    s.update({r["k"]: r["v"] for r in con.execute("SELECT k, v FROM huis_settings")})
    return s


# ---------- dates and money ----------
def iso(d):
    """'02/12/26', '02.12.2026', '2026-12-02' -> '2026-12-02'"""
    d = (d or "").strip()
    for fmt in ("%d/%m/%y", "%d/%m/%Y", "%d.%m.%Y", "%d.%m.%y", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.datetime.strptime(d, fmt).date().isoformat()
        except ValueError:
            pass
    raise ValueError(f"Unknown date: {d}")


def dmy(isod):
    return datetime.date.fromisoformat(isod).strftime("%d.%m.%Y") if isod else ""


def money(s):
    return float(str(s).replace(" ", "").replace(" ", "").replace(",", ""))


def rands(x):
    """R 1 058.50 (South African style)"""
    s = f"{abs(x):,.2f}".replace(",", " ")
    return ("-R " if x < -0.004 else "R ") + s


# ---------- reading the Tshwane invoice ----------
AMT = r"(-?(?:\d{1,3}(?: \d{3})+|\d+)\.\d{2})"   # "1 581.44" or "1581.44" (both Tshwane layouts)


def pdf_text(data):
    with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
        f.write(data)
        f.flush()
        try:
            out = subprocess.run(["pdftotext", "-layout", f.name, "-"], capture_output=True, timeout=30)
        except FileNotFoundError:
            raise ApiError(500, "pdftotext is not installed on the server (apt install poppler-utils)")
    if out.returncode != 0:
        raise ApiError(400, "This PDF can't be read.")
    return out.stdout.decode("utf-8", "replace")


def parse_invoice(text):
    def line_amount(label):
        m = re.search(rf"^\s*\d\d/\d\d/\d\d\s+{label}\s+{AMT}\s+{AMT}\s+{AMT}\s*$", text, re.M)
        return money(m.group(3)) if m else None
    inv = {
        "invoice_no": (re.search(r"TAX invoice\s*:\s*(\d+)", text) or [None, ""])[1],
        "date": iso(re.search(r"Issued\s*:\s*(\d\d/\d\d/\d\d)", text).group(1)) if re.search(r"Issued\s*:\s*(\d\d/\d\d/\d\d)", text) else None,
        "due": None,
        "rates": line_amount("Property Rates"),
        "waste": line_amount("Waste Management"),
        "water": line_amount("Water"),
        "sanitation": line_amount("Sanitation"),
        "total": None,
        "meter_prev": None, "meter_curr": None,
    }
    m = re.search(r"CURRENT ACCOUNT\s+DUE DATE\s+(\d\d/\d\d/\d\d)", text)
    if m:
        inv["due"] = iso(m.group(1))
    m = re.search(rf"(?:TOTAL LEVY|Total Current Levy) \(B\)\s+{AMT}\s+{AMT}\s+{AMT}", text, re.I)
    if m:
        inv["total"] = money(m.group(3))
    m = re.search(r"Meter:\s*\S+\s+Curr\s+(\d+)\s+Prev\s+(\d+)", text)
    if m:
        inv["meter_curr"], inv["meter_prev"] = float(m.group(1)), float(m.group(2))
    missing = [k for k in ("date", "waste", "water", "sanitation") if inv[k] is None]
    return inv, missing


# ---------- calculation (same as the spreadsheet) ----------
def split(inv):
    pf, ph = int(inv["people_flat"]), int(inv["people_house"])
    n = max(1, pf + ph)
    waste_half = (inv["waste"] or 0) / 2
    w_pp, s_pp = (inv["water"] or 0) / n, (inv["sanitation"] or 0) / n
    flat = waste_half + w_pp * pf + s_pp * pf
    house = waste_half + w_pp * ph + s_pp * ph
    return {"waste_half": waste_half, "water_pp": w_pp, "san_pp": s_pp,
            "water_flat": w_pp * pf, "water_house": w_pp * ph, "san_flat": s_pp * pf, "san_house": s_pp * ph,
            "flat": flat + (inv.get("opening_flat") or 0), "house": house + (inv.get("opening_house") or 0)}


def ledger(con):
    """Per part: rows (invoice, invoiced, payments, outstanding) and total outstanding."""
    invs = [dict(r) for r in con.execute("SELECT * FROM huis_invoice ORDER BY date")]
    pays = [dict(r) for r in con.execute("SELECT * FROM huis_payment ORDER BY date, id")]
    out = {}
    for part in PARTS:
        rows, total = [], 0.0
        for inv in invs:
            amount = split(inv)[part]
            if amount == 0 and not any(p["invoice_id"] == inv["id"] and p["part"] == part for p in pays):
                continue
            ps = [p for p in pays if p["invoice_id"] == inv["id"] and p["part"] == part]
            received = sum(p["amount"] for p in ps)
            rows.append({"invoice_id": inv["id"], "date": inv["date"], "invoiced": amount, "payments": ps, "received": received,
                         "outstanding": amount - received})
            total += amount - received
        out[part] = {"rows": rows, "total": total}
    return invs, out


def oldest_open(con, part):
    _, led = ledger(con)
    for r in led[part]["rows"]:
        if r["outstanding"] > 0.005:
            return r["invoice_id"]
    rows = led[part]["rows"]
    return rows[-1]["invoice_id"] if rows else None


def allocate(con, part, date, amount, note):
    """Spread a payment over the open invoices of this part, oldest first. The last invoice takes any remainder."""
    _, led = ledger(con)
    rows = led[part]["rows"]
    if not rows:
        raise ApiError(400, "There is no invoice yet")
    # What is really still open: the total outstanding, taken from the newest invoices backwards
    # (small over- and underpayments on old months cancel each other out).
    remaining, really_open = led[part]["total"], []
    for r in reversed(rows):
        if remaining <= 0.005:
            break
        take = min(max(r["outstanding"], 0), remaining)
        if take > 0.005:
            really_open.insert(0, (r["invoice_id"], round(take, 2)))
            remaining -= take
    left, made = round(amount, 2), []
    for i, (inv_id, open_amt) in enumerate(really_open):
        if left <= 0.005:
            break
        take = left if i == len(really_open) - 1 else min(left, open_amt)
        made.append((inv_id, take))
        left = round(left - take, 2)
    if left > 0.005:                       # nothing open (or overpaid): put the rest on the latest invoice
        made.append((rows[-1]["invoice_id"], left))
    for inv_id, amt in made:
        con.execute("INSERT INTO huis_payment(part, invoice_id, date, amount, note, created) VALUES(?,?,?,?,?,?)",
                    (part, inv_id, date, amt, note, int(time.time())))
    return made


# ---------- bank statement (Capitec PDF): only incoming payments ----------
STMT_AMT = r"-?\d{1,3}(?: \d{3})*\.\d{2}"


def parse_statement(text):
    out = []
    for line in text.splitlines():
        m = re.match(r"^\s*(\d\d/\d\d/\d{4})\s+(.+?)\s{2,}", line)
        if not m:
            continue
        desc = m.group(2).strip()
        amounts = re.findall(rf"(?<![\d.])({STMT_AMT})\*?(?![\d.])", line[m.end():])
        if len(amounts) < 2:
            continue
        first = amounts[0]
        if first.startswith("-") or "payment received" not in desc.lower():
            continue
        amount = money(first)
        low = desc.lower()
        kind = "rent" if "rent" in low else "wl" if any(k in low for k in ("w&l", "w & l", "water", "usage", "lights", "municipal")) else ""
        part = "flat" if "flat" in low else "house" if any(k in low for k in ("house", "main")) else ""
        clean = re.sub(r"^payment received:\s*", "", desc, flags=re.I)
        out.append({"date": iso(m.group(1)), "desc": clean, "amount": amount, "kind": kind, "part": part})
    return out


# ---------- import of the existing spreadsheet ----------
def import_xlsx(con, data):
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(data))
    names = {ws.title.strip().lower(): ws for ws in wb.worksheets}
    ew = next((ws for t, ws in names.items() if "water" in t), None)
    flat = next((ws for t, ws in names.items() if t.startswith("flat")), None)
    house = next((ws for t, ws in names.items() if t.startswith("house")), None)
    rent = next((ws for t, ws in names.items() if "rent" in t), None)
    if not ew:
        raise ApiError(400, "Sheet 'Electricity+Water' not found")
    con.execute("DELETE FROM huis_invoice")
    con.execute("DELETE FROM huis_payment")
    con.execute("DELETE FROM huis_rent")
    ps = settings(con)
    row_inv = {}
    opening_meter = ew["E3"].value
    open_date = iso(str(ew["A3"].value)) if ew["A3"].value else None
    if open_date:                         # opening line: only the meter reading (+ a possible opening amount for the flat)
        opening_flat = flat["B5"].value if flat is not None and isinstance(flat["B5"].value, (int, float)) else 0
        cur = con.execute("""INSERT INTO huis_invoice(date, waste, water, sanitation, rates, meter_curr, people_flat, people_house,
                             opening_flat, opening_house, created) VALUES(?,0,0,0,0,?,?,?,?,0,?)""",
                          (open_date, opening_meter, ps["people_flat"], ps["people_house"], opening_flat, int(time.time())))
        row_inv[3] = cur.lastrowid
    prev_meter = opening_meter
    r = 4
    while ew[f"A{r}"].value:
        d = iso(str(ew[f"A{r}"].value))
        cur = con.execute("""INSERT INTO huis_invoice(date, waste, water, sanitation, rates, meter_prev, meter_curr, people_flat, people_house,
                             opening_flat, opening_house, created) VALUES(?,?,?,?,?,?,?,?,?,0,0,?)""",
                          (d, ew[f"B{r}"].value or 0, ew[f"G{r}"].value or 0, ew[f"L{r}"].value or 0, ew[f"V{r}"].value or 0,
                           prev_meter, ew[f"E{r}"].value, ps["people_flat"], ps["people_house"], int(time.time())))
        row_inv[r] = cur.lastrowid
        prev_meter = ew[f"E{r}"].value
        r += 1
    n_pay = 0
    for ws, part in ((flat, "flat"), (house, "house")):
        if ws is None:
            continue
        for row in range(5, ws.max_row + 1):
            ref, rdate, ramt = ws[f"A{row}"].value, ws[f"C{row}"].value, ws[f"D{row}"].value
            m = re.search(r"!A(\d+)$", str(ref or ""))
            if not m or not ramt:
                continue
            inv_id = row_inv.get(int(m.group(1)))
            if inv_id:
                con.execute("INSERT INTO huis_payment(part, invoice_id, date, amount, note, created) VALUES(?,?,?,?,?,?)",
                            (part, inv_id, iso(str(rdate)) if rdate else None, float(ramt), "imported", int(time.time())))
                n_pay += 1
    n_rent = 0
    if rent is not None:
        for row in range(3, rent.max_row + 1):
            d, amt = rent[f"A{row}"].value, rent[f"B{row}"].value
            if not d or not isinstance(amt, (int, float)):
                continue
            part = "flat" if rent[f"C{row}"].value else "house"
            con.execute("INSERT INTO huis_rent(part, date, amount, month) VALUES(?,?,?,?)",
                        (part, iso(str(d)), amt, rent[f"C{row}"].value or rent[f"D{row}"].value))
            n_rent += 1
    with open(os.path.join(DATA_DIR, "template.xlsx"), "wb") as f:
        f.write(data)
    return {"invoices": len(row_inv), "payments": n_pay, "rent": n_rent}


# ---------- spreadsheet in the same layout ----------
def build_xlsx(con):
    import copy
    import openpyxl
    tpl = os.path.join(DATA_DIR, "template.xlsx")
    if not os.path.exists(tpl):
        raise ApiError(400, "Import the current spreadsheet first (Settings).")
    wb = openpyxl.load_workbook(tpl)
    invs, led = ledger(con)
    names = {ws.title.strip().lower(): ws for ws in wb.worksheets}
    ew = next(ws for t, ws in names.items() if "water" in t)
    ewn = ew.title.replace("'", "''")
    today = datetime.date.today().strftime("%d.%m.%Y")

    def style_row(ws, src_row, dst_row, cols):
        for c in cols:
            ws[f"{c}{dst_row}"]._style = copy.copy(ws[f"{c}{src_row}"]._style)

    def clear(ws, start, cols):
        for row in range(start, ws.max_row + 1):
            for c in cols:
                ws[f"{c}{row}"].value = None

    # sheet 1: Electricity+Water
    cols = "ABCDEFGHIJKLMNOPQRSTUVW"
    clear(ew, 3, "ABEFGHLMQRSUVW" + "CINJO")
    ew["I3"], ew["J3"], ew["N3"], ew["O3"] = "", "", "", ""
    base = invs[0] if invs and invs[0]["water"] == 0 and invs[0]["waste"] == 0 else None
    rows_ew = {}
    r = 3
    if base:
        ew["A3"], ew["E3"] = dmy(base["date"]), base["meter_curr"]
        rows_ew[base["id"]] = 3
        r = 4
    last = invs[-1] if invs else None
    pf, ph = (last["people_flat"], last["people_house"]) if last else (2, 3)
    ew["I3"] = f"x{pf} ({pf} person)"
    ew["J3"] = f"x{ph} ({ph} person in the house)"
    ew["N3"], ew["O3"] = ew["I3"].value, ew["J3"].value
    for inv in invs:
        if base and inv["id"] == base["id"]:
            continue
        if r > 4:
            style_row(ew, 4, r, cols)
        n = inv["people_flat"] + inv["people_house"]
        ew[f"A{r}"] = dmy(inv["date"])
        ew[f"B{r}"] = inv["waste"]
        ew[f"C{r}"] = f"=B{r}/2"
        ew[f"E{r}"] = inv["meter_curr"]
        ew[f"F{r}"] = f"=E{r}-E{r - 1}"
        ew[f"G{r}"] = inv["water"]
        ew[f"H{r}"] = f"=G{r}/{n}"
        ew[f"I{r}"] = f"=H{r}*{inv['people_flat']}"
        ew[f"J{r}"] = f"=H{r}*{inv['people_house']}"
        ew[f"L{r}"] = inv["sanitation"]
        ew[f"M{r}"] = f"=L{r}/{n}"
        ew[f"N{r}"] = f"=M{r}*{inv['people_flat']}"
        ew[f"O{r}"] = f"=M{r}*{inv['people_house']}"
        ew[f"Q{r}"] = f"=A{r}"
        ew[f"R{r}"] = f"=C{r}+I{r}+N{r}"
        ew[f"S{r}"] = f"=C{r}+J{r}+O{r}"
        ew[f"U{r}"] = f"=R{r}+S{r}"
        ew[f"V{r}"] = inv["rates"]
        ew[f"W{r}"] = f"=U{r}+V{r}"
        rows_ew[inv["id"]] = r
        r += 1

    # sheets 2 and 3: Flat / House outstanding
    for part, prefix, col in (("flat", "flat", "R"), ("house", "house", "S")):
        ws = next((w for t, w in names.items() if t.startswith(prefix)), None)
        if ws is None:
            continue
        ws["A1"] = f"Outstanding on {today}"
        first = 5
        clear(ws, first, "ABCDEF")
        r = first
        for row in led[part]["rows"]:
            if r > first + 1:
                style_row(ws, first + 1, r, "ABCDE")
            ewr = rows_ew[row["invoice_id"]]
            ws[f"A{r}"] = f"='{ewn}'!A{ewr}"
            inv = next(i for i in invs if i["id"] == row["invoice_id"])
            opening = inv["opening_" + part]
            ws[f"B{r}"] = opening if ewr == 3 else f"='{ewn}'!{col}{ewr}"
            if row["payments"]:
                ws[f"C{r}"] = dmy(row["payments"][-1]["date"])
                amounts = [p["amount"] for p in row["payments"]]
                ws[f"D{r}"] = amounts[0] if len(amounts) == 1 else "=" + "+".join(f"{a:g}" for a in amounts)
            ws[f"E{r}"] = f"=B{r}-D{r}"
            r += 1
        total_row = r + 1
        style_row(ws, first, total_row, "ABCDE")
        ws[f"E{total_row}"] = f"=SUM(E{first}:E{r})"
        ws[f"F{total_row}"] = "Total Outstanding"

    # sheet 4: Rent Received
    rent = next((w for t, w in names.items() if "rent" in t), None)
    if rent is not None:
        clear(rent, 4, "ABCD")
        for c in "ABCD":
            rent[f"{c}3"].value = None
        r = 3
        for x in con.execute("SELECT * FROM huis_rent ORDER BY id"):
            if r > 3:
                style_row(rent, 3, r, "ABCD")
            rent[f"A{r}"] = dmy(x["date"])
            rent[f"B{r}"] = x["amount"]
            rent[f"{'C' if x['part'] == 'flat' else 'D'}{r}"] = x["month"]
            r += 1
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


# ---------- email ----------
def statement(con, inv_id):
    """Per part, for the e-mail: what was due after the previous invoice, what came in since then,
    the shortfall (or credit), this month's amount and the balance now due."""
    invs = [dict(r) for r in con.execute("SELECT * FROM huis_invoice ORDER BY date")]
    pays = [dict(r) for r in con.execute("SELECT * FROM huis_payment ORDER BY date, id")]
    idx = next(i for i, v in enumerate(invs) if v["id"] == inv_id)
    inv = invs[idx]
    prev = invs[idx - 1] if idx > 0 else None
    nxt = invs[idx + 1]["date"] if idx + 1 < len(invs) else "9999-12-31"
    cut = prev["date"] if prev else "0000-00-00"
    out = {}
    for part in PARTS:
        before = sum(split(v)[part] for v in invs[:idx])
        paid_before = sum(p["amount"] for p in pays if p["part"] == part and p["date"] <= cut)
        def by_day(lo, hi):                           # one line per day (a split payment counts once)
            res = []
            for p in pays:
                if p["part"] == part and lo < p["date"] <= hi:
                    if res and res[-1]["date"] == p["date"]:
                        res[-1]["amount"] += p["amount"]
                    else:
                        res.append({"date": p["date"], "amount": p["amount"]})
            return res
        received = by_day(cut, inv["date"])            # up to this invoice: pays the previous month(s)
        later = by_day(inv["date"], nxt[:10] if nxt < "9999" else "9999-12-31")   # after it: towards this month
        if nxt < "9999":
            later = [r for r in later if r["date"] < nxt]
        due_prev = before - paid_before
        got = sum(r["amount"] for r in received)
        short = due_prev - got
        now = split(inv)[part]
        already = sum(r["amount"] for r in later)
        out[part] = {"prev_date": prev["date"] if prev else None, "due_prev": due_prev, "received": received,
                     "received_total": got, "shortfall": short, "this_month": now, "later": later,
                     "later_total": already, "balance": short + now - already}
    return out


def email_for(con, inv_id):
    s = settings(con)
    inv = dict(con.execute("SELECT * FROM huis_invoice WHERE id=?", (inv_id,)).fetchone())
    sp = split(inv)
    st = statement(con, inv_id)
    month = datetime.date.fromisoformat(inv["date"]).strftime("%B %Y")
    first = (s["agent_name"] or "").split(" ")[0] or "there"
    kl = (inv["meter_curr"] or 0) - (inv["meter_prev"] or 0)
    prop = f" {s['property']}" if s["property"] else ""
    names = {"flat": "Flat", "house": "House"}
    people = {"flat": inv["people_flat"], "house": inv["people_house"]}

    def status(x):
        if x > 0.005:
            return f"Shortfall: {rands(x)} still outstanding"
        if x < -0.005:
            return f"Paid in full, with {rands(-x)} overpaid (taken off the balance below)"
        return "Paid in full ✔"

    lines = [f"Hi {first},", "",
             f"Please find attached the City of Tshwane invoice of {dmy(inv['date'])} and the updated cost breakdown.", ""]
    if any(st[p]["prev_date"] for p in PARTS):
        lines += ["1. PAYMENTS RECEIVED – thank you", ""]
        for p in PARTS:
            x = st[p]
            if not x["prev_date"] or (abs(x["due_prev"]) < 0.005 and not x["received"]):
                continue
            rec = ", ".join(f"{rands(r['amount'])} on {dmy(r['date'])}" for r in x["received"]) or "nothing received yet"
            lines += [f"{names[p]}:",
                      f"• Due after the previous invoice ({dmy(x['prev_date'])}): {rands(x['due_prev'])}",
                      f"• Received: {rec}" + (f" (total {rands(x['received_total'])})" if len(x["received"]) > 1 else ""),
                      f"• {status(x['shortfall'])}", ""]
    lines += [f"2. THIS MONTH – please invoice the tenants (Tshwane invoice {dmy(inv['date'])}):",
              *[f"• {names[p]} ({people[p]} persons): {rands(sp[p])}" for p in PARTS], "",
              "Breakdown:",
              f"• Waste management {rands(inv['waste'])}: split 50/50 ({rands(sp['waste_half'])} each)",
              f"• Water {rands(inv['water'])} ({kl:g} kL, meter {inv['meter_prev']:g} → {inv['meter_curr']:g}): {rands(sp['water_pp'])} per person",
              f"• Sanitation {rands(inv['sanitation'])}: {rands(sp['san_pp'])} per person",
              f"• Property rates {rands(inv['rates'])} are for our account." if inv["rates"] else "", "",
              "3. BALANCE NOW DUE TO US:"]
    for p in PARTS:
        x = st[p]
        parts = []
        if x["shortfall"] > 0.005:
            parts.append(f"{rands(x['shortfall'])} shortfall")
        if parts or x["shortfall"] < -0.005 or x["later"]:
            parts.append(f"{rands(x['this_month'])} this month")
        if x["shortfall"] < -0.005:
            parts.append(f"less {rands(-x['shortfall'])} overpaid")
        for r in x["later"]:
            parts.append(f"less {rands(r['amount'])} received on {dmy(r['date'])}")
        extra = f" ({' + '.join(parts)})".replace("+ less", "less") if len(parts) > 1 else ""
        bal = x["balance"]
        label = f"{rands(bal)}" if bal > -0.005 else f"nothing – {rands(-bal)} in credit"
        lines.append(f"• {names[p]}: {label}{extra}")
    lines.append("")
    if inv["due"]:
        lines.append(f"The municipal account is due on {dmy(inv['due'])}, so we would appreciate payment before then.")
    lines += ["Please let me know if any of these amounts differ from your records.", "", "Kind regards,", s["signature"] or ""]
    body = "\n".join(x for i, x in enumerate(lines) if x != "" or (i and lines[i - 1] != ""))
    subject = f"Municipal account{prop} – {month} (Tshwane invoice {dmy(inv['date'])})"
    return {"to": s["agent_email"], "cc": s["cc"], "subject": subject, "body": body.strip(), "statement": st,
            "html": email_html(inv, sp, st, first, s["signature"] or "")}


# ---------- the same e-mail as an accountant-style statement (HTML, inline styles for Gmail) ----------
C = {"navy": "#1d3f91", "navy_lt": "#e8edf8", "line": "#d9dee8", "muted": "#6b7280", "inv": "#fff8e6",
     "pay": "#e8f5e9", "pay_txt": "#1b7a35", "due": "#c62828", "due_bg": "#fdecea", "ok": "#1b7a35", "ok_bg": "#e8f5e9"}


def _r(x, blank_zero=False):
    if blank_zero and abs(x) < 0.005:
        return ""
    return rands(x).replace(" ", "&nbsp;")


def email_html(inv, sp, st, first, signature):
    import html as _h
    names = {"flat": "Flat", "house": "House"}
    td = f"padding:7px 10px;border-bottom:1px solid {C['line']};font-size:14px"
    num = td + ";text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums"
    th = f"padding:8px 10px;background:{C['navy']};color:#fff;font-size:13px;font-weight:600;text-align:left"
    thr = th.replace("text-align:left", "text-align:right")
    tbl = f"border-collapse:collapse;width:100%;max-width:680px;border:1px solid {C['line']};margin:6px 0 18px"
    h2 = f"font-size:16px;color:{C['navy']};margin:22px 0 4px;border-bottom:2px solid {C['navy']};padding-bottom:4px;max-width:680px"

    def bal_cell(b, extra=""):
        col = C["due"] if b > 0.005 else C["ok"]
        txt = _r(b) if b > -0.005 else _r(-b) + "&nbsp;CR"
        return f'<td style="{num};color:{col};{extra}">{txt}</td>'

    # 1. summary
    summary = [f'<table style="{tbl}"><tr><th style="{th}">Account</th><th style="{thr}">Due after previous invoice</th>'
               f'<th style="{thr}">Payments received</th><th style="{thr}">This month</th><th style="{thr}">Balance due</th></tr>']
    for p in PARTS:
        x = st[p]
        paid = x["received_total"] + x["later_total"]
        b = x["balance"]
        bg = C["due_bg"] if b > 0.005 else C["ok_bg"]
        summary.append(f'<tr><td style="{td};font-weight:600">{names[p]}</td><td style="{num}">{_r(x["due_prev"])}</td>'
                       f'<td style="{num};color:{C["pay_txt"]}">{_r(paid)}</td><td style="{num}">{_r(x["this_month"])}</td>'
                       f'<td style="{num};background:{bg};font-weight:700;color:{C["due"] if b > 0.005 else C["ok"]}">'
                       f'{_r(b) if b > -0.005 else _r(-b) + "&nbsp;CR"}</td></tr>')
    summary.append("</table>")

    # 2. statement per part, with running balance
    statements = []
    for p in PARTS:
        x = st[p]
        rows = []
        bal = x["due_prev"]
        opening = f"Balance after invoice {dmy(x['prev_date'])}" if x["prev_date"] else "Opening balance"
        rows.append(f'<tr style="background:{C["navy_lt"]}"><td style="{td}">{dmy(x["prev_date"]) if x["prev_date"] else ""}</td>'
                    f'<td style="{td};font-style:italic">{opening}</td><td style="{num}"></td><td style="{num}"></td>{bal_cell(bal)}</tr>')
        events = [("pay", r) for r in x["received"]] + [("inv", None)] + [("pay", r) for r in x["later"]]
        for kind, r in events:
            if kind == "pay":
                bal -= r["amount"]
                rows.append(f'<tr style="background:{C["pay"]}"><td style="{td}">{dmy(r["date"])}</td>'
                            f'<td style="{td};color:{C["pay_txt"]}">Payment received – thank you</td><td style="{num}"></td>'
                            f'<td style="{num};color:{C["pay_txt"]};font-weight:600">{_r(r["amount"])}</td>{bal_cell(bal)}</tr>')
            else:
                if abs(bal) > 0.005:
                    word = "Shortfall carried forward" if bal > 0 else "Overpaid, carried forward"
                    rows.append(f'<tr><td style="{td}"></td><td style="{td};color:{C["due"] if bal > 0 else C["ok"]};font-weight:600">{word}</td>'
                                f'<td style="{num}"></td><td style="{num}"></td>{bal_cell(bal)}</tr>')
                bal += x["this_month"]
                rows.append(f'<tr style="background:{C["inv"]}"><td style="{td}">{dmy(inv["date"])}</td>'
                            f'<td style="{td}">Tshwane invoice {dmy(inv["date"])} – {names[p]} share</td>'
                            f'<td style="{num};font-weight:600">{_r(x["this_month"])}</td><td style="{num}"></td>{bal_cell(bal)}</tr>')
        rows.append(f'<tr><td style="{td};border-top:2px solid {C["navy"]}"></td><td style="{td};border-top:2px solid {C["navy"]};font-weight:700">'
                    f'{"Balance due to us" if bal > -0.005 else "In credit"}</td><td style="{num};border-top:2px solid {C["navy"]}"></td>'
                    f'<td style="{num};border-top:2px solid {C["navy"]}"></td>'
                    f'{bal_cell(bal, "font-weight:700;border-top:2px solid " + C["navy"])}</tr>')
        statements.append(f'<div style="font-weight:700;margin-top:10px">{names[p]}</div><table style="{tbl}"><tr><th style="{th}">Date</th>'
                          f'<th style="{th}">Description</th><th style="{thr}">Charged</th><th style="{thr}">Paid</th>'
                          f'<th style="{thr}">Balance</th></tr>{"".join(rows)}</table>')

    # 3. this month's split
    kl = (inv["meter_curr"] or 0) - (inv["meter_prev"] or 0)
    pf, ph = inv["people_flat"], inv["people_house"]
    items = [("Waste management", "split 50/50", inv["waste"], sp["waste_half"], sp["waste_half"]),
             ("Water", f"{kl:g} kL (meter {inv['meter_prev']:g} → {inv['meter_curr']:g}), per person", inv["water"], sp["water_flat"], sp["water_house"]),
             ("Sanitation", "per person", inv["sanitation"], sp["san_flat"], sp["san_house"])]
    split_rows = "".join(f'<tr><td style="{td}">{a}<div style="font-size:12px;color:{C["muted"]}">{b}</div></td><td style="{num}">{_r(t)}</td>'
                         f'<td style="{num}">{_r(f)}</td><td style="{num}">{_r(h)}</td></tr>' for a, b, t, f, h in items)
    if inv["rates"]:
        split_rows += (f'<tr><td style="{td};color:{C["muted"]}">Property rates<div style="font-size:12px">for the owners\' account, not passed on</div></td>'
                       f'<td style="{num};color:{C["muted"]}">{_r(inv["rates"])}</td><td style="{num}"></td><td style="{num}"></td></tr>')
    split_rows += (f'<tr style="background:{C["navy_lt"]}"><td style="{td};font-weight:700">To invoice the tenants</td>'
                   f'<td style="{num};font-weight:700">{_r(sp["flat"] + sp["house"])}</td><td style="{num};font-weight:700">{_r(sp["flat"])}</td>'
                   f'<td style="{num};font-weight:700">{_r(sp["house"])}</td></tr>')
    split_tbl = (f'<table style="{tbl}"><tr><th style="{th}">Item</th><th style="{thr}">Tshwane</th><th style="{thr}">Flat ({pf}&nbsp;p.)</th>'
                 f'<th style="{thr}">House ({ph}&nbsp;p.)</th></tr>{split_rows}</table>')

    due = f"The municipal account is due on <b>{dmy(inv['due'])}</b>, so we would appreciate payment before then. " if inv.get("due") else ""
    return f"""<div style="font-family:Arial,Helvetica,sans-serif;color:#1f2937;font-size:14px;line-height:1.45">
<p>Hi {_h.escape(first)},</p>
<p>Please find attached the City of Tshwane invoice of {dmy(inv['date'])} and the updated cost breakdown. Below is the statement for the Flat and the House.</p>
<div style="{h2}">1. Summary</div>{''.join(summary)}
<div style="{h2}">2. Statement</div>
<div style="font-size:12px;color:{C['muted']}">Charged = municipal costs for the tenants · Paid = payments received from you · Balance in <span style="color:{C['due']}">red</span> is still due, <span style="color:{C['ok']}">green</span> is paid / in credit (CR).</div>
{''.join(statements)}
<div style="{h2}">3. This month: please invoice the tenants</div>{split_tbl}
<p>{due}Please let me know if any of these amounts differ from your records.</p>
<p>Kind regards,<br>{_h.escape(signature)}</p></div>"""


# ---------- invoice check / save (used by the screen and by the e-mail watcher) ----------
def check_invoice(con, data):
    inv, missing = parse_invoice(pdf_text(data))
    last = con.execute("SELECT meter_curr, people_flat, people_house FROM huis_invoice WHERE date < ? ORDER BY date DESC LIMIT 1",
                       (inv["date"] or "9999",)).fetchone()
    s = settings(con)
    inv["people_flat"] = int(last["people_flat"]) if last else int(s["people_flat"])
    inv["people_house"] = int(last["people_house"]) if last else int(s["people_house"])
    warn = []
    if last and inv["meter_prev"] is not None and last["meter_curr"] is not None and abs(inv["meter_prev"] - last["meter_curr"]) > 0.01:
        warn.append(f"The previous meter reading on this invoice ({inv['meter_prev']:g}) differs from the last saved reading ({last['meter_curr']:g}).")
    if inv["date"] and con.execute("SELECT 1 FROM huis_invoice WHERE date=?", (inv["date"],)).fetchone():
        warn.append("An invoice with this date already exists. Saving will replace it.")
    if inv["total"] is not None and None not in (inv["rates"], inv["waste"], inv["water"], inv["sanitation"]):
        if abs(inv["rates"] + inv["waste"] + inv["water"] + inv["sanitation"] - inv["total"]) > 0.05:
            warn.append("The parts don't add up to the invoice total: please check the amounts.")
    return inv, missing, warn


def keep_upload(data):
    os.makedirs(DATA_DIR, exist_ok=True)
    name = f"upload-{int(time.time() * 1000)}.pdf"
    with open(os.path.join(DATA_DIR, name), "wb") as f:
        f.write(data)
    return name


def save_invoice(con, b):
    try:
        d = iso(b.get("date"))
        vals = {k: float(b.get(k) or 0) for k in ("waste", "water", "sanitation", "rates", "total", "meter_prev", "meter_curr")}
        pf, ph = int(b.get("people_flat")), int(b.get("people_house"))
    except (TypeError, ValueError) as e:
        raise ApiError(400, f"Please check the values: {e}")
    if pf < 0 or ph < 0 or pf + ph == 0:
        raise ApiError(400, "Number of people must be at least 1 in total")
    pdf = None
    up = os.path.basename(str(b.get("upload") or ""))
    if up.startswith("upload-") and os.path.exists(os.path.join(DATA_DIR, up)):
        pdf = f"tshwane-{d}.pdf"
        os.replace(os.path.join(DATA_DIR, up), os.path.join(DATA_DIR, pdf))
    old = con.execute("SELECT id FROM huis_invoice WHERE date=?", (d,)).fetchone()
    due = iso(b["due"]) if b.get("due") else None
    if old:
        con.execute("""UPDATE huis_invoice SET invoice_no=?, due=?, waste=?, water=?, sanitation=?, rates=?, total=?, meter_prev=?, meter_curr=?,
                       people_flat=?, people_house=?, pdf=COALESCE(?, pdf) WHERE id=?""",
                    (b.get("invoice_no"), due, *vals.values(), pf, ph, pdf, old["id"]))
        inv_id = old["id"]
    else:
        cur = con.execute("""INSERT INTO huis_invoice(date, invoice_no, due, waste, water, sanitation, rates, total, meter_prev, meter_curr,
                             people_flat, people_house, opening_flat, opening_house, pdf, created) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,0,0,?,?)""",
                          (d, b.get("invoice_no"), due, *vals.values(), pf, ph, pdf, int(time.time())))
        inv_id = cur.lastrowid
    for f in os.listdir(DATA_DIR):                    # tidy old uploads that were never saved
        if f.startswith("upload-") and os.path.getmtime(os.path.join(DATA_DIR, f)) < time.time() - 86400:
            os.remove(os.path.join(DATA_DIR, f))
    return inv_id


def start(get_db):
    """Called once by the server: starts the e-mail watcher if it is configured."""
    automail.start(get_db)


# ---------- API ----------
def b64(data_url):
    if not data_url:
        raise ApiError(400, "No file")
    return base64.b64decode(data_url.split(",", 1)[-1])


def handle(action, ctx):
    con = ctx.con
    ensure(con)

    if action == "home" or action == "data":
        invs, led = ledger(con)
        out = []
        for inv in invs:
            sp = split(inv)
            out.append({**{k: inv[k] for k in ("id", "date", "invoice_no", "due", "waste", "water", "sanitation", "rates", "total",
                                                 "meter_prev", "meter_curr", "people_flat", "people_house")},
                        "flat": sp["flat"], "house": sp["house"], "has_pdf": bool(inv["pdf"]), "opening": not (inv["water"] or inv["waste"])})
        return {"invoices": out[::-1], "ledger": led, "settings": settings(con),
                "template": os.path.exists(os.path.join(DATA_DIR, "template.xlsx")),
                "rent": [dict(r) for r in con.execute("SELECT * FROM huis_rent ORDER BY id DESC LIMIT 24")],
                "pending": json.loads(settings(con).get("pending") or "null"), "mail": automail.flags()}

    if action == "settings":
        return settings(con)

    if action == "settings/save":
        b = ctx.body()
        for k in DEFAULTS:
            if k in b:
                con.execute("INSERT OR REPLACE INTO huis_settings(k, v) VALUES(?,?)", (k, str(b[k]).strip()[:300]))
        return {"ok": True}

    if action == "import":
        return import_xlsx(con, b64(ctx.body().get("file")))

    if action == "invoice/read":
        data = b64(ctx.body().get("file"))
        inv, missing, warn = check_invoice(con, data)
        inv["upload"] = keep_upload(data)
        return {"invoice": inv, "missing": missing, "warnings": warn, "preview": split(inv) if not missing else None}

    if action == "invoice/save":
        inv_id = save_invoice(con, ctx.body())
        if con.execute("SELECT 1 FROM huis_settings WHERE k='pending'").fetchone():
            pend = json.loads(settings(con).get("pending") or "{}")
            if pend.get("date") == con.execute("SELECT date FROM huis_invoice WHERE id=?", (inv_id,)).fetchone()["date"]:
                con.execute("DELETE FROM huis_settings WHERE k='pending'")
        return {"ok": True, "id": inv_id}

    if action == "invoice/pending":           # invoice from e-mail that needs a human check
        pend = json.loads(settings(con).get("pending") or "{}")
        path = os.path.join(DATA_DIR, os.path.basename(pend.get("file") or "x"))
        if not os.path.exists(path):
            raise ApiError(404, "No invoice waiting")
        with open(path, "rb") as f:
            data = f.read()
        inv, missing, warn = check_invoice(con, data)
        inv["upload"] = keep_upload(data)
        return {"invoice": inv, "missing": missing, "warnings": warn, "preview": split(inv) if not missing else None}

    if action == "mail/status":
        return automail.status(con)

    if action == "mail/check":
        if ctx.me["role"] != "admin" and not visible(ctx.me):
            raise ApiError(403, "No access")
        return automail.run_once(con, notify_quiet=False)

    if action == "email/draft":
        inv_id = int(ctx.body().get("id") or 0)
        if not inv_id:
            raise ApiError(400, "No invoice")
        automail.make_draft(con, inv_id)
        return {"ok": True}

    if action == "invoice/delete":
        con.execute("DELETE FROM huis_payment WHERE invoice_id=?", (int(ctx.body().get("id") or 0),))
        con.execute("DELETE FROM huis_invoice WHERE id=?", (int(ctx.body().get("id") or 0),))
        return {"ok": True}

    if action == "payment/add":
        b = ctx.body()
        part = b.get("part")
        if part not in PARTS:
            raise ApiError(400, "Flat or House?")
        try:
            amount, d = float(b.get("amount")), iso(b.get("date"))
        except (TypeError, ValueError):
            raise ApiError(400, "Please check the date and amount")
        if str(b.get("invoice_id") or "auto") == "auto":
            allocate(con, part, d, amount, (b.get("note") or "")[:200])
            return {"ok": True}
        inv_id = int(b.get("invoice_id") or 0) or oldest_open(con, part)
        if not inv_id:
            raise ApiError(400, "There is no invoice yet")
        con.execute("INSERT INTO huis_payment(part, invoice_id, date, amount, note, created) VALUES(?,?,?,?,?,?)",
                    (part, inv_id, d, amount, (b.get("note") or "")[:200], int(time.time())))
        return {"ok": True}

    if action == "bank/read":
        data = b64(ctx.body().get("file"))
        rows = parse_statement(pdf_text(data))          # the statement itself is NOT stored
        for r in rows:
            if r["kind"] == "rent":
                dup = con.execute("SELECT 1 FROM huis_rent WHERE date=? AND ABS(amount-?)<0.01", (r["date"], r["amount"])).fetchone()
            else:
                dup = con.execute("SELECT 1 FROM huis_payment WHERE date=? GROUP BY part, date HAVING ABS(SUM(amount)-?)<0.01",
                                  (r["date"], r["amount"])).fetchone()
            r["duplicate"] = bool(dup)
            r["use"] = bool(r["kind"] and r["part"] and not dup)
        return {"rows": rows}

    if action == "bank/save":
        made = {"payments": 0, "rent": 0}
        for r in ctx.body().get("rows") or []:
            if not r.get("use") or r.get("part") not in PARTS or r.get("kind") not in ("wl", "rent"):
                continue
            try:
                d, amt = iso(r.get("date")), float(r.get("amount"))
            except (TypeError, ValueError):
                continue
            note = ("bank: " + str(r.get("desc") or ""))[:200]
            if r["kind"] == "wl":
                allocate(con, r["part"], d, amt, note)
                made["payments"] += 1
            else:
                last = con.execute("SELECT MAX(month) m FROM huis_rent WHERE part=?", (r["part"],)).fetchone()["m"] or 0
                con.execute("INSERT INTO huis_rent(part, date, amount, month) VALUES(?,?,?,?)", (r["part"], d, amt, last + 1))
                made["rent"] += 1
        return made

    if action == "payment/delete":
        con.execute("DELETE FROM huis_payment WHERE id=?", (int(ctx.body().get("id") or 0),))
        return {"ok": True}

    if action == "rent/add":
        b = ctx.body()
        if b.get("part") not in PARTS:
            raise ApiError(400, "Flat or House?")
        try:
            d, amt = iso(b.get("date")), float(b.get("amount"))
        except (TypeError, ValueError):
            raise ApiError(400, "Please check the date and amount")
        last = con.execute("SELECT MAX(month) m FROM huis_rent WHERE part=?", (b["part"],)).fetchone()["m"] or 0
        con.execute("INSERT INTO huis_rent(part, date, amount, month) VALUES(?,?,?,?)", (b["part"], d, amt, int(b.get("month") or last + 1)))
        return {"ok": True}

    if action == "rent/date":
        b = ctx.body()
        try:
            con.execute("UPDATE huis_rent SET date=? WHERE id=?", (iso(b.get("date")), int(b.get("id") or 0)))
        except ValueError:
            raise ApiError(400, "Please check the date")
        return {"ok": True}

    if action == "rent/delete":
        con.execute("DELETE FROM huis_rent WHERE id=?", (int(ctx.body().get("id") or 0),))
        return {"ok": True}

    if action == "xlsx":
        data = build_xlsx(con)
        name = f"Renting_House_{datetime.date.today().year}.xlsx"
        ctx.h.send(200, data, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                   {"Content-Disposition": f'attachment; filename="{name}"'})
        return None

    if action == "pdf":
        inv = con.execute("SELECT date, pdf FROM huis_invoice WHERE id=?", (int(ctx.qs.get("id", ["0"])[0] or 0),)).fetchone()
        if not inv or not inv["pdf"]:
            raise ApiError(404, "No PDF")
        with open(os.path.join(DATA_DIR, os.path.basename(inv["pdf"])), "rb") as f:
            data = f.read()
        ctx.h.send(200, data, "application/pdf", {"Content-Disposition": f'inline; filename="Tshwane-{dmy(inv["date"])}.pdf"'})
        return None

    if action == "email":
        inv_id = int(ctx.qs.get("id", ["0"])[0] or 0)
        if not inv_id:
            r = con.execute("SELECT id FROM huis_invoice ORDER BY date DESC LIMIT 1").fetchone()
            inv_id = r["id"] if r else 0
        if not inv_id:
            raise ApiError(404, "No invoice")
        return email_for(con, inv_id)

    raise ApiError(404, "Unknown")


from . import automail  # noqa: E402  (needs the functions above)
