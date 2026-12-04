#!/usr/bin/env python3
"""One local index of everyone I know, merged across my address books, WhatsApp, LinkedIn and email.

  python3 contacts.py build                 # read every source below, merge, write the index + panel
  python3 contacts.py company "Distyl" [--domain distyl.ai] [--alias "Distyl AI"]
  python3 contacts.py person "Arjun Prakash"
  python3 contacts.py stats                 # what each source added
  python3 contacts.py mark "<Name>" "<why>" --hide   # keep someone out of every list, for good
  python3 contacts.py open                  # open the panel in the browser (a local file)

Sources (each one is skipped, with a line saying so, if it is not there):
  google    ~/Downloads/Takeout/Contacts/All Contacts/All Contacts.vcf (Google Takeout)
  vcards    every .vcf in job-search/contacts-import/ (or data/imports/) (Mac Contacts: Contacts app > select all > File > Export vCard)
  whatsapp  WhatsApp desktop's own databases on this Mac, read-only: names, numbers, and per-chat
            message counts and last date. Never message text.
  linkedin  job-recommender/data/linkedin/ (Connections.csv, messages.csv): company, title, counts
  email     every .mbox in job-search/contacts-import/ (or data/imports/) (Google Takeout > Mail). Headers only (From, To, Cc,
            Date, List-Unsubscribe); bodies are never read. My own addresses come from the
            MY_ADDRESSES environment variable (comma separated), so mail I sent counts as "me".

Everything stays on this Mac: data/ is git-ignored, the panel is one HTML file with no network
calls, and nothing here writes to Notion, Clay or any other service.
"""
import argparse, collections, datetime, email.utils, glob, html, json, mailbox, os, re, sqlite3, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
DATA = os.path.join(SKILL, "data")
IMPORTS = os.path.join(DATA, "imports")
DROP = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(SKILL))), "contacts-import")  # visible, git-ignored
INDEX = os.path.join(DATA, "contacts.json")
PANEL = os.path.join(DATA, "panel.html")
NOTES = os.path.join(DATA, "notes.json")  # my private notes on people: hide, why
LI = os.path.join(os.path.dirname(SKILL), "job-recommender", "data", "linkedin")
TAKEOUT = os.path.expanduser("~/Downloads/Takeout/Contacts/All Contacts/All Contacts.vcf")
WA = os.path.expanduser("~/Library/Group Containers/group.net.whatsapp.WhatsApp.shared")
APPLE_EPOCH = 978307200
FREE_MAIL = {"gmail.com", "googlemail.com", "yahoo.com", "hotmail.com", "outlook.com", "icloud.com",
             "me.com", "mac.com", "aol.com", "live.com", "msn.com", "protonmail.com", "proton.me",
             "comcast.net", "att.net", "verizon.net", "ymail.com", "sbcglobal.net"}
BULK = re.compile(r"(no-?reply|do-?not-?reply|notifications?|mailer-daemon|bounce|news(letter)?|"
                  r"updates?|support|billing|receipts?|info|hello|team|marketing|alerts?)@", re.I)


# ---------- normalizing ----------
def norm_name(s):
    s = re.sub(r"[^\w\s'-]", " ", s or "", flags=re.U)
    s = re.sub(r"\d+", " ", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def norm_phone(s):
    d = re.sub(r"\D", "", s or "")
    if len(d) == 11 and d.startswith("1"):
        d = d[1:]
    return d if len(d) >= 7 else ""


def norm_email(s):
    s = (s or "").strip().lower()
    return s if re.match(r"[^@\s]+@[^@\s]+\.[a-z]{2,}$", s) else ""


def day(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%Y-%m-%d") if ts else ""


# ---------- sources: each returns (records or None, how) ----------
def rec(source, **kw):
    r = {"source": source, "name": "", "emails": [], "phones": [], "company": "", "title": "",
         "linkedin": "", "me": 0, "them": 0, "last": "", "note": ""}
    r.update(kw)
    return r


def parse_vcf(path, source):
    text = open(path, encoding="utf-8", errors="replace").read()
    text = re.sub(r"\r?\n[ \t]", "", text)  # unfold folded lines
    out = []
    for card in re.findall(r"BEGIN:VCARD(.*?)END:VCARD", text, re.S):
        r = rec(source)
        for line in card.splitlines():
            if ":" not in line:
                continue
            key, val = line.split(":", 1)
            k = key.split(";")[0].split(".")[-1].upper()
            val = val.replace("\\,", ",").replace("\\;", ";").strip()
            if k == "FN":
                r["name"] = val
            elif k == "N" and not r["name"]:
                p = val.split(";")
                r["name"] = " ".join(x for x in (p[1] if len(p) > 1 else "", p[0]) if x)
            elif k == "EMAIL" and norm_email(val):
                r["emails"].append(norm_email(val))
            elif k == "TEL" and norm_phone(val):
                r["phones"].append(norm_phone(val))
            elif k == "ORG":
                r["company"] = val.split(";")[0]
            elif k == "TITLE":
                r["title"] = val
            elif k == "URL" and "linkedin.com" in val:
                r["linkedin"] = val
        if r["name"] or r["emails"] or r["phones"]:
            out.append(r)
    return out


def src_google():
    if not os.path.exists(TAKEOUT):
        return None, "no Takeout contacts at %s" % TAKEOUT
    return parse_vcf(TAKEOUT, "google"), "Takeout All Contacts.vcf"


def src_vcards():
    files = sorted(glob.glob(os.path.join(IMPORTS, "*.vcf")) + glob.glob(os.path.join(DROP, "*.vcf")))
    if not files:
        return None, "no .vcf in job-search/contacts-import/ (export from the Contacts app to add your Mac contacts)"
    out = []
    for f in files:
        out += parse_vcf(f, "contacts")
    return out, ", ".join(os.path.basename(f) for f in files)


def ro(db):
    return sqlite3.connect("file:%s?mode=ro" % os.path.join(WA, db), uri=True)


def src_whatsapp():
    if not os.path.exists(os.path.join(WA, "ContactsV2.sqlite")):
        return None, "WhatsApp desktop data not found"
    out, by_phone = [], {}
    c = ro("ContactsV2.sqlite")
    for full, given, last, phone, biz, wid in c.execute(
            "select ZFULLNAME, ZGIVENNAME, ZLASTNAME, ZPHONENUMBER, ZBUSINESSNAME, ZWHATSAPPID "
            "from ZWAADDRESSBOOKCONTACT"):
        ph = norm_phone(phone or (wid or "").split("@")[0])
        name = full or " ".join(x for x in (given, last) if x)
        if not (name or ph):
            continue
        r = rec("whatsapp", name=name or "", phones=[ph] if ph else [], company=biz or "")
        out.append(r)
        if ph:
            by_phone.setdefault(ph, r)
    c.close()
    c = ro("ChatStorage.sqlite")
    counts = collections.defaultdict(lambda: [0, 0])
    for sess, fromme, n in c.execute(
            "select ZCHATSESSION, ZISFROMME, count(*) from ZWAMESSAGE group by 1, 2"):
        counts[sess][1 if fromme else 0] += n
    for pk, jid, partner, lastdate in c.execute(
            "select Z_PK, ZCONTACTJID, ZPARTNERNAME, ZLASTMESSAGEDATE from ZWACHATSESSION "
            "where ZSESSIONTYPE = 0 and ZCONTACTJID like '%@s.whatsapp.net'"):
        ph = norm_phone((jid or "").split("@")[0])
        them, me = counts[pk]
        r = by_phone.get(ph)
        if r is None:
            r = rec("whatsapp", name=partner or "", phones=[ph] if ph else [])
            out.append(r)
        r["me"] += me
        r["them"] += them
        r["last"] = max(r["last"], day(lastdate + APPLE_EPOCH) if lastdate else "")
    c.close()
    return out, "ContactsV2 + ChatStorage, counts and dates only"


def src_linkedin():
    if not os.path.exists(os.path.join(LI, "Connections.csv")):
        return None, "no LinkedIn export in job-recommender/data/linkedin/"
    sys.path.insert(0, os.path.join(os.path.dirname(SKILL), "job-recommender", "scripts"))
    import ties  # reuses its export reader and message index
    conns, idx, _msgs, _inv = ties.load()
    out = []
    for c in conns:
        name = ties.full(c)
        e = idx.get(name.lower(), {"me": 0, "them": 0, "last": ""})
        em = norm_email(c.get("Email Address"))
        out.append(rec("linkedin", name=name, emails=[em] if em else [],
                       company=c.get("Company", ""), title=c.get("Position", ""), linkedin=c.get("URL", ""),
                       me=e["me"], them=e["them"], last=e["last"], note="LinkedIn since " + (c.get("Connected On") or "")))
    return out, "Connections.csv + messages.csv"


def my_addresses():
    return {norm_email(x) for x in os.environ.get("MY_ADDRESSES", "").split(",") if norm_email(x)}


def src_email():
    files = [f for f in sorted(glob.glob(os.path.join(IMPORTS, "*.mbox")) + glob.glob(os.path.join(DROP, "*.mbox"))) if os.path.getsize(f) > 0]
    if not files:
        return None, "no .mbox in job-search/contacts-import/ (Google Takeout > Mail, one per account)"
    me = my_addresses()
    if not me:
        return None, "set MY_ADDRESSES (your own addresses, comma separated) so sent mail can be told apart"
    people = {}
    for f in files:
        for msg in mailbox.mbox(f, create=False):
            if msg.get("List-Unsubscribe") or (msg.get("Precedence") or "").lower() in ("bulk", "list"):
                continue
            frm = email.utils.getaddresses(msg.get_all("From", []))
            tos = email.utils.getaddresses(msg.get_all("To", []) + msg.get_all("Cc", []))
            try:
                d = email.utils.parsedate_to_datetime(msg.get("Date")).strftime("%Y-%m-%d")
            except Exception:
                d = ""
            sender = norm_email(frm[0][1]) if frm else ""
            pairs, field = (tos, "me") if sender in me else (frm, "them")
            for name, addr in pairs:
                addr = norm_email(addr)
                if not addr or addr in me or BULK.search(addr):
                    continue
                name = (name or "").strip(" '\"")
                r = people.setdefault(addr, rec("email", name=name, emails=[addr]))
                if name and not r["name"]:
                    r["name"] = name
                r[field] += 1
                r["last"] = max(r["last"], d)
    out = [r for r in people.values() if r["me"] > 0]  # real correspondents: I wrote to them
    return out, "%d mailbox file(s), headers only, people I wrote to" % len(files)


# ---------- merge ----------
class DSU:
    def __init__(s, n): s.p = list(range(n))
    def f(s, x):
        while s.p[x] != x:
            s.p[x] = s.p[s.p[x]]; x = s.p[x]
        return x
    def u(s, a, b): s.p[s.f(a)] = s.f(b)


LAPSED_DAYS = 730  # a two-way thread older than this is "lapsed", whatever its size


def warmth(p):
    two_way = p["me"] > 0 and p["them"] > 0
    cutoff = (datetime.date.today() - datetime.timedelta(days=LAPSED_DAYS)).isoformat()
    if two_way and p["last"] and p["last"] < cutoff:
        return "lapsed"
    if two_way and p["me"] + p["them"] >= 20:
        return "close"
    if two_way:
        return "talked"
    if p["me"] or p["them"]:
        return "one-way"
    return "saved only"


ORDER = {"close": 0, "talked": 1, "lapsed": 2, "one-way": 3, "saved only": 4}


def merge(records):
    d = DSU(len(records))
    seen = {}
    for i, r in enumerate(records):
        keys = ["e:" + e for e in r["emails"]] + ["p:" + p for p in r["phones"]]
        n = norm_name(r["name"])
        if len(n.split()) >= 2:  # a first name alone never merges two people
            keys.append("n:" + n)
        for k in keys:
            if k in seen:
                d.u(i, seen[k])
            else:
                seen[k] = i
    groups = collections.defaultdict(list)
    for i, r in enumerate(records):
        groups[d.f(i)].append(r)
    people = []
    for rs in groups.values():
        names = sorted({r["name"] for r in rs if r["name"]}, key=lambda x: (-len(x.split()), -len(x)))
        emails = sorted({e for r in rs for e in r["emails"]})
        li = next((r for r in rs if r["source"] == "linkedin"), None)
        company = (li or {}).get("company") or next((r["company"] for r in rs if r["company"]), "")
        company_from = "linkedin" if li and li.get("company") else ("address book" if company else "")
        if not company:
            doms = [e.split("@")[1] for e in emails if e.split("@")[1] not in FREE_MAIL]
            if doms:
                company, company_from = doms[0], "email domain"
        by = collections.defaultdict(lambda: [0, 0])
        for r in rs:
            by[r["source"]][0] += r["me"]; by[r["source"]][1] += r["them"]
        p = {"name": names[0] if names else (emails[0] if emails else ""),
             "aka": names[1:4], "emails": emails,
             "phones": sorted({x for r in rs for x in r["phones"]}),
             "company": company, "company_from": company_from,
             "title": (li or {}).get("title") or next((r["title"] for r in rs if r["title"]), ""),
             "linkedin": next((r["linkedin"] for r in rs if r["linkedin"]), ""),
             "sources": sorted({r["source"] for r in rs}),
             "me": sum(r["me"] for r in rs), "them": sum(r["them"] for r in rs),
             "by_source": {k: {"me": v[0], "them": v[1]} for k, v in by.items() if v[0] or v[1]},
             "last": max((r["last"] for r in rs), default=""),
             "note": "; ".join(sorted({r["note"] for r in rs if r["note"]}))}
        p["warmth"] = warmth(p)
        people.append(p)
    people.sort(key=lambda p: (ORDER[p["warmth"]], -(p["me"] + p["them"]), p["name"].lower()))
    return people


# ---------- panel ----------
PANEL_HTML = """<!DOCTYPE html><html><head><meta charset="utf-8"><title>My contacts</title>
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<style>
body{font:14px -apple-system,system-ui,sans-serif;margin:24px;color:#1a1a1a;background:#fafafa}
h1{font-size:20px;margin:0 0 4px}.sub{color:#666;margin-bottom:8px;max-width:1100px}
.bar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;position:sticky;top:0;background:#fafafa;padding:8px 0;z-index:2}
input,select{font:inherit;padding:6px 8px;border:1px solid #ccc;border-radius:6px;background:#fff}
input[type=search]{width:340px}
table{border-collapse:collapse;width:100%;background:#fff}
th,td{text-align:left;padding:6px 8px;border-bottom:1px solid #eee;vertical-align:top}
th{background:#f0f0f0;cursor:pointer;font-weight:600}
.w-close{color:#0a6b2d;font-weight:600}.w-talked{color:#1d4ed8}.w-one-way{color:#92400e}.w-saved{color:#888}.w-lapsed{color:#6b7280}
.src{display:inline-block;font-size:11px;padding:1px 6px;border-radius:9px;background:#eef;margin:0 2px 2px 0}
.muted{color:#888;font-size:12px}a{color:#1d4ed8}
</style></head><body>
<h1>My contacts</h1>
<div class="sub">__SUMMARY__</div>
<div class="bar">
<input type="search" id="q" placeholder="Search name, company, title, email domain" autofocus>
<select id="w"><option value="">Any warmth</option><option>close</option><option>talked</option><option>lapsed</option><option>one-way</option><option>saved only</option></select>
<select id="s"><option value="">Any source</option>__SOURCES__</select>
<select id="c"><option value="">Company known or not</option><option value="has">Company known</option><option value="none">No company</option></select>
<span id="n" class="muted"></span>
</div>
<table><thead><tr><th data-k="name">Name</th><th data-k="warmth">Warmth</th><th data-k="company">Company / title</th><th data-k="total">Messages, me / them</th><th data-k="last">Last</th><th>Reach</th><th>Sources</th></tr></thead><tbody id="t"></tbody></table>
<script>
const P=__DATA__;const W={"close":0,"talked":1,"lapsed":2,"one-way":3,"saved only":4};
let key="warmth",dir=1;const $=id=>document.getElementById(id);
const esc=s=>String(s||"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
P.forEach(p=>{p.total=p.me+p.them;p._h=[p.name,...p.aka,p.company,p.title,...p.emails,p.note].join(" ").toLowerCase()});
function draw(){const q=$("q").value.toLowerCase().trim().split(/\\s+/).filter(Boolean),w=$("w").value,s=$("s").value,c=$("c").value;
let r=P.filter(p=>q.every(t=>p._h.includes(t))&&(!w||p.warmth==w)&&(!s||p.sources.includes(s))&&(!c||(c=="has")==!!p.company));
r.sort((a,b)=>{let x=key=="warmth"?(W[a.warmth]-W[b.warmth]||b.total-a.total):key=="total"?b.total-a.total:key=="last"?(b.last||"").localeCompare(a.last||""):(a[key]||"~").localeCompare(b[key]||"~");return x*dir});
$("n").textContent=r.length+" of "+P.length+(r.length>1500?" (first 1500 shown)":"");
$("t").innerHTML=r.slice(0,1500).map(p=>`<tr><td><b>${esc(p.name)}</b>${p.aka.length?`<div class="muted">${esc(p.aka.join(", "))}</div>`:""}</td>
<td class="w-${p.warmth.split(" ")[0]}">${p.warmth}</td>
<td>${esc(p.company)}${p.company_from=="email domain"?' <span class="muted">(email domain)</span>':""}<div class="muted">${esc(p.title)}</div></td>
<td>${p.me} / ${p.them}<div class="muted">${Object.entries(p.by_source).map(([k,v])=>k+" "+v.me+"/"+v.them).join(", ")}</div></td>
<td>${esc(p.last)}</td>
<td class="muted">${p.emails.map(esc).join("<br>")}${p.phones.length?(p.emails.length?"<br>":"")+p.phones.map(esc).join("<br>"):""}${p.linkedin?`<br><a href="${esc(p.linkedin)}" target="_blank" rel="noreferrer">LinkedIn</a>`:""}</td>
<td>${p.sources.map(x=>`<span class="src">${x}</span>`).join("")}</td></tr>`).join("");}
document.querySelectorAll("th[data-k]").forEach(th=>th.onclick=()=>{dir=key==th.dataset.k?-dir:1;key=th.dataset.k;draw()});
["q","w","s","c"].forEach(i=>$(i).oninput=draw);draw();
</script></body></html>"""


def write_panel(people, notes):
    srcs = sorted({s for p in people for s in p["sources"]})
    cnt = collections.Counter(p["warmth"] for p in people)
    summary = "%d people, built %s: %s. Records read: %s." % (
        len(people), datetime.date.today().isoformat(),
        ", ".join("%d %s" % (cnt[k], k) for k in ORDER),
        "; ".join("%s %s" % (k, v) for k, v in notes.items()))
    data = json.dumps(people, ensure_ascii=False).replace("</", "<\\/")
    page = (PANEL_HTML.replace("__SUMMARY__", html.escape(summary))
            .replace("__SOURCES__", "".join("<option>%s</option>" % s for s in srcs))
            .replace("__DATA__", data))
    with open(PANEL, "w", encoding="utf-8") as f:
        f.write(page)
    os.chmod(PANEL, 0o600)


# ---------- my notes on people ----------
def load_notes():
    return json.load(open(NOTES, encoding="utf-8")) if os.path.exists(NOTES) else {}


def apply_notes(people):
    notes, n = load_notes(), 0
    for p in people:
        for nm in [p["name"]] + p["aka"]:
            got = notes.get(norm_name(nm))
            if got:
                p["mynote"] = got.get("note", "")
                if got.get("hide"):
                    p["hide"] = True; n += 1
                break
    return n


def mark(args):
    notes = load_notes()
    notes[norm_name(args.name)] = {"note": args.note, "hide": bool(args.hide),
                                   "date": datetime.date.today().isoformat()}
    os.makedirs(DATA, exist_ok=True)
    with open(NOTES, "w", encoding="utf-8") as f:
        json.dump(notes, f, ensure_ascii=False, indent=1)
    os.chmod(NOTES, 0o600)
    print("noted %s%s. Rebuild to apply: contacts.py build" % (args.name, " (hidden)" if args.hide else ""))


# ---------- commands ----------
def build(_args):
    os.makedirs(IMPORTS, exist_ok=True)
    records, notes = [], {}
    for name, fn in (("google", src_google), ("contacts", src_vcards), ("whatsapp", src_whatsapp),
                     ("linkedin", src_linkedin), ("email", src_email)):
        try:
            got, how = fn()
        except Exception as e:  # one broken source must not stop the rest
            got, how = None, "failed: %s" % e
        if got is None:
            print("skip %-9s %s" % (name, how))
            notes[name] = "not loaded"
            continue
        print("read %-9s %5d records  (%s)" % (name, len(got), how))
        notes[name] = str(len(got))
        records += got
    people = merge(records)
    hidden = apply_notes(people)
    people = [p for p in people if not p.get("hide")]
    if hidden:
        print("hidden by my notes: %d (kept out of the index, the panel and every lookup)" % hidden)
    with open(INDEX, "w", encoding="utf-8") as f:
        json.dump({"built": datetime.datetime.now().isoformat(timespec="seconds"), "sources": notes,
                   "people": people}, f, ensure_ascii=False)
    os.chmod(INDEX, 0o600)
    write_panel(people, notes)
    cnt = collections.Counter(p["warmth"] for p in people)
    multi = sum(1 for p in people if len(p["sources"]) > 1)
    print("merged into %d people (%d in more than one source): %s" % (
        len(people), multi, ", ".join("%d %s" % (cnt[k], k) for k in ORDER)))
    print("index: data/contacts.json   panel: data/panel.html")


def load_index():
    if not os.path.exists(INDEX):
        sys.exit("no index yet: run  python3 contacts.py build")
    return json.load(open(INDEX, encoding="utf-8"))


def show(p):
    co = p["company"] + (" (email domain)" if p["company_from"] == "email domain" else "")
    print("- %s | %s | %s%s | me %d / them %d | last %s | %s" % (
        p["name"], p["warmth"], co or "company unknown", (", " + p["title"]) if p["title"] else "",
        p["me"], p["them"], p["last"] or "-", "+".join(p["sources"])))


def company(args):
    idx = load_index()
    words = [args.name.lower()] + [a.strip().lower() for a in (args.alias or "").split(",") if a.strip()]
    doms = [d.strip().lower() for d in (args.domain or "").split(",") if d.strip()]
    hits = []
    for p in idx["people"]:
        co = (p["company"] + " " + p["title"]).lower()
        if any(re.search(r"\b%s\b" % re.escape(w), co) for w in words) or \
           any(e.endswith("@" + d) or e.endswith("." + d) for e in p["emails"] for d in doms):
            hits.append(p)
    print("%s: %d in my contacts (index built %s)" % (args.name, len(hits), idx["built"][:10]))
    for p in hits:
        show(p)
    if not hits:
        print("Nobody. Employer is known only for LinkedIn connections, address-book cards with an"
              " organization, and work email domains; phone-only contacts have no employer on file.")


def person(args):
    idx = load_index()
    q = norm_name(args.name).split()
    def words(p):
        return norm_name(" ".join([p["name"]] + p["aka"])).split()
    hits = [p for p in idx["people"] if all(any(w.startswith(t) for w in words(p)) for t in q)]
    for p in hits:
        show(p)
    if not hits:
        print("not in my contacts")


def stats(_):
    idx = load_index()
    print("built %s" % idx["built"])
    for k, v in idx["sources"].items():
        print("  %-9s %s" % (k, v))
    print("people per source:", dict(collections.Counter(s for p in idx["people"] for s in p["sources"])))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("build")
    c = sp.add_parser("company"); c.add_argument("name"); c.add_argument("--alias"); c.add_argument("--domain")
    p = sp.add_parser("person"); p.add_argument("name")
    m = sp.add_parser("mark"); m.add_argument("name"); m.add_argument("note")
    m.add_argument("--hide", action="store_true", help="never show this person: not a job-search route")
    sp.add_parser("stats"); sp.add_parser("open")
    a = ap.parse_args()
    if a.cmd == "open":
        subprocess.run(["open", PANEL]); return
    {"build": build, "company": company, "person": person, "stats": stats, "mark": mark}[a.cmd](a)


if __name__ == "__main__":
    main()
