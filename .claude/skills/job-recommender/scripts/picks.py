#!/usr/bin/env python3
"""My list: roles at companies I chose, read from their own boards, ordered by what I have
opened, applied to and passed on.

  python3 picks.py list [--new] [--all] [--top 10]
  python3 picks.py mark <number|url> <pass|open|shortlist|applied> ["my words"]
                        [--trait "title has: influencer"]... [--hide | --lower | --raise]
  python3 picks.py outcome "<Company>" <screen|interview|offer|rejected> ["why"] [--role "<words>"]
                        [--trait "title has: enablement"]... [--date YYYY-MM-DD]
                        [--title "<title>" --field "<field>" --loc "<place>" --arr "<onsite|hybrid|remote>" --years N]
  python3 picks.py learned            # what my actions and stated preferences say so far
  python3 picks.py export             # the learned preferences as text for the Notion Scout page
  python3 picks.py forget "<trait>"   # undo a stated preference
  python3 picks.py add <ashby|greenhouse|lever> <slug> "<Company>" "<field>"

How it learns. Nothing hidden, no model.
- Every action is saved with the role's traits: function, company, field, place, in person or
  not, years asked, title words, flags.
- A reason beats a guess. A role has a dozen traits and a pass rejects one of them. When I say
  why ("not influencer marketing"), only that trait is touched (--trait), and it can become a
  stated preference at once: --hide removes that kind of role, --lower / --raise moves it.
- With no reason, the action is spread thinly over the role's traits, and a trait changes the
  order only after two actions, so one unexplained pass cannot swing anything.
- Order = stated preferences, then what I did (applied +3, shortlist +2, open +1, pass -2,
  averaged per trait), then the brief's starting values for traits I have not acted on.
- Outcomes count for more than actions: a screen +5, an interview +7, an offer +9. A rejection
  is -3. Each is its own line, so a role I interviewed for and lost still nets positive, and a
  rejection with no screen cancels the application. A rejection with a stated reason (--trait)
  touches only that trait, like a pass does.
"""
import argparse, collections, concurrent.futures as cf, datetime, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, STATE, load_json, save_json, read_jsonl, append_jsonl, classify, place, excluded
import radar

LIST = os.path.join(STATE, "companies.json")
VERDICTS = os.path.join(STATE, "verdicts.jsonl")
PREFS = os.path.join(STATE, "preferences.json")     # what I have said outright
WORDSF = os.path.join(STATE, "title_words.json")    # title words learned from my reasons
LAST = os.path.join(DATA, "last_picks.json")
KNOWN = os.path.join(DATA, "picks_seen.json")
WEIGHT = {"applied": 3, "shortlist": 2, "open": 1, "pass": -2,
          "screen": 5, "interview": 7, "offer": 9, "rejected": -3}       # outcomes, recorded with `outcome`
ACTIONS = ("applied", "open", "pass", "shortlist")                        # what `mark` accepts
OUTCOMES = ("screen", "interview", "offer", "rejected")
WORDS = ["product marketing", "founding", "growth", "marketer", "brand", "content", "community", "partner",
         "lifecycle", "creative", "strateg", "gtm", "engineer", "lead", "senior", "head", "manager", "enterprise",
         "sales engineer", "solutions", "sales director", "account executive"]
# Where the order starts before I have acted: the named gaps in BRIEF.md.
PRIOR = {"years asked: 4 to 5": -0.25, "years asked: 6 or more": -0.5,   # tiebreak only (2026-12-03)
         "flag: leadership title": -2.0,
         "flag: developer audience": -1.5, "function: gtm-eng": -0.5,
         "function: sales-side": 2.0,   # main track since 2026-12-03; quota is no longer a minus
         "years asked: none stated": 0.5, "years asked: 1 to 3": 0.5}
STATED = {"lower": -4.0, "raise": 4.0}


def words():
    return WORDS + [w for w in load_json(WORDSF, []) if w not in WORDS]


def traits(company, field, title, loc, arr, notes, years):
    t = ["function: " + classify(title), "company: " + company, "field: " + field, "place: " + place(loc, arr)]
    a = (arr or "").lower().replace("-", "")
    t.append("in person" if "onsite" in a else "hybrid" if "hybrid" in a else "remote" if "remote" in a else "arrangement not stated")
    t.append("years asked: " + ("none stated" if years is None else "1 to 3" if years <= 3 else "4 to 5" if years <= 5 else "6 or more"))
    low = title.lower()
    t += ["title has: " + w for w in words() if w in low]
    t += ["flag: " + n for n in notes if n in ("developer audience", "carries a quota", "leadership title")]
    return t


def standing():
    """trait -> (average weight, number of actions). Explained actions touch only the traits named."""
    acc = collections.defaultdict(list)
    for v in read_jsonl(VERDICTS):
        w = WEIGHT.get(v.get("action"))
        if w is None: continue
        for t in (v.get("about") or v.get("traits", [])): acc[t].append(w)
    return {t: (sum(ws) / float(len(ws)), len(ws)) for t, ws in acc.items()}


def score(ts, st, prefs):
    used = []
    for t in ts:
        p = prefs.get(t)
        if p and p["effect"] in STATED: used.append((t + " (you said so)", STATED[p["effect"]]))
        elif t in st and st[t][1] >= 2: used.append((t, st[t][0]))
        elif t in PRIOR: used.append((t + " (from the brief)", PRIOR[t]))
    return sum(w for _, w in used), sorted(used, key=lambda x: -abs(x[1]))


def gather(show_all=False, only_new=False):
    comps = load_json(LIST, [])
    with cf.ThreadPoolExecutor(16) as ex:
        res = list(ex.map(lambda c: (c, radar.fetch_board(c["ats"], c["slug"])), comps))
    st = standing(); prefs = load_json(PREFS, {}); known = set(load_json(KNOWN, []))
    acted = {v.get("url"): v.get("action") for v in read_jsonl(VERDICTS) if v.get("action") in ACTIONS}
    rows, hidden, dropped, failed = [], [], collections.Counter(), []
    for c, (ok, roles) in res:
        if not ok: failed.append(c["company"]); continue
        for r in roles:
            fn = classify(r["title"])
            if fn not in ("sales-side", "outward", "gtm-eng"): continue
            pl = place(r["loc"], r["arr"])
            if pl in ("other", "NY"): dropped["outside my places"] += 1; continue  # no NY at all (2026-12-03)
            if excluded(c["company"], r["title"]) or excluded(c["slug"], r["title"]): dropped["already tried"] += 1; continue
            notes, skip = radar.checks(r)
            if skip and not show_all: dropped["asks 7 or more years"] += 1; continue
            ys = [int(x) for x in radar._YEARS.findall(r["text"] or "") if 0 < int(x) < 16]
            ts = traits(c["company"], c["field"], r["title"], r["loc"], r["arr"], notes, min(ys) if ys else None)
            row = dict(company=c["company"], field=c["field"], ats=c["ats"], title=r["title"], url=r["url"], loc=r["loc"], arr=r["arr"],
                       place=pl, pay=r["pay"], pub=(r["pub"] or "")[:10], notes=notes, traits=ts,
                       is_new=r["url"] not in known, acted=acted.get(r["url"]))
            no = [t for t in ts if prefs.get(t, {}).get("effect") == "hide"]
            if no and not show_all: row["hidden_by"] = no[0]; hidden.append(row); dropped["a kind of role I said no to"] += 1; continue
            if acted.get(r["url"]) in ("pass", "applied") and not show_all: dropped["already passed or applied"] += 1; continue
            if only_new and r["url"] in known: continue
            sc, why = score(ts, st, prefs)
            row.update(score=round(sc, 2), why=[t for t, w in why[:3]])
            rows.append(row)
    order = {"LA": 0, "Remote": 1, "SF": 2, "NY": 3}
    rows.sort(key=lambda r: (-r["score"], order[r["place"]], r["pub"] and -int(r["pub"].replace("-", "")) or 0))
    return comps, rows, hidden, dropped, failed, known


def line(i, r):
    tag = ("NEW " if r.get("is_new") else "") + ("[" + r["acted"] + "] " if r.get("acted") else "")
    return "%2d. %s%s, %s | %s %s | posted %s | %s | %s%s\n    %s" % (
        i, tag, r["company"], r["title"][:58], r["place"], (r["arr"] or "")[:8], r["pub"], r["pay"][:26] or "pay not listed",
        "; ".join(r["notes"]) or "no years stated", (" | order: " + ", ".join(r["why"])) if r.get("why") else "", r["url"])


def cmd_list(a):
    comps, rows, hidden, dropped, failed, known = gather(a.all, a.new)
    top = rows[: a.top]
    save_json(LAST, dict(top=top, rest=rows[a.top:], shown=a.top))
    save_json(KNOWN, sorted(known | set(r["url"] for r in rows)))
    print("My list: %d companies (%d did not answer), %d roles in my functions and places%s. Left out: %s." % (
        len(comps), len(failed), len(rows), ", new since last look" if a.new else "",
        ", ".join("%d %s" % (n, k) for k, n in dropped.most_common()) or "nothing"))
    for i, r in enumerate(top, 1): print(line(i, r))
    if len(rows) > len(top): print("... and %d more (use --top)." % (len(rows) - len(top)))


def cmd_mark(a):
    last = load_json(LAST, {"top": [], "rest": []}); top = last.get("top", [])
    r = top[int(a.which) - 1] if a.which.isdigit() and 1 <= int(a.which) <= len(top) else next((x for x in top + last.get("rest", []) if x["url"] == a.which), None)
    if not r: sys.exit("not in the last list shown: run `picks.py list` first, then use its number or the link")
    about = list(a.trait or [])
    _learn_words(about)
    append_jsonl(VERDICTS, dict(date=datetime.date.today().isoformat(), action=a.action, why=a.why or "", company=r["company"],
                               role=r["title"], url=r["url"], traits=r["traits"], about=about))
    print("RECORDED  %s: %s, %s%s" % (a.action, r["company"], r["title"], (' ("%s")' % a.why) if a.why else ""))
    effect = "hide" if a.hide else "lower" if a.lower else "raise" if getattr(a, "raise") else None
    if about and effect:
        prefs = load_json(PREFS, {})
        for t in about:
            prefs[t] = dict(effect=effect, said=datetime.date.today().isoformat(), words=a.why or "", from_role="%s, %s" % (r["company"], r["title"]))
        save_json(PREFS, prefs)
        print("RULE      %s every role with: %s. Stated by you, so it applies now. Undo: picks.py forget \"%s\"" % (
            {"hide": "Hide", "lower": "Rank lower", "raise": "Rank higher"}[effect], "; ".join(about), about[0]))
    elif about:
        print("LEARNED   Counted against: %s. One action so far; it changes the order after two." % "; ".join(about))
    else:
        print("LEARNED   No reason given, so this is spread thinly over the role's %d traits. None changes the order until it has two actions." % len(r["traits"]))
    left = [t for t in r["traits"] if t not in about]
    if about:
        keep = [t for t in left if t.split(":")[0] in ("company", "field", "function", "place")]
        print("NOT ASSUMED  Nothing changed for: %s." % "; ".join(keep))
    # what the action does to the list
    comps, rows, hidden, dropped, failed, known = gather()
    if about and effect == "hide":
        also = [h for h in hidden if h["url"] != r["url"] and any(t in about for t in h["traits"])]
        print("ALSO GONE    %d other role%s on my list of the same kind%s" % (len(also), "" if len(also) == 1 else "s",
              (": " + "; ".join("%s, %s" % (h["company"], h["title"][:44]) for h in also[:6])) if also else "."))
    shown_before = set(x["url"] for x in top)
    n = last.get("shown", 10); newtop = rows[:n]
    came = [x for x in newtop if x["url"] not in shown_before]
    save_json(LAST, dict(top=newtop, rest=rows[n:], shown=n))
    if came:
        print("TAKES ITS PLACE")
        for x in came: print(line(newtop.index(x) + 1, x))


def cmd_learned(a):
    vs = read_jsonl(VERDICTS); st = standing(); prefs = load_json(PREFS, {})
    c = collections.Counter(v.get("action") for v in vs)
    print("Actions recorded: %d (%s)" % (len(vs), ", ".join("%s %d" % kv for kv in c.most_common()) or "none yet"))
    print("What I have said outright:")
    for t, p in prefs.items(): print("   %s: %s  (%s, about %s%s)" % (p["effect"].upper(), t, p["said"], p["from_role"], (', "%s"' % p["words"]) if p["words"] else ""))
    if not prefs: print("   nothing yet")
    seen = [(t, w, n) for t, (w, n) in st.items() if n >= 2]
    print("What my actions raise:")
    for t, w, n in sorted([x for x in seen if x[1] > 0], key=lambda x: -x[1])[:8]: print("   %+.1f  %s  (%d actions)" % (w, t, n))
    print("What my actions lower:")
    low = sorted([x for x in seen if x[1] < 0], key=lambda x: x[1])[:8]
    for t, w, n in low: print("   %+.1f  %s  (%d actions)" % (w, t, n))
    if not low: print("   nothing yet: it has seen me apply, and pass %d time%s" % (c.get("pass", 0), "" if c.get("pass", 0) == 1 else "s"))
    once = [(t, w) for t, (w, n) in st.items() if n == 1 and w < 0]
    if once: print("Noted once, not yet acted on: %s" % "; ".join(t for t, _ in once[:8]))
    outs = [v for v in vs if v.get("action") in OUTCOMES]
    if outs:
        print("How far each got:")
        for v in outs: print("   %s  %s, %s  %s%s" % (v["date"], v["company"], v["role"][:44], v["action"], (' ("%s")' % v["why"]) if v.get("why") else ""))


def _learn_words(about):
    for t in about:                                        # a new title word in my reason becomes a trait from now on
        if t.startswith("title has: "):
            w = t[len("title has: "):].lower(); ws = load_json(WORDSF, [])
            if w not in WORDS and w not in ws: ws.append(w); save_json(WORDSF, ws)


def cmd_outcome(a):
    """What happened to a role I went after. Reuses the traits saved when I applied or shortlisted."""
    vs = read_jsonl(VERDICTS)
    hits = [v for v in vs if v.get("company", "").lower() == a.company.lower()
            and (not a.role or a.role.lower() in v.get("role", "").lower())]
    about = list(a.trait or []); _learn_words(about)
    if a.title:                                            # a role with nothing on file yet: build its traits now
        ts = traits(a.company, a.field or "not recorded", a.title, a.loc or "", a.arr or "", a.flag or [], a.years)
        role, url = a.title, a.url or ""
    elif hits:
        base = hits[-1]; ts, role, url = base["traits"], base["role"], base.get("url", "")
        roles = sorted(set(v["role"] for v in hits))
        if len(roles) > 1 and not a.role:
            sys.exit("more than one role on file at %s: %s. Say which with --role." % (a.company, "; ".join(roles)))
    else:
        sys.exit("nothing on file for %s. Give --title and --field (and --loc, --arr, --years) so its traits can be saved." % a.company)
    when = a.date or datetime.date.today().isoformat()
    if any(v.get("company", "").lower() == a.company.lower() and v.get("role") == role and v.get("action") == a.result for v in vs):
        print("ALREADY ON FILE  %s for %s, %s. Nothing added." % (a.result, a.company, role)); return
    append_jsonl(VERDICTS, dict(date=when, action=a.result, why=a.why or "", company=a.company, role=role, url=url, traits=ts, about=about))
    print("RECORDED  %s (%+d): %s, %s%s" % (a.result, WEIGHT[a.result], a.company, role, (' ("%s")' % a.why) if a.why else ""))
    if about: print("COUNTED AGAINST ONLY  %s. The company, field and place are untouched." % "; ".join(about))
    else: print("SPREAD OVER  the role's %d traits; a trait moves the order once it has two actions." % len(ts))
    print("NEXT  run `picks.py export` and paste it into the Scout page's \"Learned preferences\" section.")


def _plain(t):
    k, _, v = t.partition(": ")
    return {"title has": 'titles with "%s"' % v, "field": "companies in %s" % v, "company": v, "function": "%s-facing roles" % v,
            "place": "roles in %s" % v, "years asked": "postings asking %s years" % v, "flag": "roles flagged: %s" % v}.get(k, t)


def cmd_export(a):
    """Plain text for the Notion Scout page. The Scout cannot read this folder, so it reads this."""
    vs = read_jsonl(VERDICTS); st = standing(); prefs = load_json(PREFS, {})
    c = collections.Counter(v.get("action") for v in vs)
    noise = ("arrangement not stated", "function: other", "title has: manager", "title has: senior", "title has: lead", "years asked: none stated")
    seen = [(t, w, n) for t, (w, n) in st.items() if n >= 2 and t not in noise]
    up = sorted([x for x in seen if x[1] >= 2.0], key=lambda x: (-x[1], -x[2]))[:10]
    down = sorted([x for x in seen if x[1] <= -1.0], key=lambda x: x[1])[:10]
    got = collections.OrderedDict()
    for v in vs:
        if v.get("action") in OUTCOMES: got.setdefault("%s, %s" % (v["company"], v["role"]), []).append(v["action"])
    print("Generated by picks.py export on %s from %d recorded actions (%s). Do not edit by hand." % (
        datetime.date.today().isoformat(), len(vs), ", ".join("%s %d" % kv for kv in c.most_common())))
    print("\nNever add:")
    hide = [t for t, p in prefs.items() if p["effect"] == "hide"]
    for t in hide: print("- %s" % _plain(t))
    if not hide: print("- nothing yet")
    print("\nRaise (Emmet applies to these, or got further with them):")
    for t, w, n in up: print("- %s (%+.1f over %d actions)" % (_plain(t), w, n))
    if not up: print("- nothing yet")
    for t, p in prefs.items():
        if p["effect"] == "raise": print("- %s (he said so)" % _plain(t))
    print("\nLower (Emmet passed on these, or was rejected for them):")
    for t, w, n in down: print("- %s (%+.1f over %d actions)" % (_plain(t), w, n))
    for t, p in prefs.items():
        if p["effect"] == "lower": print("- %s (he said so)" % _plain(t))
    once = [t for t, (w, n) in st.items() if n == 1 and w < 0 and t not in hide and t not in noise]
    for t in once: print("- %s (once so far; lower only if nothing else recommends the role)" % _plain(t))
    if not down and not once and not any(p["effect"] == "lower" for p in prefs.values()): print("- nothing yet")
    print("\nHow far each application got:")
    for k, v in got.items(): print("- %s: %s" % (k, " then ".join(v)))
    if not got: print("- no outcomes recorded yet")


def cmd_forget(a):
    prefs = load_json(PREFS, {})
    if a.trait not in prefs: sys.exit("no stated preference with that name; see `picks.py learned`")
    del prefs[a.trait]; save_json(PREFS, prefs); print("forgotten: %s" % a.trait)


def cmd_add(a):
    comps = load_json(LIST, [])
    if any(c["ats"] == a.ats and c["slug"].lower() == a.slug.lower() for c in comps): print("already on my list"); return
    ok, roles = radar.fetch_board(a.ats, a.slug)
    if not ok: sys.exit("that board did not answer")
    comps.append(dict(company=a.company, ats=a.ats, slug=a.slug, field=a.field)); save_json(LIST, comps)
    print("added %s (%d roles open)" % (a.company, len(roles)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    l = sub.add_parser("list"); l.add_argument("--new", action="store_true"); l.add_argument("--all", action="store_true"); l.add_argument("--top", type=int, default=10)
    m = sub.add_parser("mark"); m.add_argument("which"); m.add_argument("action", choices=ACTIONS); m.add_argument("why", nargs="?")
    m.add_argument("--trait", action="append"); g = m.add_mutually_exclusive_group()
    g.add_argument("--hide", action="store_true"); g.add_argument("--lower", action="store_true"); g.add_argument("--raise", action="store_true")
    sub.add_parser("learned")
    sub.add_parser("export")
    o = sub.add_parser("outcome"); o.add_argument("company"); o.add_argument("result", choices=OUTCOMES); o.add_argument("why", nargs="?")
    o.add_argument("--role"); o.add_argument("--trait", action="append"); o.add_argument("--date")
    o.add_argument("--title"); o.add_argument("--field"); o.add_argument("--loc"); o.add_argument("--arr"); o.add_argument("--url")
    o.add_argument("--years", type=int); o.add_argument("--flag", action="append")
    f = sub.add_parser("forget"); f.add_argument("trait")
    ad = sub.add_parser("add"); ad.add_argument("ats"); ad.add_argument("slug"); ad.add_argument("company"); ad.add_argument("field")
    a = ap.parse_args()
    {"list": cmd_list, "mark": cmd_mark, "learned": cmd_learned, "forget": cmd_forget, "add": cmd_add,
     "outcome": cmd_outcome, "export": cmd_export}[a.cmd](a)
