"""Command-line admin tool, run inside the container as:  oefenen-admin <command>

  oefenen-admin list                 show all accounts
  oefenen-admin reset <username>     give the account a new temporary password (must be changed at login)
  oefenen-admin role <username> <student|teacher|admin>
  oefenen-admin email <username> <address>   link a Google address (several: a@x.nl,b@gmail.com; "-" removes)
  oefenen-admin email-add <username> <address>   add one more Google address to an account
  oefenen-admin delete <username>            delete the account and all its scores
  oefenen-admin add <username> "<name>" <student|teacher|admin> <google-address> [en|nl]
                                             new account that logs in with Google (no password needed)
  oefenen-admin google-only <username>       retire the (temporary) password: log in with Google only
"""
import hashlib
import os
import secrets
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sso  # noqa: E402

DB = os.path.join(os.environ.get("DATA_DIR", "/var/lib/oefenen"), "oefenen.db")
WORDS = ["Sun", "Cat", "Apple", "Cheese", "Moon", "Bike", "Beach", "Book", "Tree", "Train", "Cloud", "Star", "Boat", "Tulip", "Mango"]


def temp_password():
    a, b = secrets.SystemRandom().sample(WORDS, 2)
    return f"{a}-{b}{secrets.randbelow(90) + 10}{secrets.choice('!?#@')}"


def main(args):
    con = sqlite3.connect(DB, timeout=10)
    if not args or args[0] == "list":
        cols = {r[1] for r in con.execute("PRAGMA table_info(users)")}
        email = "email" if "email" in cols else "''"
        rows = con.execute(f"SELECT id, username, name, role, must_change, {email} FROM users ORDER BY id").fetchall()
        print("%-4s %-16s %-20s %-8s %-6s %s" % ("id", "username", "name", "role", "newpw", "google e-mail"))
        for r in rows:
            print("%-4s %-16s %-20s %-8s %-6s %s" % (r[0], r[1], r[2], r[3], "yes" if r[4] else "-", r[5] or "-"))
        return
    if args[0] == "reset" and len(args) == 2:
        user = args[1].strip().lower()
        if not con.execute("SELECT 1 FROM users WHERE username=?", (user,)).fetchone():
            sys.exit(f"No account '{user}'. Run 'oefenen-admin list' to see all usernames.")
        pw, salt = temp_password(), secrets.token_hex(16)
        h = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt.encode(), 200_000).hex()
        with con:
            con.execute("UPDATE users SET pw_hash=?, salt=?, must_change=1 WHERE username=?", (h, salt, user))
            con.execute("DELETE FROM sessions WHERE user_id=(SELECT id FROM users WHERE username=?)", (user,))
        print(f"Temporary password for {user}:  {pw}")
        print("Log in with it; you will then be asked to choose your own password.")
        return
    if args[0] == "role" and len(args) == 3 and args[2] in ("student", "teacher", "admin"):
        with con:
            n = con.execute("UPDATE users SET role=? WHERE username=?", (args[2], args[1].lower())).rowcount
        print("Done" if n else f"No account '{args[1]}'")
        return
    if args[0] in ("email", "email-add") and len(args) == 3:
        user = args[1].lower()
        new = [] if args[2].strip() == "-" else sso.addresses(args[2])
        if args[0] == "email-add":
            cur = con.execute("SELECT email FROM users WHERE username=?", (user,)).fetchone()
            if not cur:
                sys.exit(f"No account '{user}'")
            new = sso.addresses(cur[0]) + new
        for a in new:
            if "@" not in a or "." not in a.split("@")[-1]:
                sys.exit(f"'{a}' is not a valid e-mail address")
            for (other,) in con.execute("SELECT email FROM users WHERE email IS NOT NULL AND username<>?", (user,)):
                if sso.matches(other, a):
                    sys.exit(f"{a} is already linked to another account")
        addr = ", ".join(dict.fromkeys(new)) or None
        with con:
            n = con.execute("UPDATE users SET email=? WHERE username=?", (addr, user)).rowcount
        print(f"{user} -> {addr or '(no e-mail)'}" if n else f"No account '{user}'")
        return
    if args[0] == "delete" and len(args) == 2:
        user = args[1].lower()
        u = con.execute("SELECT id, name, role FROM users WHERE username=?", (user,)).fetchone()
        if not u:
            sys.exit(f"No account '{user}'")
        if u[2] == "admin" and con.execute("SELECT COUNT(*) FROM users WHERE role='admin'").fetchone()[0] <= 1:
            sys.exit("This is the only administrator; make someone else administrator first.")
        n = con.execute("SELECT COUNT(*) FROM answers WHERE user_id=?", (u[0],)).fetchone()[0]
        with con:
            for t in ("sessions", "progress", "answers", "module_users"):
                con.execute(f"DELETE FROM {t} WHERE user_id=?", (u[0],))
            con.execute("DELETE FROM users WHERE id=?", (u[0],))
        print(f"Deleted {user} ({u[1]}) and {n} answers")
        return
    if args[0] == "add" and len(args) in (5, 6) and args[3] in ("student", "teacher", "admin"):
        user, name, role, addr = args[1].strip().lower(), args[2].strip(), args[3], args[4].strip().lower()
        lang = args[5] if len(args) == 6 and args[5] in ("en", "nl") else "en"
        if not user.replace(".", "").replace("_", "").replace("-", "").isalnum() or not 2 <= len(user) <= 30:
            sys.exit("Username: 2-30 characters, only letters, digits, . _ -")
        if "@" not in addr:
            sys.exit(f"'{addr}' is not a valid e-mail address")
        if con.execute("SELECT 1 FROM users WHERE username=?", (user,)).fetchone():
            sys.exit(f"Account '{user}' already exists")
        if any(sso.matches(o, addr) for (o,) in con.execute("SELECT email FROM users WHERE email IS NOT NULL")):
            sys.exit(f"{addr} is already linked to another account")
        salt = secrets.token_hex(16)
        h = hashlib.pbkdf2_hmac("sha256", secrets.token_urlsafe(24).encode(), salt.encode(), 200_000).hex()
        with con:
            con.execute("INSERT INTO users(username,name,role,pw_hash,salt,created,must_change,lang,email) "
                        "VALUES(?,?,?,?,?,strftime('%s','now'),0,?,?)", (user, name or user, role, h, salt, lang, addr))
        print(f"Created {user} ({name}, {role}, {lang}) - logs in with Google as {addr}")
        print("Make sure this address is also in the Cloudflare Access policy.")
        return
    if args[0] == "google-only" and len(args) == 2:
        user = args[1].lower()
        u = con.execute("SELECT email FROM users WHERE username=?", (user,)).fetchone()
        if not u:
            sys.exit(f"No account '{user}'")
        if not u[0]:
            sys.exit(f"{user} has no Google address yet. First: oefenen-admin email {user} <address>")
        salt = secrets.token_hex(16)
        h = hashlib.pbkdf2_hmac("sha256", secrets.token_urlsafe(24).encode(), salt.encode(), 200_000).hex()
        with con:
            con.execute("UPDATE users SET pw_hash=?, salt=?, must_change=0 WHERE username=?", (h, salt, user))
            con.execute("DELETE FROM sessions WHERE user_id=(SELECT id FROM users WHERE username=?) AND via<>'sso'", (user,))
        print(f"{user} now logs in with Google only ({u[0]}). 'oefenen-admin reset {user}' gives a password again.")
        return
    print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
