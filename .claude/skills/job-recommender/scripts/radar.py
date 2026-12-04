#!/usr/bin/env python3
"""Radar: be first. Polls company job boards directly and reports roles the moment they appear.

Why this beats LinkedIn's clock: a company's own board shows a role the minute it is published.
LinkedIn reads those boards on a cycle of hours and sends no alert for free listings.

  python3 radar.py seed                      # build the list of boards from the cache and the seed file
  python3 radar.py add <ashby|greenhouse|lever> <slug> "<Company>"
  python3 radar.py poll [--notify]           # fetch every board, find what is new, write recommendations/radar.md
  python3 radar.py fresh [--days 7]          # new roles that passed the gate
  python3 radar.py signals                   # companies about to hire in my function, before a role is posted
  python3 radar.py status

A role is "fresh" when it was not on the board at the last poll and was published within 7 days.
Fresh roles are gated (function, place, already tried) and checked for hard misses; nothing is
scored on wording. Judging and the route are still done by SCORING.md.
"""
import argparse, concurrent.futures as cf, datetime, os, re, subprocess, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, STATE, PROJECT, http_json, load_json, save_json, read_jsonl, append_jsonl, classify, place, excluded
from boards import _strip

UNIVERSE = os.path.join(STATE, "universe.json")
SNAP = os.path.join(DATA, "snapshots.json")
SIGNALS = os.path.join(DATA, "signals.json")
FRESH = os.path.join(STATE, "fresh.jsonl")
LOG = os.path.join(DATA, "radar_log.jsonl")
UTC = datetime.timezone.utc


def now():
    return datetime.datetime.now(UTC)


def parse_time(s):
    if not s:
        return None
    try:
        if isinstance(s, (int, float)):
            return datetime.datetime.fromtimestamp(s / 1000.0, UTC)
        d = datetime.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=UTC)
    except (ValueError, OSError):
        return None


def fetch_board(ats, slug):
    """Return (ok, [role]) with role = dict(url, title, loc, arr, pub, text, pay)."""
    q = urllib.parse.quote(slug)
    if ats == "ashby":
        st, d, _ = http_json("https://api.ashbyhq.com/posting-api/job-board/%s?includeCompensation=true" % q, timeout=25)
        if st != 200 or not isinstance(d, dict): return False, []
        return True, [dict(url=j.get("jobUrl"), title=j.get("title") or "", loc=j.get("location") or "",
                           arr=j.get("workplaceType") or "", pub=j.get("publishedAt") or "",
                           text=j.get("descriptionPlain") or "",
                           pay=((j.get("compensation") or {}).get("compensationTierSummary") or ""))
                      for j in d.get("jobs", []) if j.get("isListed", True)]
    if ats == "greenhouse":
        st, d, _ = http_json("https://boards-api.greenhouse.io/v1/boards/%s/jobs?content=true" % q, timeout=30)
        if st != 200 or not isinstance(d, dict): return False, []
        return True, [dict(url=j.get("absolute_url"), title=j.get("title") or "", loc=(j.get("location") or {}).get("name") or "",
                           arr="", pub=j.get("first_published") or j.get("updated_at") or "", text=_strip(j.get("content")), pay="")
                      for j in d.get("jobs", [])]
    if ats == "lever":
        st, d, _ = http_json("https://api.lever.co/v0/postings/%s?mode=json" % q, timeout=25)
        if st != 200 or not isinstance(d, list): return False, []
        out = []
        for j in d:
            parts = [j.get("descriptionPlain") or ""] + [(l.get("text") or "") + "\n" + _strip(l.get("content")) for l in (j.get("lists") or [])]
            t = parse_time(j.get("createdAt"))
            out.append(dict(url=j.get("hostedUrl"), title=j.get("text") or "", loc=(j.get("categories") or {}).get("location") or "",
                            arr=j.get("workplaceType") or "", pub=t.isoformat() if t else "", text="\n".join(parts), pay=""))
        return True, out
    return False, []


# ---------------------------------------------------------------- hard checks on a posting (never a score)
_YEARS = re.compile(r"(\d{1,2})\s*\+?\s*(?:-\s*\d{1,2}\s*)?(?:or more\s+)?years", re.I)
_DEV = re.compile(r"developer (audience|marketing|relations|community|experience)|devrel|developer-first|api-first|"
                  r"for developers|technical buyers?|engineering leaders", re.I)
_QUOTA = re.compile(r"\bquota\b|commission|\bote\b|on.target earnings|close deals|closing deals", re.I)
_LEAD = re.compile(r"^(head|vp|vice president|director|chief)\b|\b(head of|vp of|director of)\b", re.I)


def checks(role):
    t = role.get("text") or ""
    ys = sorted(int(x) for x in _YEARS.findall(t) if 0 < int(x) < 16)
    notes = []
    if ys:
        notes.append("asks %d+ years" % ys[0] if len(set(ys)) == 1 else "years mentioned: %s" % ", ".join(str(y) for y in sorted(set(ys))))
    if len(_DEV.findall(t)) >= 2: notes.append("developer audience")
    if len(_QUOTA.findall(t)) >= 2: notes.append("carries a quota")
    # An enterprise "Sales Director" is an individual seller, not a manager (2026-12-03).
    if _LEAD.search(role.get("title") or "") and classify(role.get("title")) != "sales-side": notes.append("leadership title")
    skip = None   # years never hide a role (2026-12-03): judge the work, not the years line
    return notes, skip


_LEADER_ROLE = re.compile(r"(head of|vp,? (of )?|vice president,? (of )?|director,? (of )?|chief )\s*(product )?(marketing|growth)(?! op)|"
                          r"chief marketing|\bcmo\b|founding (product )?market", re.I)


def company_signals(company, roles):
    fn = {}
    for r in roles:
        f = classify(r["title"]); fn[f] = fn.get(f, 0) + 1
    week = sum(1 for r in roles if (parse_time(r["pub"]) and (now() - parse_time(r["pub"])).days <= 7))
    leaders = [r["title"] for r in roles if _LEADER_ROLE.search(r["title"])]
    s = []
    if leaders: s.append("team forming: %s open" % leaders[0][:40])
    if fn.get("sales", 0) >= 3 and fn.get("outward", 0) == 0 and len(roles) >= 8:
        s.append("selling without marketing: %d sales roles, no marketing role" % fn["sales"])
    if week >= 5 and len(roles) <= 60 and week * 4 >= len(roles):   # a real surge for its size, not a big company's normal week
        s.append("hiring surge: %d of %d roles posted in 7 days" % (week, len(roles)))
    return dict(company=company, open=len(roles), week=week, by_function=fn, signals=s)


def cmd_seed(a):
    uni = {(u["ats"], u["slug"].lower()): u for u in load_json(UNIVERSE, [])}
    def put(ats, slug, company, hc=None, src=""):
        k = (ats, slug.lower())
        if k not in uni:
            uni[k] = dict(company=company, ats=ats, slug=slug, hc=hc, src=src, added=datetime.date.today().isoformat())
    for ats, slugs in load_json(os.path.join(STATE, "universe_seed.json"), {}).items():
        for s in slugs: put(ats, s, s, None, "seed list")
    for j in load_json(os.path.join(DATA, "jobs.json"), {}).values():
        u = j.get("url") or ""; org = j.get("organization") or ""; hc = j.get("org_linkedin_headcount")
        m = re.search(r"jobs\.ashbyhq\.com/([^/?#]+)/", u)
        if m: put("ashby", urllib.parse.unquote(m.group(1)), org, hc, "aggregator"); continue
        m = re.search(r"greenhouse\.io/([^/?#]+)/jobs/", u)
        if m: put("greenhouse", m.group(1), org, hc, "aggregator"); continue
        m = re.search(r"jobs\.(?:eu\.)?lever\.co/([^/?#]+)/", u)
        if m: put("lever", m.group(1), org, hc, "aggregator")
    save_json(UNIVERSE, sorted(uni.values(), key=lambda u: (u["ats"], u["slug"].lower())))
    print("boards on the radar: %d" % len(uni))


def cmd_add(a):
    uni = load_json(UNIVERSE, [])
    if any(u["ats"] == a.ats and u["slug"].lower() == a.slug.lower() for u in uni):
        print("already on the radar"); return
    ok, roles = fetch_board(a.ats, a.slug)
    if not ok:
        sys.exit("that board did not answer; check the system and name")
    uni.append(dict(company=a.company, ats=a.ats, slug=a.slug, hc=None, src="added by hand", added=datetime.date.today().isoformat()))
    save_json(UNIVERSE, uni); print("added %s (%d roles open). It is baselined at the next poll." % (a.company, len(roles)))


def cmd_poll(a):
    uni = load_json(UNIVERSE, [])
    if not uni: sys.exit("run `radar.py seed` first")
    snap = load_json(SNAP, {})
    t0 = now(); stamp = t0.isoformat(timespec="seconds")
    def one(u):
        ok, roles = fetch_board(u["ats"], u["slug"])
        return u, ok, roles
    with cf.ThreadPoolExecutor(16) as ex:
        results = list(ex.map(one, uni))
    fresh, failed, total_new, sig = [], [], 0, []
    for u, ok, roles in results:
        key = "%s/%s" % (u["ats"], u["slug"])
        if not ok:
            failed.append(key); continue
        prev = snap.get(key); baseline = prev is None
        seen = (prev or {}).get("urls", {})
        cur = {}
        for r in roles:
            if not r["url"]: continue
            old = seen.get(r["url"])
            cur[r["url"]] = dict(t=r["title"], first=(old or {}).get("first", stamp), pub=r["pub"])
            if old: continue
            pub = parse_time(r["pub"]); age_h = (t0 - pub).total_seconds() / 3600.0 if pub else None
            # new to us: fresh if recently published; at a first look (baseline) only if published in the last 72 hours
            if age_h is None and baseline: continue
            if age_h is not None and age_h > (72 if baseline else 24 * 7): continue
            total_new += 1
            fn = classify(r["title"]); pl = place(r["loc"], r["arr"])
            if fn not in ("sales-side", "outward", "gtm-eng") or pl in ("other", "NY") or excluded(u["company"], r["title"]): continue
            notes, skip = checks(r)
            fresh.append(dict(detected=stamp, company=u["company"], title=r["title"], url=r["url"], fn=fn, place=pl, loc=r["loc"],
                              arr=r["arr"], pay=r["pay"], published=r["pub"], age_hours=round(age_h, 1) if age_h is not None else None,
                              notes=notes, verdict=("skip: " + skip) if skip else "judge now"))
        snap[key] = dict(urls=cur, last_ok=stamp)
        sig.append(company_signals(u["company"], roles))
    save_json(SNAP, snap); save_json(SIGNALS, dict(at=stamp, companies=sig))
    known = set(f["url"] for f in read_jsonl(FRESH))
    added = [f for f in fresh if f["url"] not in known]
    for f in added: append_jsonl(FRESH, f)
    append_jsonl(LOG, dict(at=stamp, boards=len(uni), failed=len(failed), new_roles=total_new, passed_gate=len(added),
                           seconds=round((now() - t0).total_seconds(), 1)))
    write_report()
    judge = [f for f in added if f["verdict"] == "judge now"]
    print("%s | boards %d (failed %d) | new roles %d | passed the gate %d | to judge now %d | %.0fs" % (
        stamp, len(uni), len(failed), total_new, len(added), len(judge), (now() - t0).total_seconds()))
    for f in added:
        print("   %s | %s | %s | %s | published %sh ago | %s | %s" % (f["verdict"], f["company"], f["title"][:54], f["place"],
              f["age_hours"], "; ".join(f["notes"]), f["url"]))
    if a.notify and judge:
        msg = "; ".join("%s: %s" % (f["company"], f["title"][:40]) for f in judge[:3])
        try:
            subprocess.run(["osascript", "-e", 'display notification "%s" with title "Job radar: %d new role%s to judge"' % (
                msg.replace('"', "'"), len(judge), "" if len(judge) == 1 else "s")], timeout=10, check=False)
        except Exception:
            pass


def write_report():
    rows = read_jsonl(FRESH)
    cut = (now() - datetime.timedelta(days=7)).isoformat()
    rows = [r for r in rows if r["detected"] >= cut]
    rows.sort(key=lambda r: r["detected"], reverse=True)
    sg = load_json(SIGNALS, {"companies": []})
    out = ["# Radar", "", "Written by `radar.py poll` at %s (UTC). Roles new on company boards in the last 7 days that" % now().isoformat(timespec="minutes"),
           "passed the gate. Not yet judged: run the job recommender on the ones marked \"judge now\".", ""]
    if not rows: out.append("Nothing new has passed the gate in the last 7 days.")
    for r in rows:
        out += ["- **%s, %s** (%s, %s). %s" % (r["company"], r["title"], r["place"], r["fn"], r["verdict"]),
                "  Published %s hours before it was detected at %s. %s" % (r["age_hours"], r["detected"], ("Notes: " + "; ".join(r["notes"])) if r["notes"] else ""),
                "  %s" % r["url"]]
    hot = [c for c in sg.get("companies", []) if c["signals"]]
    out += ["", "## Companies likely to hire in my function soon", ""]
    if not hot: out.append("None flagged.")
    for c in sorted(hot, key=lambda c: -len(c["signals"])):
        out.append("- **%s** (%d open, %d this week): %s" % (c["company"], c["open"], c["week"], "; ".join(c["signals"])))
    path = os.path.join(PROJECT, "recommendations", "radar.md")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")


def cmd_fresh(a):
    cut = (now() - datetime.timedelta(days=a.days)).isoformat()
    rows = [r for r in read_jsonl(FRESH) if r["detected"] >= cut]
    for r in sorted(rows, key=lambda r: r["detected"], reverse=True):
        print("%s | %s | %s | %s | %s | published %sh before detection | %s | %s" % (r["detected"][:16], r["verdict"], r["company"],
              r["title"][:54], r["place"], r["age_hours"], "; ".join(r["notes"]), r["url"]))
    print("%d fresh roles in the last %d days" % (len(rows), a.days))


def cmd_signals(a):
    sg = load_json(SIGNALS, {"companies": []})
    hot = [c for c in sg.get("companies", []) if c["signals"]]
    for c in sorted(hot, key=lambda c: (-len(c["signals"]), -c["week"])):
        print("%s | %d open, %d this week | %s" % (c["company"], c["open"], c["week"], "; ".join(c["signals"])))
    print("%d companies flagged of %d (as of %s)" % (len(hot), len(sg.get("companies", [])), sg.get("at")))


def cmd_status(a):
    uni = load_json(UNIVERSE, []); log = read_jsonl(LOG)
    print("boards on the radar: %d | polls so far: %d" % (len(uni), len(log)))
    for l in log[-5:]:
        print("   %s | failed %d | new %d | passed the gate %d | %ss" % (l["at"], l["failed"], l["new_roles"], l["passed_gate"], l["seconds"]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("seed")
    ad = sub.add_parser("add"); ad.add_argument("ats"); ad.add_argument("slug"); ad.add_argument("company")
    po = sub.add_parser("poll"); po.add_argument("--notify", action="store_true")
    fr = sub.add_parser("fresh"); fr.add_argument("--days", type=int, default=7)
    sub.add_parser("signals"); sub.add_parser("status")
    a = ap.parse_args()
    {"seed": cmd_seed, "add": cmd_add, "poll": cmd_poll, "fresh": cmd_fresh, "signals": cmd_signals, "status": cmd_status}[a.cmd](a)
