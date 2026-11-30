#!/usr/bin/env python3
"""Who do I know at or near a company? Reads the LinkedIn export in data/linkedin/.

  python3 ties.py company "ElevenLabs" [--alias "Eleven Labs,11Labs"]
  python3 ties.py near --match "Sequoia,CRV,Y Combinator,YC "       # investors, accelerators, peers
  python3 ties.py person "Jeremy Clerc"
  python3 ties.py top [--days 90]
  python3 ties.py mark "Kendall White" "asked about a role before; not for another role ask"
  python3 ties.py mutuals "Tavus" --via "Quinn Favret (co-founder)" --names "Jeremy Clerc, Arnav Ramu"

Limits to state in every write-up: the export lists CURRENT employers only; it cannot see
mutual connections (those come from a manual look on LinkedIn, recorded with `mutuals`); and
the people Emmet is closest to text him, so they barely appear here.
Tie words: real = two or more messages each way; light = at least one each way;
one-way = only one side wrote; none = connected, never messaged.
"""
import argparse, collections, csv, datetime, io, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, load_json, save_json

LI = os.path.join(DATA, "linkedin")
NOTES = os.path.join(DATA, "people_notes.json")
ME = "emmet"


def _rows(name, header_start):
    path = os.path.join(LI, name)
    if not os.path.exists(path):
        sys.exit("missing %s (copy it from the LinkedIn export into data/linkedin/)" % path)
    raw = open(path, encoding="utf-8-sig", errors="replace").read().splitlines()
    h = next((i for i, l in enumerate(raw) if l.startswith(header_start)), 0)
    return list(csv.DictReader(io.StringIO("\n".join(raw[h:]))))


def load():
    conns = _rows("Connections.csv", "First Name")
    idx = collections.defaultdict(lambda: {"me": 0, "them": 0, "first": "", "last": "", "lastfrom": ""})
    msgs = _rows("messages.csv", "CONVERSATION ID")
    for m in msgs:
        f = (m.get("FROM") or "").strip(); t = (m.get("TO") or "").strip(); d = (m.get("DATE") or "")[:10]
        others = [x.strip() for x in t.split(",") if x.strip()] if ME in f.lower() else [f]
        for o in others:
            e = idx[o.lower()]
            e["me" if ME in f.lower() else "them"] += 1
            if not e["first"] or d < e["first"]: e["first"] = d
            if d >= e["last"]: e["last"] = d; e["lastfrom"] = "you" if ME in f.lower() else "them"
    inv = {}
    if os.path.exists(os.path.join(LI, "Invitations.csv")):
        for r in _rows("Invitations.csv", "From,"):
            d = (r.get("Direction") or "").upper()
            other = (r.get("From") if d == "INCOMING" else r.get("To")) or ""
            inv[other.strip().lower()] = "they invited you" if d == "INCOMING" else "you invited them"
    return conns, idx, msgs, inv


def full(r):
    return (r["First Name"].strip() + " " + r["Last Name"].strip()).strip()


def tie(e):
    if not e or e["me"] + e["them"] == 0: return "none"
    if e["me"] >= 2 and e["them"] >= 2: return "real"
    if e["me"] >= 1 and e["them"] >= 1: return "light"
    return "one-way (you wrote)" if e["them"] == 0 else "one-way (they wrote)"


def age(last):
    try:
        days = (datetime.date.today() - datetime.date.fromisoformat(last)).days
    except ValueError:
        return ""
    return "active" if days <= 90 else "within a year" if days <= 365 else "dormant since %s" % last[:7]


def line(r, idx, inv, notes):
    n = full(r); e = idx.get(n.lower())
    bits = ["%s | %s | %s | connected %s" % (n, (r.get("Company") or "")[:34], (r.get("Position") or "")[:42], r.get("Connected On"))]
    t = tie(e)
    bits.append("tie: " + t + (", %s, you %d / them %d, last word %s" % (age(e["last"]), e["me"], e["them"], e["lastfrom"]) if t != "none" else ""))
    if n.lower() in inv: bits.append(inv[n.lower()])
    mk = notes.get("marks", {}).get(n)
    if mk: bits.append("NOTE: " + mk)
    return "   " + " | ".join(bits)


def cmd_company(a):
    conns, idx, msgs, inv = load(); notes = load_json(NOTES, {})
    names = [a.name] + [x.strip() for x in (a.alias or "").split(",") if x.strip()]
    rx = re.compile("|".join(r"\b%s\b" % re.escape(x) for x in names), re.I)
    direct = [r for r in conns if rx.search(r.get("Company") or "")]
    print("Direct connections listing %s as their employer: %d" % (a.name, len(direct)))
    for r in direct: print(line(r, idx, inv, notes))
    seen = set(full(r).lower() for r in direct); extra = {}
    for m in msgs:
        if rx.search((m.get("CONTENT") or "") + " " + (m.get("SUBJECT") or "")):
            f = (m.get("FROM") or "").strip()
            other = (m.get("TO") or "").strip() if ME in f.lower() else f
            for o in [x.strip() for x in other.split(",") if x.strip()]:
                if o.lower() not in seen: extra[o] = max(extra.get(o, ""), (m.get("DATE") or "")[:10])
    print("People whose messages with you mention %s (not listed as working there): %d" % (a.name, len(extra)))
    by = {full(r).lower(): r for r in conns}
    for o, d in sorted(extra.items(), key=lambda kv: kv[1], reverse=True)[:8]:
        r = by.get(o.lower())
        print(line(r, idx, inv, notes) if r else "   %s | not a connection | mentioned %s" % (o, d))
    mu = notes.get("mutuals", {}).get(a.name)
    if mu:
        print("Mutual connections recorded by hand (via %s, checked %s):" % (mu.get("via"), mu.get("checked")))
        for n in mu.get("names", []):
            r = by.get(n.lower())
            print(line(r, idx, inv, notes) if r else "   %s | not in the export" % n)
    else:
        print("Mutual connections: not checked. LinkedIn > People > filter '1st' and 'Connections of' an insider, then record with `mutuals`.")


def cmd_near(a):
    conns, idx, msgs, inv = load(); notes = load_json(NOTES, {})
    terms = [x.strip() for x in a.match.split(",") if x.strip()]
    rx = re.compile("|".join(re.escape(x) for x in terms), re.I)
    hits = [r for r in conns if rx.search((r.get("Company") or "") + " || " + (r.get("Position") or ""))]
    order = {"real": 0, "light": 1}
    hits.sort(key=lambda r: order.get(tie(idx.get(full(r).lower())), 2))
    print("Connections matching %s: %d" % (terms, len(hits)))
    for r in hits[:25]: print(line(r, idx, inv, notes))


def cmd_person(a):
    conns, idx, msgs, inv = load(); notes = load_json(NOTES, {})
    hits = [r for r in conns if a.name.lower() in full(r).lower()]
    if not hits: print("not in the connections export"); return
    for r in hits: print(line(r, idx, inv, notes))


def cmd_top(a):
    conns, idx, msgs, inv = load(); notes = load_json(NOTES, {})
    cut = (datetime.date.today() - datetime.timedelta(days=a.days)).isoformat()
    live = [r for r in conns if (idx.get(full(r).lower()) or {}).get("last", "") >= cut
            and tie(idx.get(full(r).lower())) in ("real", "light")]
    live.sort(key=lambda r: idx[full(r).lower()]["last"], reverse=True)
    print("Two-way contact in the last %d days: %d" % (a.days, len(live)))
    for r in live: print(line(r, idx, inv, notes))


def cmd_mark(a):
    notes = load_json(NOTES, {}); notes.setdefault("marks", {})[a.name] = a.note
    save_json(NOTES, notes); print("noted for %s" % a.name)


def cmd_mutuals(a):
    notes = load_json(NOTES, {})
    notes.setdefault("mutuals", {})[a.company] = {"via": a.via, "checked": datetime.date.today().isoformat(),
                                                  "names": [x.strip() for x in a.names.split(",") if x.strip()]}
    save_json(NOTES, notes); print("recorded %d mutual connections for %s" % (len(notes["mutuals"][a.company]["names"]), a.company))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("company"); c.add_argument("name"); c.add_argument("--alias")
    n = sub.add_parser("near"); n.add_argument("--match", required=True)
    p = sub.add_parser("person"); p.add_argument("name")
    t = sub.add_parser("top"); t.add_argument("--days", type=int, default=90)
    m = sub.add_parser("mark"); m.add_argument("name"); m.add_argument("note")
    u = sub.add_parser("mutuals"); u.add_argument("company"); u.add_argument("--via", required=True); u.add_argument("--names", required=True)
    a = ap.parse_args()
    {"company": cmd_company, "near": cmd_near, "person": cmd_person, "top": cmd_top, "mark": cmd_mark, "mutuals": cmd_mutuals}[a.cmd](a)
