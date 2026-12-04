#!/usr/bin/env python3
"""Sources beyond company boards: community threads, job feeds, newsletters, launches. All public.

  python3 feeds.py check                 # which configured feeds answer right now
  python3 feeds.py hn [--all]            # Hacker News "Who is hiring": posts with a role in my function
  python3 feeds.py jobs [--all]          # job feeds (RSS), gated like everything else
  python3 feeds.py newsletters [--add]   # recent posts; job-board links inside them go onto the radar with --add
  python3 feeds.py launches [--all]      # Product Hunt launches in fields I know: companies that just shipped

Without --all, each command shows only what is new since the last time it ran.
Feeds are listed in state/feeds.json. Nothing here reads an inbox.
"""
import argparse, datetime, html, json, os, re, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, STATE, UA, http_json, load_json, save_json, classify, place, excluded

CFG = os.path.join(STATE, "feeds.json")
SEEN = os.path.join(DATA, "feeds_seen.json")
UNIVERSE = os.path.join(STATE, "universe.json")
WANT = re.compile(r"product market|\bpmm\b|marketer|head of marketing|marketing (lead|manager)|founding (gtm|market|growth)|"
                  r"head of growth|growth (lead|marketing|marketer)|go.to.market|\bgtm\b", re.I)


def text_of(s):
    s = html.unescape(re.sub(r"<p>|<br\s*/?>", "\n", s or "", flags=re.I))
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def get_raw(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=25) as r:
            return r.status, r.read()
    except Exception as e:
        return 0, str(e).encode()


def rss(url):
    """Return [dict(title, link, date, body)] for an RSS or Atom feed; [] if it cannot be read."""
    st, raw = get_raw(url)
    if st != 200: return []
    try:
        root = ET.fromstring(raw)
    except ET.ParseError:
        return []
    out = []
    for it in root.iter():
        tag = it.tag.split("}")[-1]
        if tag not in ("item", "entry"): continue
        d = {}
        for c in it:
            k = c.tag.split("}")[-1]
            if k == "link": d["link"] = (c.text or c.attrib.get("href") or "").strip() or d.get("link", "")
            elif k in ("title", "pubDate", "published", "updated", "description", "encoded", "content", "summary"):
                d[k] = c.text or ""
        out.append(dict(title=html.unescape(d.get("title", "")).strip(), link=d.get("link", ""),
                        date=d.get("pubDate") or d.get("published") or d.get("updated") or "",
                        body=d.get("encoded") or d.get("content") or d.get("description") or d.get("summary") or ""))
    return out


def new_only(kind, ids, show_all):
    seen = load_json(SEEN, {})
    old = set(seen.get(kind, []))
    seen[kind] = sorted(old | set(ids))[-5000:]
    save_json(SEEN, seen)
    return (lambda i: True) if show_all else (lambda i: i not in old)


def cmd_check(a):
    cfg = load_json(CFG, {})
    for group in ("job_feeds", "newsletters", "launches"):
        for f in cfg.get(group, []):
            items = rss(f["url"])
            print("%-12s %-40s %s" % (group, f["name"], "%d items, newest: %s" % (len(items), items[0]["title"][:60]) if items else "NOT READABLE"))
    st, d, _ = http_json("https://hn.algolia.com/api/v1/search_by_date?tags=story,author_whoishiring&hitsPerPage=3")
    hit = next((h for h in (d.get("hits", []) if isinstance(d, dict) else []) if "who is hiring" in (h.get("title") or "").lower()), None)
    print("%-12s %-40s %s" % ("community", "Hacker News: Who is hiring", hit["title"] if hit else "NOT READABLE"))
    for x in cfg.get("untested_or_failed", []): print("%-12s %s" % ("not used", x))


def cmd_hn(a):
    st, d, _ = http_json("https://hn.algolia.com/api/v1/search_by_date?tags=story,author_whoishiring&hitsPerPage=6")
    story = next((h for h in (d.get("hits", []) if isinstance(d, dict) else []) if "who is hiring" in (h.get("title") or "").lower()), None)
    if not story: sys.exit("could not find the current thread")
    sid = int(story["objectID"]); rows = []; page = 0
    while True:
        st, d, _ = http_json("https://hn.algolia.com/api/v1/search_by_date?tags=comment,story_%d&hitsPerPage=1000&page=%d" % (sid, page))
        if st != 200 or not isinstance(d, dict): break
        rows += d.get("hits", [])
        page += 1
        if page >= d.get("nbPages", 1): break
    top = [h for h in rows if h.get("parent_id") == sid]
    keep = new_only("hn", [h["objectID"] for h in top], a.all)
    out = []
    for h in top:
        t = text_of(h.get("comment_text"))
        if not WANT.search(t) or not keep(h["objectID"]): continue
        head = t.split("\n")[0][:150]
        pl = place(t[:400], "remote" if re.search(r"\bremote\b", t[:400], re.I) else "")
        if pl == "other" and not re.search(r"\bremote\b", t, re.I): continue
        roles = sorted(set(m.group(0).lower() for m in WANT.finditer(t)))
        out.append((h.get("created_at", "")[:10], pl, head, ", ".join(roles)[:60], "https://news.ycombinator.com/item?id=%s" % h["objectID"]))
    print("%s: %d company posts, %d mention a role in my function%s" % (story["title"], len(top), len(out), "" if a.all else " and are new since the last check"))
    for r in sorted(out, reverse=True): print("   %s | %s | %s | roles: %s | %s" % r)


def cmd_jobs(a):
    cfg = load_json(CFG, {}); shown = 0
    for f in cfg.get("job_feeds", []):
        items = rss(f["url"]); keep = new_only("jobs:" + f["name"], [i["link"] for i in items], a.all)
        for i in items:
            company, _, role = i["title"].partition(": ") if f.get("title_style") == "Company: Role" else ("", "", i["title"])
            role = role or company
            fn = classify(role)
            if fn not in ("sales-side", "outward", "gtm-eng") or excluded(company, role) or not keep(i["link"]): continue
            body = text_of(i["body"])
            if re.search(r"\b(emea|europe only|uk only|latam only|apac)\b", body[:600], re.I): continue
            shown += 1
            print("%s | %s | %s | %s | %s | %s" % (i["date"][:16], fn, company[:26], role[:56], f.get("place", ""), i["link"]))
    print("%d roles passed the gate%s" % (shown, "" if a.all else " and are new since the last check"))


_BOARD = re.compile(r"https?://(?:jobs\.ashbyhq\.com/([^/\"'?#<\s]+)|(?:job-boards|boards)\.(?:eu\.)?greenhouse\.io/([^/\"'?#<\s]+)|jobs\.(?:eu\.)?lever\.co/([^/\"'?#<\s]+))", re.I)


def cmd_newsletters(a):
    cfg = load_json(CFG, {}); uni = load_json(UNIVERSE, []); have = set((u["ats"], u["slug"].lower()) for u in uni); found = []
    for f in cfg.get("newsletters", []):
        items = rss(f["url"])[:8]; keep = new_only("news:" + f["name"], [i["link"] for i in items], a.all)
        print("%s (%s)" % (f["name"], f.get("why", "")))
        for i in items:
            boards = set()
            for m in _BOARD.finditer(i["body"]):
                ats, slug = ("ashby", m.group(1)) if m.group(1) else ("greenhouse", m.group(2)) if m.group(2) else ("lever", m.group(3))
                slug = urllib.parse.unquote(slug)
                if slug.lower() not in ("embed", "jobs", "api"): boards.add((ats, slug))
            hiring = bool(re.search(r"hiring|open roles?|job|careers?|who.s looking", i["title"] + " " + text_of(i["body"])[:1500], re.I))
            if keep(i["link"]) and (hiring or boards):
                print("   %s | %s | job boards linked: %d | %s" % (i["date"][:16], i["title"][:70], len(boards), i["link"]))
            for b in boards:
                if (b[0], b[1].lower()) not in have: found.append((b[0], b[1], f["name"]))
    found = sorted(set(found))
    print("company boards found in these posts that are not on the radar yet: %d" % len(found))
    for ats, slug, src in found[:40]: print("   %s/%s (from %s)" % (ats, slug, src))
    if a.add and found:
        today = datetime.date.today().isoformat()
        for ats, slug, src in found:
            uni.append(dict(company=slug, ats=ats, slug=slug, hc=None, src="newsletter: " + src, added=today))
        save_json(UNIVERSE, uni); print("added %d boards to the radar" % len(found))


def cmd_launches(a):
    cfg = load_json(CFG, {}); kw = re.compile(cfg.get("launch_keywords", "."), re.I); n = 0
    for f in cfg.get("launches", []):
        items = rss(f["url"]); keep = new_only("launch:" + f["name"], [i["link"] for i in items], a.all)
        for i in items:
            body = text_of(i["body"])[:220]
            if not kw.search(i["title"] + " " + body) or not keep(i["link"]): continue
            n += 1
            print("%s | %s | %s | %s" % (i["date"][:16], i["title"][:40], body.replace("\n", " ")[:120], i["link"]))
    print("%d launches in fields I know%s" % (n, "" if a.all else ", new since the last check"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    for n in ("hn", "jobs", "launches"):
        p = sub.add_parser(n); p.add_argument("--all", action="store_true")
    nl = sub.add_parser("newsletters"); nl.add_argument("--all", action="store_true"); nl.add_argument("--add", action="store_true")
    a = ap.parse_args()
    {"check": cmd_check, "hn": cmd_hn, "jobs": cmd_jobs, "newsletters": cmd_newsletters, "launches": cmd_launches}[a.cmd](a)
