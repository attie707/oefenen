"""E-mail automation for the House SA admin.

1. Watches the mailbox that receives the City of Tshwane invoices (IMAP, Gmail app password).
2. A new invoice is read and, when everything checks out, saved automatically.
   If something looks off, it is parked as "waiting for a check" instead.
3. A ready e-mail to the agent (with the invoice PDF and the spreadsheet) is put in the Drafts
   of the sender's Gmail (IMAP APPEND, never sent).
4. A short message goes to Home Assistant (webhook), which posts it in the Telegram group.

All settings come from /etc/oefenen-tts.env (never from the repository):
  HUIS_IMAP_USER / HUIS_IMAP_PASSWORD     mailbox that receives the Tshwane e-mails
  HUIS_DRAFT_USER / HUIS_DRAFT_PASSWORD   Gmail account that gets the draft (Alla)
  HUIS_NOTIFY_URL                          Home Assistant webhook URL
  HUIS_APP_URL                             link in the message, e.g. https://oefenen.example/huis/
  HUIS_MAIL_FROM                           sender domain to watch (default tshwane.gov.za)
  HUIS_MAIL_MINUTES                        how often to look (default 15)
"""
import datetime
import email
import email.policy
import imaplib
import json
import os
import re
import threading
import time
import traceback
import urllib.request
from email.message import EmailMessage
from email.utils import formatdate, make_msgid

from engine import ApiError
from . import (DATA_DIR, build_xlsx, check_invoice, dmy, email_for, keep_upload, rands, save_invoice, settings, split)

IMAP_HOST = "imap.gmail.com"
_lock = threading.Lock()
_started = False


def env(k, default=""):
    return os.environ.get(k, default).strip()


def flags():
    return {"watch": bool(env("HUIS_IMAP_USER") and env("HUIS_IMAP_PASSWORD")),
            "draft": bool(env("HUIS_DRAFT_USER") and env("HUIS_DRAFT_PASSWORD")),
            "notify": bool(env("HUIS_NOTIFY_URL"))}


def _set(con, k, v):
    con.execute("INSERT OR REPLACE INTO huis_settings(k, v) VALUES(?,?)", (k, v))


def status(con):
    s = settings(con)
    return {**flags(), "last_check": s.get("mail_last_check"), "last_result": s.get("mail_last_result"),
            "pending": json.loads(s.get("pending") or "null")}


# ---------- IMAP helpers ----------
def _login(user, password):
    m = imaplib.IMAP4_SSL(IMAP_HOST, 993, timeout=60)
    m.login(user, password.replace(" ", ""))          # Google shows app passwords in groups of 4
    return m


def _special_folder(m, flag, fallback):
    """Gmail translates folder names ("[Gmail]/Concepten"), so look for the special-use flag."""
    typ, rows = m.list()
    for raw in rows or []:
        line = raw.decode("utf-8", "replace") if isinstance(raw, bytes) else str(raw)
        if flag.lower() in line.lower():
            mm = re.search(r'"([^"]+)"\s*$', line) or re.search(r"\s(\S+)\s*$", line)
            if mm:
                return mm.group(1)
    return fallback


def _pdfs(msg):
    for part in msg.walk():
        name = part.get_filename() or ""
        ctype = part.get_content_type()
        if ctype == "application/pdf" or name.lower().endswith(".pdf"):
            data = part.get_payload(decode=True)
            if data and data[:5] == b"%PDF-":
                yield name, data


# ---------- the watcher ----------
def run_once(con, notify_quiet=True):
    """Look for new Tshwane e-mails. Returns a short report."""
    if not flags()["watch"]:
        return {"ok": False, "message": "E-mail watching is not set up (HUIS_IMAP_USER / HUIS_IMAP_PASSWORD)."}
    with _lock:
        s = settings(con)
        if not con.execute("SELECT 1 FROM huis_invoice LIMIT 1").fetchone() or not s.get("agent_email"):
            return {"ok": False, "message": "First finish the set-up (settings and spreadsheet import), then e-mails are processed."}
        seen = set(json.loads(s.get("mail_seen") or "[]"))
        sender = env("HUIS_MAIL_FROM", "tshwane.gov.za")
        since = (datetime.date.today() - datetime.timedelta(days=21)).strftime("%d-%b-%Y")
        report = []
        try:
            m = _login(env("HUIS_IMAP_USER"), env("HUIS_IMAP_PASSWORD"))
        except (imaplib.IMAP4.error, OSError) as e:
            _set(con, "mail_last_result", f"login failed: {e}")
            con.commit()
            return {"ok": False, "message": f"Could not log in to the mailbox ({e}). Check the app password."}
        try:
            # "All Mail" also finds mails that were archived; deleted mails are of course gone.
            m.select(f'"{_special_folder(m, chr(92) + "All", "INBOX")}"', readonly=True)
            typ, data = m.search(None, "FROM", f'"{sender}"', "SINCE", since)
            for num in (data[0].split() if data and data[0] else []):
                typ, hdr = m.fetch(num, "(BODY.PEEK[HEADER.FIELDS (MESSAGE-ID)])")
                mid = email.message_from_bytes(hdr[0][1]).get("Message-ID", "").strip() or f"num-{num.decode()}"
                if mid in seen:
                    continue
                typ, raw = m.fetch(num, "(BODY.PEEK[])")
                msg = email.message_from_bytes(raw[0][1], policy=email.policy.default)
                for name, pdf in _pdfs(msg):
                    report.append(_handle_pdf(con, pdf))
                seen.add(mid)
        finally:
            try:
                m.logout()
            except Exception:
                pass
        _set(con, "mail_seen", json.dumps(sorted(seen)[-200:]))
        _set(con, "mail_last_check", datetime.datetime.now().strftime("%d.%m.%Y %H:%M"))
        done = [r for r in report if r]
        _set(con, "mail_last_result", "; ".join(done) if done else "nothing new")
        con.commit()
        return {"ok": True, "message": "; ".join(done) if done else "No new Tshwane invoices."}


def _handle_pdf(con, pdf):
    inv, missing, warn = check_invoice(con, pdf)
    if not inv.get("date") and missing:
        return ""                                     # not an invoice (letter, statement …)
    if con.execute("SELECT 1 FROM huis_invoice WHERE date=?", (inv["date"],)).fetchone():
        return ""                                     # already in (Tshwane sends the same invoice twice)
    pend = json.loads(settings(con).get("pending") or "null")
    if pend and pend.get("date") == inv["date"]:
        return ""
    app = env("HUIS_APP_URL")
    if missing or warn:
        name = f"pending-{inv['date']}.pdf"
        with open(os.path.join(DATA_DIR, name), "wb") as f:
            f.write(pdf)
        _set(con, "pending", json.dumps({"date": inv["date"], "file": name, "reasons": warn + [f"could not read: {', '.join(missing)}"] * bool(missing)}))
        con.commit()
        notify(f"🏠 New Tshwane invoice ({dmy(inv['date'])}) arrived, but it needs a check before the e-mail can be made:\n"
               + "\n".join("• " + w for w in (warn or [f"could not read {', '.join(missing)}"]))
               + (f"\n\nOpen: {app}#/new/pending" if app else ""))
        return f"invoice {dmy(inv['date'])} waits for a check"
    inv["upload"] = keep_upload(pdf)
    inv_id = save_invoice(con, inv)
    con.commit()
    sp = split({**inv, "opening_flat": 0, "opening_house": 0})
    drafted = ""
    if flags()["draft"]:
        try:
            make_draft(con, inv_id)
            drafted = "The draft e-mail to the agent is ready in Gmail (Drafts) with the invoice and spreadsheet attached."
        except Exception as e:
            drafted = f"⚠️ The Gmail draft could not be made ({e}). Use the app to send the e-mail."
    else:
        drafted = "Open the app to send the e-mail to the agent."
    notify(f"🏠 New Tshwane invoice ({dmy(inv['date'])}, total {rands(inv['total'] or 0)}) imported.\n"
           f"Flat: {rands(sp['flat'])} · House: {rands(sp['house'])}\n{drafted}"
           + (f"\n{app}#/email/{inv_id}" if app else ""))
    return f"invoice {dmy(inv['date'])} imported"


# ---------- Gmail draft ----------
def make_draft(con, inv_id):
    if not flags()["draft"]:
        raise ApiError(400, "Gmail drafts are not set up (HUIS_DRAFT_USER / HUIS_DRAFT_PASSWORD).")
    e = email_for(con, inv_id)
    if not e["to"]:
        raise ApiError(400, "Fill in the agent's e-mail under Settings first.")
    inv = con.execute("SELECT date, pdf FROM huis_invoice WHERE id=?", (inv_id,)).fetchone()
    msg = EmailMessage()
    msg["From"] = env("HUIS_DRAFT_USER")
    msg["To"] = e["to"]
    if e["cc"]:
        msg["Cc"] = e["cc"]
    msg["Subject"] = e["subject"]
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid()
    msg.set_content(e["body"])
    msg.add_alternative(e["html"], subtype="html")
    if inv and inv["pdf"] and os.path.exists(os.path.join(DATA_DIR, inv["pdf"])):
        with open(os.path.join(DATA_DIR, inv["pdf"]), "rb") as f:
            msg.add_attachment(f.read(), maintype="application", subtype="pdf", filename=f"Tshwane invoice {dmy(inv['date'])}.pdf")
    msg.add_attachment(build_xlsx(con), maintype="application", subtype="vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                       filename=f"Renting_House_{datetime.date.today().year}.xlsx")
    try:
        m = _login(env("HUIS_DRAFT_USER"), env("HUIS_DRAFT_PASSWORD"))
    except imaplib.IMAP4.error:
        raise ApiError(400, "Gmail login failed: check the app password.")
    try:
        folder = _special_folder(m, chr(92) + "Drafts", "[Gmail]/Drafts")
        typ, resp = m.append(f'"{folder}"', r"(\Draft)", imaplib.Time2Internaldate(time.time()), msg.as_bytes())
        if typ != "OK":
            raise ApiError(500, f"Gmail did not accept the draft: {resp}")
    finally:
        try:
            m.logout()
        except Exception:
            pass


# ---------- Telegram via Home Assistant ----------
def notify(text):
    url = env("HUIS_NOTIFY_URL")
    if not url:
        return False
    try:
        req = urllib.request.Request(url, data=json.dumps({"message": text}).encode(), headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=15).read()
        return True
    except Exception as e:
        print(f"[huis] notify failed: {e}", flush=True)
        return False


# ---------- background thread ----------
def start(get_db):
    global _started
    if _started or not flags()["watch"]:
        return
    _started = True
    minutes = max(5, int(env("HUIS_MAIL_MINUTES", "15") or 15))

    def loop():
        time.sleep(30)
        while True:
            try:
                with get_db() as con:
                    from . import ensure
                    ensure(con)
                    r = run_once(con)
                    if r.get("message") and "No new" not in r["message"]:
                        print(f"[huis] {r['message']}", flush=True)
            except Exception:
                print("[huis] e-mail check failed:\n" + traceback.format_exc(limit=3), flush=True)
            time.sleep(minutes * 60)

    threading.Thread(target=loop, name="huis-mail", daemon=True).start()
    print(f"[huis] watching e-mail every {minutes} min", flush=True)
