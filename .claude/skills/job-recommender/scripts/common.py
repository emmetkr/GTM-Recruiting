"""Shared helpers for the job-recommender scripts. Standard library only (Python 3.9)."""
import json, os, re, urllib.request, urllib.error

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = os.path.abspath(os.path.join(SKILL, "..", "..", ".."))
DATA = os.path.join(SKILL, "data")          # git-ignored: raw results, people, LinkedIn export
STATE = os.path.join(SKILL, "state")        # tracked: watchlist, exclusions, seen, verdicts
UA = "Mozilla/5.0 (job-recommender)"


def env(name):
    """Read one variable from the project's .env. The value is never printed by these scripts."""
    path = os.path.join(PROJECT, ".env")
    if os.path.exists(path):
        for line in open(path, encoding="utf-8", errors="replace"):
            m = re.match(r"\s*(?:export\s+)?%s\s*=\s*(.*)\s*$" % re.escape(name), line)
            if m:
                return m.group(1).strip().strip('"').strip("'")
    return os.environ.get(name)


def http_json(url, headers=None, timeout=60):
    """GET a URL and parse JSON. Returns (status, data_or_text, response_headers)."""
    h = {"User-Agent": UA}
    h.update(headers or {})
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout) as r:
            body = r.read().decode("utf-8", "replace")
            hdrs = {k.lower(): v for k, v in r.headers.items()}
            try:
                return r.status, json.loads(body), hdrs
            except ValueError:
                return r.status, body, hdrs
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")[:500], {}
    except Exception as e:  # network errors, timeouts
        return 0, str(e)[:300], {}


def load_json(path, default):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return default


def save_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)


def read_jsonl(path):
    if not os.path.exists(path):
        return []
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def append_jsonl(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------- function of a role
# The gate in SCORING.md: a role is judged first by what the job IS, never by how
# fashionable its wording is. "Builder" words are deliberately not used here.
_GTM_ENG = re.compile(r"gtm engineer|growth engineer|go.to.market engineer|gtm engineering|marketing engineer", re.I)
# Sales-side (added 2026-12-03, main track): sales engineer and sales director, and their close kin.
# Checked before _ENGINEER, or "Sales Engineer" would be read as an engineering job.
_SALESIDE = re.compile(r"sales engineer|solutions? engineer|solutions (consultant|architect)|pre.?sales|"
                       r"sales director|director,? (of )?(enterprise )?sales|enterprise sales|"
                       r"account executive|account director|\bae\b", re.I)
_SALES = re.compile(r"account executive|\bsdr\b|\bbdr\b|sales development|business development rep|"
                    r"\bae\b|inside sales|sales manager|sales director|head of sales|vp,? sales", re.I)
_INTERNAL = re.compile(r"marketing operations|revenue operations|\brevops\b|sales operations|"
                       r"gtm (operations|systems|analytics)|analytics|\banalyst\b|data |systems|"
                       r"compensation|business systems|\bbizops\b", re.I)
_ENABLE = re.compile(r"enablement", re.I)
_DEPLOY = re.compile(r"deployment strategist|forward.deployed|adoption|customer success|"
                     r"implementation|solutions (consultant|architect|engineer)|delivery lead", re.I)
_OUTWARD = re.compile(r"product market|\bpmm\b|marketer|marketing|\bgrowth\b|brand|storytell|"
                      r"founding (gtm|go.to.market)|gtm lead|go.to.market lead|head of growth|"
                      r"community|launch|content|creative strategist|evangel", re.I)
_STRONG_OUTWARD = re.compile(r"product market|\bpmm\b|marketer|founding (gtm|go.to.market)|"
                             r"gtm lead|go.to.market lead|head of growth", re.I)
_ENGINEER = re.compile(r"software engineer|backend|frontend|full.?stack|machine learning|"
                       r"\bml\b|research|scientist|designer|recruit|counsel|legal|financ|"
                       r"accountant|security engineer|infrastructure|\bintern\b|\bengineer(ing)?\b|creative director|product manager|product owner|program manager|\bpm\b|people partner|talent acquisition|account manager", re.I)
_SPECIALIST = re.compile(r"paid (social|search|media)|performance market|\bseo\b|lifecycle|"
                         r"email marketing|demand gen|events?\b|field marketing|social media", re.I)


def classify(title):
    """Return the function of a role from its title: one of
    sales-side, outward, gtm-eng, enablement, deploy, sales, internal, specialist, other."""
    t = title or ""
    if _GTM_ENG.search(t):
        return "gtm-eng"
    if _SALESIDE.search(t) and not re.search(r"\b(sdr|bdr)\b|sales development|business development rep|inside sales|enablement|operations", t, re.I):
        return "sales-side"
    if _ENGINEER.search(t):
        return "other"
    if _SPECIALIST.search(t):
        return "specialist"
    if _STRONG_OUTWARD.search(t):   # a product marketer stays one even if "adoption" is in the title
        return "outward"
    if _SALES.search(t):
        return "sales"
    if _ENABLE.search(t):
        return "enablement"
    if _INTERNAL.search(t):
        return "internal"
    if _DEPLOY.search(t):
        return "deploy"
    if _SPECIALIST.search(t):
        return "specialist"
    if _OUTWARD.search(t):
        return "outward"
    return "other"


_LA = re.compile(r"los angeles|santa monica|culver city|venice, ca|el segundo|burbank|pasadena|hollywood", re.I)
_SF = re.compile(r"san francisco|palo alto|mountain view|redwood city|san mateo|oakland|menlo park|"
                 r"bay area|sunnyvale|berkeley|san jose|south san francisco", re.I)
_NY = re.compile(r"new york|brooklyn|\bnyc\b", re.I)


_NONUS = re.compile(r"london|united kingdom|\buk\b|england|dublin|ireland|paris|france|berlin|munich|germany|"
                    r"tokyo|japan|bangalore|bengaluru|india|singapore|warsaw|poland|amsterdam|netherlands|sydney|"
                    r"australia|toronto|vancouver|canada|zurich|tel aviv|israel|seoul|korea|madrid|spain|emea|apac|"
                    r"brazil|mexico|latam|dubai|\buae\b|hong kong|stockholm|sweden|nordics|lisbon|portugal|italy|"
                    r"argentina|colombia|chile|europe|almaty|kazakhstan|belgrade|serbia|lithuania|estonia|denmark", re.I)


def place(location_text, arrangement=""):
    """Tag a location against the brief: LA, SF, Remote, NY or other. Anything outside the US is other."""
    a = arrangement or ""
    l = location_text or ""
    if _NONUS.search(l) and not re.search(r"united states|\busa?\b", l, re.I):
        return "other"
    if "remote" in a.lower() or re.search(r"\bremote\b", l, re.I):
        return "Remote"
    if _LA.search(l):
        return "LA"
    if _SF.search(l):
        return "SF"
    if _NY.search(l):
        return "NY"
    return "other"


def excluded(org, title):
    """True if the brief says never to show this role again (state/exclusions.json)."""
    for rule in load_json(os.path.join(STATE, "exclusions.json"), []):
        if re.search(rule.get("org", "$^"), org or "", re.I) and re.search(rule.get("title", ""), title or "", re.I):
            return rule.get("why", "excluded")
    return None
