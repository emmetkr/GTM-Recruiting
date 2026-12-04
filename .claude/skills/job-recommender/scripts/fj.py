#!/usr/bin/env python3
"""Aggregator client (Fantastic.jobs). Counts first, then fetches, under a hard credit cap.

  python3 fj.py counts [--track outward|gtm-eng|all] [--feed ats|jb|all]
  python3 fj.py run    [--track ...] [--feed ...] [--cap 120] [--since YYYY-MM-DD]
  python3 fj.py show   [--track ...] [--feed ...] [--place LA,SF,Remote] [--new]

Feeds: ats = company career sites (the default). jb = job boards: LinkedIn, Wellfound and
Y Combinator, without the roles the career-site feed already has. Added 2026-11-14.
  python3 fj.py job    <id>                 # full cached posting text
  python3 fj.py credits

Every fetched job is cached in data/jobs.json, so a posting is never paid for twice.
Text search works only on the last 7 days (the API's limit); title search covers 6 months.
"""
import argparse, datetime, os, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, STATE, env, http_json, load_json, save_json, classify, place, excluded

BASE = "https://data.fantastic.jobs/v1/"
JOBS = os.path.join(DATA, "jobs.json")
LEDGER = os.path.join(DATA, "credits.json")
COMMON = {"location": "United States", "organization_agency": "exclude", "ai_employment_type": "FULL_TIME"}
# feed -> (jobs path, count path, extra params, extra params when fetching)
FEEDS = {
    "ats": ("active-ats", "active-ats-count", {}, {"include_basic_organization_details": "true"}),
    "jb": ("active-jb", "active-jb-count",
           {"source": "linkedin,wellfound,ycombinator", "exclude_ats_duplicate": "true"}, {}),
}

# name -> (track, params). No search is written around "builder" wording: see SCORING.md.
SEARCHES = {
    "founding_marketing_6m": ("outward", dict(
        time_frame="6m", organization_headcount_gte="10", organization_headcount_lt="300",
        ai_experience_level="2-5,5-10",
        title_advanced="(founding | first) & (marketer | marketing | growth | gtm | 'go to market')")),
    "product_marketing_small_6m": ("outward", dict(
        time_frame="6m", organization_headcount_gte="20", organization_headcount_lt="200",
        ai_experience_level="2-5",
        title_advanced="'product marketing' | 'product marketer'")),
    "launch_story_7d": ("outward", dict(
        time_frame="7d", organization_headcount_gte="10", organization_headcount_lt="300",
        title_advanced="'product marketing' | marketer | marketing | growth",
        description_advanced="launch & (demo | demos) & (founder | founders | founding)")),
    "creative_buyers_7d": ("outward", dict(
        time_frame="7d", organization_headcount_gte="10", organization_headcount_lt="400",
        title_advanced="'product marketing' | growth | gtm | 'go to market' | marketing | strategist",
        description_advanced="(creators | studios | filmmakers | advertisers | agencies | "
                             "'media and entertainment' | marketers) & (generative | 'AI video' | "
                             "'AI audio' | 'AI music' | 'AI native')")),
    "gtm_engineer_6m": ("gtm-eng", dict(
        time_frame="6m", organization_headcount_gte="10", organization_headcount_lt="300",
        ai_experience_level="0-2,2-5",
        title_advanced="'gtm engineer' | 'growth engineer' | 'go to market engineer'")),
}


def call(path, params):
    key = env("FANTASTIC_KEY")
    if not key:
        sys.exit("FANTASTIC_KEY is not set in the project's .env")
    url = BASE + path + "?" + urllib.parse.urlencode(params)
    st, data, hdr = http_json(url, {"Authorization": "Bearer " + key}, timeout=90)
    led = load_json(LEDGER, {"requests": 0, "jobs": 0, "log": []})
    led["requests"] += 1
    n = len(data) if (st == 200 and isinstance(data, list)) else 0
    led["jobs"] += n
    led["log"].append({"at": datetime.datetime.now().isoformat(timespec="seconds"), "path": path,
                       "status": st, "jobs": n, "api_requests_left": hdr.get("x-api-requests-remaining"),
                       "api_jobs_left": hdr.get("x-api-jobs-remaining")})
    led["log"] = led["log"][-200:]
    save_json(LEDGER, led)
    return st, data


def chosen(track):
    return {k: v for k, v in SEARCHES.items() if track in ("all", v[0])}


def feeds(a):
    return ["ats", "jb"] if a.feed == "all" else [a.feed]


def query(p, feed, since):
    q = dict(COMMON, **p)
    q.update(FEEDS[feed][2])
    if since and q["time_frame"] == "6m":
        q["date_posted_gte"] = since + "T00:00:00"
    return q


def cmd_counts(a):
    for feed in feeds(a):
        for name, (track, p) in chosen(a.track).items():
            st, d = call(FEEDS[feed][1], query(p, feed, a.since))
            print("%-4s %-28s %-8s %s" % (feed, name, track, d.get("count") if isinstance(d, dict) else "status %s %s" % (st, str(d)[:120])))


def cmd_run(a):
    jobs = load_json(JOBS, {})
    left = a.cap
    for feed, (name, (track, p)) in [(f, s) for f in feeds(a) for s in chosen(a.track).items()]:
        path, cpath, _, fetch_extra = FEEDS[feed]
        label = "%-4s %-28s" % (feed, name)
        q = query(p, feed, a.since)
        st, d = call(cpath, q)
        cnt = d.get("count") if isinstance(d, dict) else None
        if st != 200 or not cnt:
            print("%s matched %s (status %s)" % (label, cnt, st)); continue
        take = min(cnt, left)
        if take <= 0:
            print("%s matched %d, skipped: credit cap reached" % (label, cnt)); continue
        st2, arr = call(path, dict(q, limit=str(take), description_format="text", **fetch_extra))
        if st2 != 200 or not isinstance(arr, list):
            print("%s fetch failed: status %s %s" % (label, st2, str(arr)[:120])); continue
        new = 0
        for j in arr:
            jid = str(j.get("id")) if feed == "ats" else "jb-" + str(j.get("id"))   # the two feeds number separately
            if jid not in jobs:
                new += 1
                j["_first_seen"] = datetime.date.today().isoformat()
                j["_searches"] = [name]
                j["_feed"] = feed
                j["_key"] = jid
                jobs[jid] = j
            elif name not in jobs[jid].get("_searches", []):
                jobs[jid].setdefault("_searches", []).append(name)
        left -= len(arr)
        print("%s matched %d, fetched %d, new %d" % (label, cnt, len(arr), new))
    save_json(JOBS, jobs)
    print("cached jobs: %d | credits used this run: %d of cap %d" % (len(jobs), a.cap - left, a.cap))


def row(j):
    locs = " ; ".join(j.get("locations_derived") or [])
    arr = str(j.get("ai_work_arrangement") or "")
    lo, hi = j.get("ai_salary_min_value"), j.get("ai_salary_max_value")
    pay = "$%dK-$%dK" % (lo / 1000, hi / 1000) if lo and hi and lo > 1000 else ""
    return dict(id=j.get("_key") or str(j.get("id")), feed=j.get("_feed") or "ats",
                title=j.get("title") or "", org=j.get("organization") or "",
                hc=j.get("org_linkedin_headcount"), fn=classify(j.get("title")), place=place(locs, arr),
                loc=locs[:38], arr=arr, exp=j.get("ai_experience_level"),
                posted=str(j.get("date_posted"))[:10], pay=pay, url=j.get("url"),
                first=j.get("_first_seen"), src=j.get("source"))


def cmd_show(a):
    jobs = load_json(JOBS, {})
    wanted = {"sales-side": ("sales-side",), "outward": ("outward",), "gtm-eng": ("gtm-eng",), "all": None}[a.track]
    places = set(a.place.split(",")) if a.place else None
    today = datetime.date.today().isoformat()
    rows = []
    for j in jobs.values():
        r = row(j)
        if wanted and r["fn"] not in wanted: continue
        if a.feed != "all" and r["feed"] != a.feed: continue
        if places and r["place"] not in places: continue
        if a.new and r["first"] != today: continue
        why = excluded(r["org"], r["title"])
        if why: continue
        rows.append(r)
    # A neutral order: by function, then place, then company size. No keyword scoring.
    order = {"LA": 0, "Remote": 1, "SF": 2, "NY": 3, "other": 4}
    rows.sort(key=lambda r: (r["fn"], order[r["place"]], r["hc"] or 9999))
    for r in rows:
        print("%s | %s | %s | %s | hc %s | %s %s | %s | exp %s | %s | %s | %s | %s" % (
            r["id"], r["fn"], r["title"][:56], r["org"][:26], r["hc"], r["place"], r["loc"][:24],
            r["arr"][:11], r["exp"], r["posted"], r["pay"], r["url"], r["src"]))
    print("%d roles shown of %d cached" % (len(rows), len(jobs)))


def cmd_job(a):
    j = load_json(JOBS, {}).get(str(a.id))
    if not j:
        sys.exit("not in cache")
    r = row(j)
    print("%s | %s | %s | hc %s | %s | %s | %s\n%s\n" % (r["title"], r["org"], r["fn"], r["hc"], r["loc"], r["arr"], r["pay"], r["url"]))
    print(j.get("description_text") or "(no description cached)")


def cmd_credits(a):
    led = load_json(LEDGER, {"requests": 0, "jobs": 0, "log": []})
    last = led["log"][-1] if led["log"] else {}
    print("counted by this script: %d requests, %d jobs" % (led["requests"], led["jobs"]))
    print("API's own counter at last call (lags by a few seconds): requests left %s, jobs left %s"
          % (last.get("api_requests_left"), last.get("api_jobs_left")))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("counts", "run", "show"):
        sp = sub.add_parser(name)
        sp.add_argument("--track", default="all", choices=["sales-side", "outward", "gtm-eng", "all"])
        sp.add_argument("--since", default=None, help="only 6-month searches: posted on or after this date")
        sp.add_argument("--feed", default="all" if name == "show" else "ats", choices=["ats", "jb", "all"],
                        help="ats = company career sites, jb = LinkedIn, Wellfound and Y Combinator")
        if name == "run":
            sp.add_argument("--cap", type=int, default=120, help="most job credits this run may spend")
        if name == "show":
            sp.add_argument("--place", default=None, help="comma list of LA,SF,Remote,NY,other")
            sp.add_argument("--new", action="store_true", help="only roles first seen today")
    sj = sub.add_parser("job"); sj.add_argument("id")
    sub.add_parser("credits")
    a = ap.parse_args()
    {"counts": cmd_counts, "run": cmd_run, "show": cmd_show, "job": cmd_job, "credits": cmd_credits}[a.cmd](a)
