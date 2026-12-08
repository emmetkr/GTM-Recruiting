#!/usr/bin/env python3
"""Texts (iMessage and SMS) from job-search contacts only. Read-only, local only.

  python3 texts.py check                 # can this process read Messages and Contacts? (Full Disk Access)
  python3 texts.py sweep [--days 14]     # new texts from Notion contacts on open deals, since Last touch
  python3 texts.py person "Oliver Brady" [--days 30]

How a thread is chosen (never by content): every Notion contact that is not Pass, minus the
personal list below, is looked up by name in the Mac Contacts database and the contacts index to
get phone numbers and emails, plus the contact's Email in Notion. Only messages whose handle is one
of those numbers or emails are queried. A name that matches two different address-book cards with
different companies is skipped and listed, never guessed. Other threads are never read.

Needs Full Disk Access for the app running this (VS Code), and a restart after granting it.
Sends nothing, writes nothing: the crm-sync skill decides what goes to Notion.
"""
import argparse, datetime, glob, json, os, re, sqlite3, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "notion-crm", "scripts"))
CHAT = os.path.expanduser("~/Library/Messages/chat.db")
AB = os.path.expanduser("~/Library/Application Support/AddressBook")
INDEX = os.path.join(ROOT, ".claude", "skills", "warm-connections", "data", "contacts.json")
APPLE_EPOCH = 978307200
# Personal people: never looked up, even if they appear in Notion (memory: personal-calls).
PERSONAL = {"kat", "katherine moore", "katherine s moore"}


def norm_name(s):
    s = re.sub(r"[^\w\s'-]", " ", s or "", flags=re.U)
    return re.sub(r"\s+", " ", re.sub(r"\d+", " ", s)).strip().lower()


def norm_phone(s):
    d = re.sub(r"\D", "", s or "")
    if len(d) == 11 and d.startswith("1"):
        d = d[1:]
    return d if len(d) >= 7 else ""


def ro(path):
    return sqlite3.connect("file:%s?mode=ro" % path, uri=True)


def check():
    ok = True
    for label, path in [("Messages", CHAT)] + [("Contacts", p) for p in address_books()[:1]]:
        try:
            ro(path).execute("select 1 from sqlite_master limit 1").fetchone()
            print("%s: readable" % label)
        except sqlite3.Error as e:
            ok = False
            print("%s: NOT readable (%s). Grant Full Disk Access to VS Code, then quit and reopen it." % (label, e))
    if not address_books():
        print("Contacts: no AddressBook database found; only the contacts index and Notion emails will be used.")
    return ok


def address_books():
    return sorted(glob.glob(os.path.join(AB, "Sources", "*", "AddressBook-v22.abcddb"))) + \
        glob.glob(os.path.join(AB, "AddressBook-v22.abcddb"))


def ab_cards():
    """name -> list of (company, phones, emails) from every Mac Contacts source."""
    out = {}
    for db in address_books():
        try:
            c = ro(db)
            recs = {pk: (f or "", l or "", o or "") for pk, f, l, o in c.execute(
                "select Z_PK, ZFIRSTNAME, ZLASTNAME, ZORGANIZATION from ZABCDRECORD")}
            ph, em = {}, {}
            for owner, num in c.execute("select ZOWNER, ZFULLNUMBER from ZABCDPHONENUMBER"):
                if norm_phone(num):
                    ph.setdefault(owner, set()).add(norm_phone(num))
            for owner, addr in c.execute("select ZOWNER, ZADDRESS from ZABCDEMAILADDRESS"):
                if addr:
                    em.setdefault(owner, set()).add(addr.strip().lower())
        except sqlite3.Error:
            continue
        for pk, (f, l, o) in recs.items():
            n = norm_name("%s %s" % (f, l))
            if n and (pk in ph or pk in em):
                out.setdefault(n, []).append((o, ph.get(pk, set()), em.get(pk, set())))
    return out


def index_cards():
    try:
        people = json.load(open(INDEX))["people"]
    except (OSError, ValueError, KeyError):
        return {}
    out = {}
    for p in people:
        n = norm_name(p.get("name"))
        if n:
            out.setdefault(n, []).append((p.get("company") or "", {norm_phone(x) for x in p.get("phones", []) if norm_phone(x)},
                                          {e.lower() for e in p.get("emails", [])}))
    return out


def handles_for(name, company, email, ab, idx):
    """Return (phones, emails, note). Ambiguous names are skipped, not guessed."""
    n = norm_name(name)
    cards = ab.get(n, []) + idx.get(n, [])
    phones, emails = set(), set()
    if email:
        emails.add(email.lower())
    if cards:
        comp = (company or "").lower()
        with_phone = [c for c in cards if c[1]]
        distinct = {frozenset(c[1]) for c in with_phone}
        if len(distinct) > 1:
            same = [c for c in with_phone if comp and comp in (c[0] or "").lower()]
            if not same:
                return phones, emails, "ambiguous: %d cards named %s with different numbers; skipped" % (len(distinct), name)
            with_phone = same
        for c in with_phone:
            phones |= c[1]
        for c in cards:
            emails |= c[2]
    return phones, emails, "" if (phones or emails) else "no phone or email on file"


def apple_ts(d):
    if d is None:
        return None
    s = d / 1e9 if d > 1e12 else d
    return datetime.datetime.fromtimestamp(s + APPLE_EPOCH)


def body(text, blob):
    if text:
        return text
    if not blob or b"NSString" not in blob:
        return ""
    b = blob.split(b"NSString", 1)[1][5:]
    if not b:
        return ""
    if b[0] == 0x81:
        n, s = int.from_bytes(b[1:3], "little"), b[3:]
    else:
        n, s = b[0], b[1:]
    return s[:n].decode("utf-8", "replace")


def messages(handle_ids, since):
    c = ro(CHAT)
    rows = []
    hs = {}
    for rowid, hid in c.execute("select ROWID, id from handle"):
        key = hid.lower() if "@" in hid else norm_phone(hid)
        if key in handle_ids:
            hs[rowid] = hid
    if not hs:
        return rows
    q = "select handle_id, is_from_me, date, text, attributedBody from message where handle_id in (%s) order by date" % \
        ",".join("?" * len(hs))
    for hid, me, d, text, blob in c.execute(q, list(hs)):
        t = apple_ts(d)
        if t and t.date() >= since:
            rows.append({"when": t.strftime("%Y-%m-%d %H:%M"), "from": "me" if me else hs[hid],
                         "text": body(text, blob).strip()})
    return rows


def notion_people(only=None):
    import notion
    out = []
    for r in notion.query_all(notion.db_id("contacts")):
        name = r.get("Name") or ""
        if r.get("Status") == "Pass" or norm_name(name) in PERSONAL:
            continue
        if only and norm_name(name) != norm_name(only):
            continue
        out.append(r)
    return out


def sweep(days, only=None):
    if not check():
        sys.exit(1)
    ab, idx = ab_cards(), index_cards()
    today = datetime.date.today()
    found = 0
    for r in notion_people(only):
        phones, emails, note = handles_for(r.get("Name"), r.get("Company"), r.get("Email"), ab, idx)
        if note and not (phones or emails):
            if only or r.get("Status") in ("Reached out", "Replied", "Meeting set"):
                print("- %s (%s): %s" % (r.get("Name"), r.get("Company"), note))
            continue
        since = today - datetime.timedelta(days=days)
        lt = (r.get("Last touch") or "")[:10]
        if lt and not only:
            since = max(since, datetime.date.fromisoformat(lt))
        msgs = messages(phones | emails, since)
        if msgs:
            found += 1
            print("## %s (%s), Notion status %s, since %s" % (r.get("Name"), r.get("Company"), r.get("Status"), since))
            for m in msgs:
                print("  %s  %s: %s" % (m["when"], m["from"], m["text"][:500]))
    print("%d contact(s) with texts in the window." % found)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    s = sub.add_parser("sweep"); s.add_argument("--days", type=int, default=14)
    p = sub.add_parser("person"); p.add_argument("name"); p.add_argument("--days", type=int, default=30)
    a = ap.parse_args()
    if a.cmd == "check":
        sys.exit(0 if check() else 1)
    if a.cmd == "sweep":
        sweep(a.days)
    else:
        sweep(a.days, only=a.name)


if __name__ == "__main__":
    main()
