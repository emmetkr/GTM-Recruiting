#!/usr/bin/env python3
"""Secondaries: people at a company who share a school or an employer with Emmet, from Clay.

One Clay query per tie, so every person found carries the tie that matched (Clay's results only
show the current role, never which school or past employer matched). `create` and `run` are
separate calls; the search id is read from captured output, so npm's EBADENGINE warnings do not
break it. Uses the personal workspace "emmetreilly" (OAuth session), never CLAY_API_KEY and never
the Kartel webhook.

  python3 clay_ties.py "Distyl" --dry-run                       # print the queries, spend nothing
  python3 clay_ties.py "Distyl" --tie cornell --limit 5         # one tie, at most 5 results
  python3 clay_ties.py "Distyl" --domain distyl.ai --tie cornell --tie disney --limit 3

Quota: the free plan allows 100 results per rolling 30 days. Every result returned counts, so
--limit is per tie and defaults to 5. On quota_exceeded the script stops and prints the reset time.
Results are cached in job-recommender/data/clay/ (git-ignored) so the same search is not bought
twice; --fresh ignores the cache.
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[1] / "job-recommender" / "data" / "clay"

# Emmet's ties, from docs/career-record.md (Education, Disney, Kartel, Earlier). Each is a clause
# for one Clay people query. `contains` is whole-token match; the list form matches any of them.
TIES = {
    "cornell": ("Cornell University (B.S. Information Science, 2017-2021)",
                'education.any(school_name contains "Cornell")'),
    "disney": ("Disney Streaming / BAMTech / Hulu / ESPN (2021-2025)",
               'experiences.any(company_name contains ("Disney", "BAMTech", "Hulu", "ESPN"))'),
    "kartel": ("Kartel AI (2025-present)",
               'experiences.any(company_name contains "Kartel")'),
    "farmlink": ("The FarmLink Project (founding team, 2020)",
                 'experiences.any(company_name contains "FarmLink")'),
    "activist": ("Activist Artist Management (intern, summer 2019)",
                 'experiences.any(company_name contains "Activist Artist Management")'),
    "inserve": ("Inserve (co-founder, 2016-2018)",
                'experiences.any(company_name contains "Inserve")'),
}
DEFAULT_TIES = ["cornell", "disney", "kartel"]


def build_query(company, tie, domain=None):
    if domain:
        target = f'clay.filter_to_companies(("{domain}"))'
    else:
        target = f'experiences.any(is_current = true and company_name contains "{company}")'
    return f"select from people where {target} and {TIES[tie][1]}"


def clay(*args):
    """Run the Clay CLI with the OAuth session. Returns (exit code, stdout, stderr)."""
    npx = shutil.which("npx")
    if not npx:
        sys.exit("npx not found. Install Node, then run again.")
    env = {k: v for k, v in os.environ.items() if k != "CLAY_API_KEY"}
    p = subprocess.run([npx, "-y", "@clay-run/cli", *args], env=env,
                       capture_output=True, text=True, timeout=180)
    return p.returncode, p.stdout, p.stderr


def parse_json(text):
    """The CLI prints JSON on stdout; tolerate stray lines around it."""
    try:
        return json.loads(text)
    except ValueError:
        a, b = text.find("{"), text.rfind("}")
        if a == -1 or b <= a:
            return None
        try:
            return json.loads(text[a:b + 1])
        except ValueError:
            return None


def quota_stop(out, err):
    blob = out + err
    if "quota_exceeded" not in blob:
        return False
    m = re.search(r'"resetsAt"\s*:\s*"([^"]+)"', blob)
    print("STOP: Clay quota_exceeded (100 results per rolling 30 days on the free plan).")
    print(f"Resets: {m.group(1) if m else 'not given; run `clay` again tomorrow or check the Clay app'}.")
    print("Do not retry. Say so in the write-up and list this tie under 'to find out'.")
    return True


def run_tie(company, tie, limit, domain):
    query = build_query(company, tie, domain)
    code, out, err = clay("searches", "query-mode", "create", "--query", query)
    if quota_stop(out, err):
        return None, None
    m = re.search(r'"searchId"\s*:\s*"([^"]+)"', out) or re.search(r'"searchId"\s*:\s*"([^"]+)"', err)
    if code != 0 or not m:
        print(f"[{tie}] create failed (exit {code}). Query: {query}")
        print((out.strip() or err.strip())[-800:])
        return [], None
    code, out, err = clay("searches", "query-mode", "run", "--limit", str(limit), m.group(1))
    if quota_stop(out, err):
        return None, None
    data = parse_json(out)
    if code != 0 or data is None:
        print(f"[{tie}] run failed (exit {code}).")
        print((out.strip() or err.strip())[-800:])
        return [], None
    return data.get("data") or [], data.get("periodQuota")


def current_role(person):
    for x in person.get("matched_experiences") or []:
        if x.get("is_current") is not False:
            return x
    exps = person.get("matched_experiences") or []
    return exps[0] if exps else {}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("company")
    ap.add_argument("--domain", help="the company's domain (exact current-employer match); else name match")
    ap.add_argument("--tie", action="append", choices=sorted(TIES), help=f"repeatable; default {', '.join(DEFAULT_TIES)}")
    ap.add_argument("--limit", type=int, default=5, help="results per tie (default 5, max 20)")
    ap.add_argument("--dry-run", action="store_true", help="print the queries and the most it could spend; run nothing")
    ap.add_argument("--fresh", action="store_true", help="ignore today's cache")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    ties = a.tie or DEFAULT_TIES
    if not 1 <= a.limit <= 20:
        sys.exit("--limit must be 1-20. The quota is 100 results per 30 days.")

    if a.dry_run:
        for t in ties:
            print(f"[{t}] {TIES[t][0]}\n  {build_query(a.company, t, a.domain)}")
        print(f"At most {a.limit * len(ties)} results would count against the quota.")
        return

    today = datetime.date.today().isoformat()
    slug = re.sub(r"[^a-z0-9]+", "-", a.company.lower()).strip("-")
    people, quota = {}, None
    for t in ties:
        cache = CACHE / f"{today} {slug} {t}.json"
        if cache.exists() and not a.fresh:
            rows = json.loads(cache.read_text())
            print(f"[{t}] from cache {cache.name}")
        else:
            rows, q = run_tie(a.company, t, a.limit, a.domain)
            if rows is None:
                break
            quota = q or quota
            CACHE.mkdir(parents=True, exist_ok=True)
            cache.write_text(json.dumps(rows, indent=1))
        for p in rows:
            key = p.get("linkedin_url") or p.get("clay_profile_id") or p.get("name")
            rec = people.setdefault(key, {"name": p.get("name"), "linkedin": p.get("linkedin_url"),
                                          "location": (p.get("location") or {}).get("name"),
                                          "role": current_role(p), "ties": []})
            rec["ties"].append(TIES[t][0])

    if a.json:
        print(json.dumps({"company": a.company, "people": list(people.values()), "quota": quota}, indent=1))
        return
    print(f"\nSecondaries at {a.company}: {len(people)} (source: Clay, personal workspace, {today})")
    for r in people.values():
        role = r["role"] or {}
        print(f"- {r['name']} | {role.get('title') or 'title unknown'} at {role.get('company') or a.company}"
              f" since {role.get('start_date') or '?'} | {r['location'] or 'location unknown'}"
              f" | tie: {'; '.join(r['ties'])} | {r['linkedin'] or 'no LinkedIn URL'}")
    if quota:
        print(f"Quota: {quota.get('remaining')} of {quota.get('limit')} left, resets {quota.get('resetsAt')}.")
    print("A shared school or employer is a reason to write, not a relationship. Warmth = Cold unless Emmet knows them.")


if __name__ == "__main__":
    main()
