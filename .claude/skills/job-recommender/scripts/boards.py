#!/usr/bin/env python3
"""Read postings from a company's own job board (free, public): Ashby, Greenhouse, Lever.

  python3 boards.py posting <url> [--slug S]      # full text, and whether it is still open
  python3 boards.py quote   <url> "<text>" [--slug S]   # is this text verbatim in the posting?
  python3 boards.py board   <ashby|greenhouse|lever> <slug> [--fn outward,gtm-eng]
  python3 boards.py watch                          # state/watchlist.json: has a wanted role appeared?
  python3 boards.py scan    "<company name, careers page URL or board URL>"   # find the board, list what fits

For a Greenhouse link on a company's own domain (…?gh_jid=123) pass --slug with the board name.
Other systems (Dover, Workable, Gem, Workday) are not read here: use `fj.py job <id>` for the
cached text and open the link by hand to confirm it is live.
"""
import argparse, datetime, html, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import STATE, http_json, load_json, classify, place, excluded


def _strip(s):
    s = html.unescape(s or "")
    s = re.sub(r"<(br|/p|/li|/h\d|/div)\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"<li[^>]*>", "- ", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\n\s*\n+", "\n", html.unescape(s)).strip()


def fetch(url, slug=None):
    """Return dict(open, title, location, arrangement, posted, pay, text, ats) or dict(open=False, why)."""
    m = re.search(r"jobs\.ashbyhq\.com/([^/?#]+)/([0-9a-f-]{20,})", url, re.I)
    if m:
        s, jid = m.group(1), m.group(2)
        st, d, _ = http_json("https://api.ashbyhq.com/posting-api/job-board/%s?includeCompensation=true" % s)
        if st != 200 or not isinstance(d, dict):
            return dict(open=None, why="board unreachable (status %s)" % st, ats="ashby")
        for j in d.get("jobs", []):
            if jid in (j.get("jobUrl") or ""):
                return dict(open=True, ats="ashby", title=j.get("title"), location=j.get("location"),
                            arrangement=j.get("workplaceType") or "", posted=(j.get("publishedAt") or "")[:10],
                            pay=((j.get("compensation") or {}).get("compensationTierSummary") or ""),
                            text=(j.get("descriptionPlain") or "").strip(), board_size=len(d["jobs"]))
        return dict(open=False, why="not on the board any more (%d roles listed)" % len(d.get("jobs", [])), ats="ashby")
    m = re.search(r"greenhouse\.io/([^/?#]+)/jobs/(\d+)", url, re.I)
    g = re.search(r"gh_jid=(\d+)", url)
    if m or g:
        s = (m.group(1) if m else slug); jid = (m.group(2) if m else g.group(1))
        if not s:
            return dict(open=None, why="Greenhouse link on a company domain: pass --slug <board name>", ats="greenhouse")
        st, d, _ = http_json("https://boards-api.greenhouse.io/v1/boards/%s/jobs/%s" % (s, jid))
        if st == 404:
            return dict(open=False, why="Greenhouse returns 404 for this job", ats="greenhouse")
        if st != 200 or not isinstance(d, dict):
            return dict(open=None, why="board unreachable (status %s)" % st, ats="greenhouse")
        return dict(open=True, ats="greenhouse", title=d.get("title"), location=(d.get("location") or {}).get("name"),
                    arrangement="", posted=(d.get("updated_at") or "")[:10], pay="", text=_strip(d.get("content")))
    m = re.search(r"jobs\.(?:eu\.)?lever\.co/([^/?#]+)/([0-9a-f-]{20,})", url, re.I)
    if m:
        st, d, _ = http_json("https://api.lever.co/v0/postings/%s/%s" % (m.group(1), m.group(2)))
        if st == 404:
            return dict(open=False, why="Lever returns 404 for this job", ats="lever")
        if st != 200 or not isinstance(d, dict):
            return dict(open=None, why="board unreachable (status %s)" % st, ats="lever")
        parts = [d.get("descriptionPlain") or ""]
        for l in d.get("lists") or []:
            parts.append((l.get("text") or "") + "\n" + _strip(l.get("content")))
        parts.append(d.get("additionalPlain") or "")
        c = d.get("categories") or {}
        return dict(open=True, ats="lever", title=d.get("text"), location=c.get("location"),
                    arrangement=d.get("workplaceType") or "", posted="", pay="", text="\n".join(p for p in parts if p).strip())
    return dict(open=None, why="hiring system not supported here; use fj.py job <id> and check the link by hand", ats="other")


def _norm(s):
    s = (s or "").replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", " ", s).strip().lower()


def cmd_posting(a):
    p = fetch(a.url, a.slug)
    if not p.get("open"):
        print("NOT CONFIRMED OPEN: %s" % p.get("why")); sys.exit(2 if p.get("open") is False else 3)
    print("OPEN | %s | %s | %s | posted %s | %s | function: %s | place: %s" % (
        p["title"], p["location"], p["arrangement"], p["posted"], p["pay"], classify(p["title"]),
        place(p["location"], p["arrangement"])))
    print(p["text"])


def cmd_quote(a):
    p = fetch(a.url, a.slug)
    if not p.get("open"):
        print("NOT CONFIRMED OPEN: %s" % p.get("why")); sys.exit(2)
    ok = _norm(a.text) in _norm(p["text"])
    print("VERBATIM" if ok else "NOT FOUND in the posting"); sys.exit(0 if ok else 1)


def _list(ats, slug):
    if ats == "ashby":
        st, d, _ = http_json("https://api.ashbyhq.com/posting-api/job-board/%s?includeCompensation=true" % slug)
        return [dict(title=j.get("title") or "", loc=j.get("location") or "", arr=j.get("workplaceType") or "",
                     posted=(j.get("publishedAt") or "")[:10], url=j.get("jobUrl"),
                     pay=((j.get("compensation") or {}).get("compensationTierSummary") or ""))
                for j in (d.get("jobs", []) if isinstance(d, dict) else [])]
    if ats == "greenhouse":
        st, d, _ = http_json("https://boards-api.greenhouse.io/v1/boards/%s/jobs" % slug)
        return [dict(title=j.get("title") or "", loc=(j.get("location") or {}).get("name") or "", arr="",
                     posted=(j.get("updated_at") or "")[:10], url=j.get("absolute_url"), pay="")
                for j in (d.get("jobs", []) if isinstance(d, dict) else [])]
    if ats == "lever":
        st, d, _ = http_json("https://api.lever.co/v0/postings/%s?mode=json" % slug)
        return [dict(title=j.get("text") or "", loc=(j.get("categories") or {}).get("location") or "",
                     arr=j.get("workplaceType") or "", posted="", url=j.get("hostedUrl"), pay="")
                for j in (d if isinstance(d, list) else [])]
    sys.exit("unknown system: " + ats)


def cmd_board(a):
    rows = _list(a.ats, a.slug)
    if not rows:
        print("no roles found (wrong name, another hiring system, or nothing open)"); return
    today = datetime.date.today(); mix = {}; recent = 0
    for r in rows:
        r["fn"] = classify(r["title"]); mix[r["fn"]] = mix.get(r["fn"], 0) + 1
        try:
            if r["posted"] and (today - datetime.date.fromisoformat(r["posted"])).days <= 30: recent += 1
        except ValueError:
            pass
    print("%d open roles | posted in last 30 days: %d | by function: %s" % (
        len(rows), recent, ", ".join("%s %d" % kv for kv in sorted(mix.items(), key=lambda kv: -kv[1]))))
    want = set(a.fn.split(",")) if a.fn else None
    for r in rows:
        if want and r["fn"] not in want: continue
        print("%s | %s | %s %s | %s | %s | %s" % (r["fn"], r["title"][:60], place(r["loc"], r["arr"]), r["loc"][:26],
                                             r["posted"], r["pay"][:30], r["url"]))


def cmd_watch(a):
    wl = load_json(os.path.join(STATE, "watchlist.json"), [])
    if not wl:
        print("watch list is empty"); return
    for w in wl:
        rows = _list(w["ats"], w["slug"])
        rx = re.compile(w.get("want", "."), re.I)
        fns = set(w.get("functions", ["sales-side", "outward", "gtm-eng"]))
        hits = [r for r in rows if rx.search(r["title"]) and classify(r["title"]) in fns
                and not excluded(w["company"], r["title"]) and place(r["loc"], r["arr"]) != "other"]
        print("%s (%d open): %s" % (w["company"], len(rows), "nothing matching yet" if not hits else ""))
        for r in hits:
            print("   %s | %s | %s | %s | %s" % (r["title"][:60], r["loc"][:26], r["posted"], r["pay"][:28], r["url"]))


_ATS_LINK = re.compile(r"jobs\.ashbyhq\.com/([A-Za-z0-9._%\- ]+)|(?:job-boards|boards)\.(?:eu\.)?greenhouse\.io/(?:embed/job_board\?for=)?([A-Za-z0-9_\-]+)|"
                       r"jobs\.(?:eu\.)?lever\.co/([A-Za-z0-9_\-]+)|api\.ashbyhq\.com/posting-api/job-board/([A-Za-z0-9._%\- ]+)", re.I)


def resolve(target):
    """Find a company's board from a board URL, a careers page URL or a name. Returns [(ats, slug, how)]."""
    import urllib.parse, urllib.request
    found = []
    def from_text(t, how):
        for m in _ATS_LINK.finditer(t):
            if m.group(1) or m.group(4): found.append(("ashby", urllib.parse.unquote(m.group(1) or m.group(4)).strip(), how))
            elif m.group(2) and m.group(2).lower() not in ("embed", "jobs"): found.append(("greenhouse", m.group(2), how))
            elif m.group(3): found.append(("lever", m.group(3), how))
    if re.match(r"https?://", target):
        from_text(target, "from the link")
        if not found:
            try:
                req = urllib.request.Request(target, headers={"User-Agent": "Mozilla/5.0 (job-recommender)"})
                with urllib.request.urlopen(req, timeout=25) as r:
                    from_text(r.read().decode("utf-8", "replace"), "linked from that page")
            except Exception:
                pass
    else:
        base = re.sub(r"[^a-z0-9 ]", "", target.lower()).strip()
        cands = []
        for c in (base.replace(" ", ""), base.replace(" ", "-"), base.split(" ")[0], base.replace(" ", "") + "ai",
                  base.replace(" ", "") + "labs", base.replace(" ", "") + "hq", base.replace(" ", "-") + "-ai"):
            if c and c not in cands: cands.append(c)
        for c in cands:
            for ats in ("ashby", "greenhouse", "lever"):
                rows = _list(ats, c) if ats != "ashby" else _try_ashby(c)
                if rows: found.append((ats, c, "guessed from the name: check it is the right company"))
    out = []
    for f in found:
        if (f[0], f[1].lower()) not in [(o[0], o[1].lower()) for o in out]: out.append(f)
    return out


def _try_ashby(slug):
    import urllib.parse
    st, d, _ = http_json("https://api.ashbyhq.com/posting-api/job-board/%s" % urllib.parse.quote(slug))
    return d.get("jobs", []) if st == 200 and isinstance(d, dict) else []


def cmd_scan(a):
    import radar   # reuses the board fetch with full text and the hard checks
    hits = resolve(a.target)
    if not hits:
        print("No board found. Give the careers page URL, or the board link itself. Hiring systems read here: Ashby, Greenhouse, Lever.")
        sys.exit(2)
    for ats, slug, how in hits:
        ok, roles = radar.fetch_board(ats, slug)
        if not ok or not roles:
            continue
        mix = {}
        for r in roles:
            f = classify(r["title"]); mix[f] = mix.get(f, 0) + 1
        print("BOARD %s/%s (%s): %d open roles | by function: %s" % (ats, slug, how, len(roles),
              ", ".join("%s %d" % kv for kv in sorted(mix.items(), key=lambda kv: -kv[1]))))
        want = set((a.fn or "outward,gtm-eng").split(","))
        rows = []
        for r in roles:
            fn = classify(r["title"]); pl = place(r["loc"], r["arr"])
            if fn not in want: continue
            why = excluded(slug, r["title"]) or excluded(a.target, r["title"])
            notes, skip = radar.checks(r)
            rows.append((0 if (not why and not skip and pl != "other") else 1, pl, r, notes, skip, why, fn))
        rows.sort(key=lambda x: (x[0], {"LA": 0, "Remote": 1, "SF": 2, "NY": 3, "other": 4}[x[1]]))
        if not rows: print("   nothing in these functions: %s" % ", ".join(sorted(want)))
        for flag, pl, r, notes, skip, why, fn in rows:
            status = "ALREADY TRIED: %s" % why if why else "outside your places" if pl in ("other", "NY") else ("wall: " + skip) if skip else "read this"
            print("   %-22s | %s | %s | %s %s | posted %s | %s | %s" % (status[:22], fn, r["title"][:54], pl, r["loc"][:20],
                  (r["pub"] or "")[:10], "; ".join(notes) or "no years stated", r["url"]))
        return
    print("A board was named but returned no roles.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("posting"); p.add_argument("url"); p.add_argument("--slug")
    q = sub.add_parser("quote"); q.add_argument("url"); q.add_argument("text"); q.add_argument("--slug")
    b = sub.add_parser("board"); b.add_argument("ats"); b.add_argument("slug"); b.add_argument("--fn")
    sub.add_parser("watch")
    sc = sub.add_parser("scan"); sc.add_argument("target"); sc.add_argument("--fn", help="functions to show, default outward,gtm-eng")
    a = ap.parse_args()
    {"posting": cmd_posting, "quote": cmd_quote, "board": cmd_board, "watch": cmd_watch, "scan": cmd_scan}[a.cmd](a)
