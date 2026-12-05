#!/usr/bin/env python3
"""Read and write the job-search CRM in Notion over the REST API. Standard library only (3.9).
One script for every skill and every cloud routine, so nobody re-types curl calls or property
shapes. Needs NOTION_TOKEN (environment, or NOTION_TOKEN=... in the project's .env). The token
is never printed.

  notion.py schema <db>                          property names, types and options
  notion.py query <db> [--where "Prop=A|B"]... [--not "Prop=A|B"]... [--empty Prop]... [--fields a,b] [--json]
  notion.py get <page_id>                        one row, all properties
  notion.py set <page_id> Prop=value ... [--append Notes="2026-12-04: ..."]
  notion.py create <db> Prop=value ...
  notion.py body <page_id> [--write file.md | --text "..."]   read or append page content
  notion.py pipeline [--json]                    open deals with contacts, emails and a Gmail query each
  notion.py assess --evidence file.json [--today YYYY-MM-DD]  apply rules.py to every open deal
  notion.py leads-applied                        leads marked Applied/Applying with no Application

<db> is applications, contacts, leads, calls or requests (or a raw database id).
Values: dates YYYY-MM-DD or ISO datetimes ("start..end" for a range); relations are comma-separated
page ids or Notion URLs; checkbox true/false; an empty value clears the property.
"""
import argparse, json, os, re, sys, urllib.request, urllib.error, datetime as dt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rules

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
API = "https://api.notion.com/v1"
VERSION = "2022-06-28"
DBS = {
    "applications": "302c8067-6aca-4a20-a42a-aa3ac379a036",
    "contacts": "f2df3145-9909-47d2-849b-e43759124f07",
    "leads": "803d05a6-f253-496f-be48-ac744dbe0cdb",
    "calls": "99e5d9fe-e0c4-4448-a7fe-b992b750a30a",
    "requests": "42c5f51d-5366-8178-af51-dbc34aa6f3e7",
}


# ---------- transport ----------
def token():
    t = os.environ.get("NOTION_TOKEN")
    if not t:
        path = os.path.join(ROOT, ".env")
        if os.path.exists(path):
            for line in open(path, encoding="utf-8", errors="replace"):
                m = re.match(r"\s*(?:export\s+)?NOTION_TOKEN\s*=\s*(.*)\s*$", line)
                if m:
                    t = m.group(1).strip().strip('"').strip("'")
    if not t:
        sys.exit("NOTION_TOKEN is not set. Locally: add NOTION_TOKEN=... to .env. Cloud: the Default "
                 "environment needs NOTION_TOKEN=network-secret plus a network secret for api.notion.com. "
                 "Stop and report this; do not look for the token elsewhere.")
    return t


# In the cloud, NOTION_TOKEN=network-secret: the real token is a claude.ai network secret and the
# environment's proxy adds the Authorization header to requests to api.notion.com.
PROXY_PLACEHOLDER = "network-secret"


def call(method, path, body=None):
    headers = {"Notion-Version": VERSION, "Content-Type": "application/json"}
    t = token()
    if t != PROXY_PLACEHOLDER:
        headers["Authorization"] = "Bearer " + t
    req = urllib.request.Request(API + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        msg = e.read().decode("utf-8", "replace")[:600]
        sys.exit("Notion API %s %s -> %s: %s" % (method, path.split("?")[0], e.code, msg))


def db_id(name):
    i = DBS.get(name, name)
    if i == "REQUESTS_DB_ID":
        sys.exit("The Requests database id is not set in notion.py yet.")
    return i


def page_id(s):
    m = re.search(r"([0-9a-f]{8})-?([0-9a-f]{4})-?([0-9a-f]{4})-?([0-9a-f]{4})-?([0-9a-f]{12})", s, re.I)
    if not m:
        sys.exit("Not a page id: %s" % s)
    return "-".join(m.groups()).lower()


# ---------- reading ----------
def plain(p):
    """A property value as plain data: text, a date string, a number, a list of ids."""
    t = p.get("type")
    v = p.get(t)
    if t in ("title", "rich_text"):
        return "".join(x.get("plain_text", "") for x in v or [])
    if t in ("select", "status"):
        return (v or {}).get("name", "")
    if t == "multi_select":
        return ", ".join(x["name"] for x in v or [])
    if t == "date":
        if not v:
            return ""
        return v["start"] + (".." + v["end"] if v.get("end") else "")
    if t == "relation":
        return [x["id"] for x in v or []]
    if t == "people":
        return ", ".join(x.get("name", x["id"]) for x in v or [])
    if t == "formula":
        return (v or {}).get((v or {}).get("type"), "")
    if t == "rollup":
        return json.dumps(v)[:200]
    if t == "unique_id":
        return "%s-%s" % ((v or {}).get("prefix") or "", (v or {}).get("number"))
    return v if v is not None else ""


def flat(page):
    row = {k: plain(v) for k, v in page["properties"].items()}
    row["id"] = page["id"]
    row["url"] = page.get("url", "")
    return row


def schema(db):
    return call("GET", "/databases/%s" % db_id(db))["properties"]


def query_all(db):
    out, cursor = [], None
    while True:
        body = {"page_size": 100}
        if cursor:
            body["start_cursor"] = cursor
        r = call("POST", "/databases/%s/query" % db_id(db), body)
        out += [flat(p) for p in r["results"]]
        if not r.get("has_more"):
            return out
        cursor = r["next_cursor"]


def _match(row, spec):
    prop, _, vals = spec.partition("=")
    want = [v.strip().lower() for v in vals.split("|")]
    have = row.get(prop.strip())
    if isinstance(have, list):
        return any(h.lower() in want for h in have)
    return str(have or "").strip().lower() in want


# ---------- writing ----------
def _text(s):
    s = s or ""
    return [{"type": "text", "text": {"content": s[i:i + 1900]}} for i in range(0, len(s), 1900)] or []


def encode(ptype, value, options=None):
    v = value.strip() if isinstance(value, str) else value
    if ptype == "title":
        return {"title": _text(v)}
    if ptype == "rich_text":
        return {"rich_text": _text(v)}
    if ptype == "number":
        return {"number": float(v) if v not in ("", None) else None}
    if ptype in ("select", "status"):
        return {ptype: {"name": v} if v else None}
    if ptype == "multi_select":
        return {"multi_select": [{"name": x.strip()} for x in v.split(",") if x.strip()]}
    if ptype == "date":
        if not v:
            return {"date": None}
        start, _, end = v.partition("..")
        return {"date": {"start": start, "end": end or None}}
    if ptype == "relation":
        return {"relation": [{"id": page_id(x)} for x in v.split(",") if x.strip()]}
    if ptype == "checkbox":
        return {"checkbox": str(v).lower() in ("true", "yes", "1", "__yes__")}
    if ptype in ("url", "email", "phone_number"):
        return {ptype: v or None}
    sys.exit("Writing a %s property is not supported." % ptype)


def build(types, pairs, current=None, appends=()):
    props = {}
    for pair in pairs:
        k, sep, v = pair.partition("=")
        if not sep or k not in types:
            sys.exit("Unknown property %r. Known: %s" % (k, ", ".join(sorted(types))))
        props[k] = encode(types[k], v)
    for pair in appends:
        k, _, v = pair.partition("=")
        if types.get(k) != "rich_text":
            sys.exit("--append works on text properties; %r is %s." % (k, types.get(k)))
        old = (current or {}).get(k) or ""
        props[k] = encode("rich_text", (old.rstrip() + "\n" + v).strip())
    return props


def guard_stage(current, props):
    """Rule: never move a Stage backwards, never touch closed rows (rules.py)."""
    if "Stage" not in props or not current:
        return
    old, new = current.get("Stage"), ((props["Stage"].get("status") or props["Stage"].get("select") or {}) or {}).get("name")
    if old in rules.CLOSED_STAGES:
        sys.exit("Refused: %s is %s; closed deals are never changed." % (current.get("Role") or current["id"], old))
    if new and new not in ("Stalled",) + rules.CLOSED_STAGES and old and old != new and not rules.moves_forward(old, new):
        sys.exit("Refused: Stage %s -> %s moves backwards. Only Stalled may move back to its real stage." % (old, new))


# ---------- commands ----------
def cmd_schema(a):
    for name, p in sorted(schema(a.db).items()):
        t = p["type"]
        extra = ""
        if t in ("select", "status", "multi_select"):
            extra = " [" + ", ".join(o["name"] for o in p[t].get("options", [])) + "]"
        if t == "relation":
            extra = " -> " + p["relation"]["database_id"]
        print("%s (%s)%s" % (name, t, extra))


def cmd_query(a):
    rows = [r for r in query_all(a.db)
            if all(_match(r, w) for w in a.where) and not any(_match(r, w) for w in a.exclude)
            and all(not r.get(e) for e in a.empty)]
    if a.fields:
        keep = ["id"] + [f.strip() for f in a.fields.split(",")]
        rows = [{k: r.get(k) for k in keep} for r in rows]
    if a.json:
        print(json.dumps(rows, indent=1, ensure_ascii=False))
    else:
        for r in rows:
            print(" | ".join("%s: %s" % (k, v) for k, v in r.items() if v not in ("", [], None) and k != "url"))
    print("(%d rows)" % len(rows), file=sys.stderr)


def cmd_get(a):
    print(json.dumps(flat(call("GET", "/pages/%s" % page_id(a.page))), indent=1, ensure_ascii=False))


def cmd_set(a):
    pid = page_id(a.page)
    page = call("GET", "/pages/%s" % pid)
    types = {k: v["type"] for k, v in page["properties"].items()}
    current = flat(page)
    props = build(types, a.pairs, current, a.append)
    guard_stage(current, props)
    r = call("PATCH", "/pages/%s" % pid, {"properties": props})
    print("updated %s (%s)" % (r["id"], ", ".join(props)))


def cmd_create(a):
    types = {k: v["type"] for k, v in schema(a.db).items()}
    props = build(types, a.pairs)
    r = call("POST", "/pages", {"parent": {"database_id": db_id(a.db)}, "properties": props})
    print("created %s %s" % (r["id"], r.get("url", "")))


def cmd_body(a):
    pid = page_id(a.page)
    if a.write or a.text:
        text = open(a.write, encoding="utf-8").read() if a.write else a.text
        blocks = []
        for para in re.split(r"\n\s*\n", text.strip()):
            kind = "paragraph"
            if para.startswith("## "):
                kind, para = "heading_2", para[3:]
            elif para.startswith("### "):
                kind, para = "heading_3", para[4:]
            blocks.append({"object": "block", "type": kind, kind: {"rich_text": _text(para)}})
        for i in range(0, len(blocks), 100):
            call("PATCH", "/blocks/%s/children" % pid, {"children": blocks[i:i + 100]})
        print("appended %d blocks to %s" % (len(blocks), pid))
        return
    cursor = None
    while True:
        r = call("GET", "/blocks/%s/children?page_size=100%s" % (pid, "&start_cursor=" + cursor if cursor else ""))
        for b in r["results"]:
            t = b["type"]
            print("".join(x.get("plain_text", "") for x in b.get(t, {}).get("rich_text", [])))
        if not r.get("has_more"):
            break
        cursor = r["next_cursor"]


def pipeline_rows():
    apps = [r for r in query_all("applications") if r.get("Stage") not in rules.CLOSED_STAGES]
    people = {r["id"]: r for r in query_all("contacts")}
    out = []
    for r in apps:
        cs = [people[c] for c in r.get("Contacts") or [] if c in people]
        emails = [c.get("Email") for c in cs if c.get("Email")]
        names = [c.get("Name") for c in cs if c.get("Name")]
        terms = ['from:%s OR to:%s' % (e, e) for e in emails] + (['"%s"' % r["Company"]] if r.get("Company") else [])
        out.append({"id": r["id"], "Company": r.get("Company"), "Role": r.get("Role"), "Stage": r.get("Stage"),
                    "Next step": r.get("Next step"), "Next step date": r.get("Next step date"),
                    "Last activity": r.get("Last activity"), "Applied": r.get("Applied"), "Notes": r.get("Notes"),
                    "contacts": [{"id": c["id"], "name": c.get("Name"), "email": c.get("Email"),
                                  "status": c.get("Status")} for c in cs],
                    "gmail_query": "(" + " OR ".join(terms) + ") newer_than:30d" if terms else "",
                    "calendar_terms": names + [r.get("Company") or ""]})
    return out


def cmd_pipeline(a):
    rows = pipeline_rows()
    if a.json:
        print(json.dumps(rows, indent=1, ensure_ascii=False))
        return
    for r in rows:
        print("%s | %s | %s | next: %s (%s) | last: %s | people: %s" % (
            r["Company"], r["Role"], r["Stage"], (r["Next step"] or "")[:80], r["Next step date"] or "-",
            r["Last activity"] or "-", ", ".join("%s <%s>" % (c["name"], c["email"] or "?") for c in r["contacts"]) or "none"))
    print("(%d open deals)" % len(rows), file=sys.stderr)


def cmd_assess(a):
    today = a.today or dt.date.today().isoformat()
    ev = json.load(open(a.evidence)) if a.evidence else {}
    res = []
    for r in pipeline_rows():
        verdict, detail = rules.assess(r, ev.get(r["id"], []), today)
        res.append({"id": r["id"], "Company": r["Company"], "Role": r["Role"], "Stage": r["Stage"],
                    "verdict": verdict, "detail": detail, "evidence": ev.get(r["id"], [])})
    print(json.dumps(res, indent=1, ensure_ascii=False))


def cmd_leads_applied(a):
    s = schema("leads")
    rel = [k for k, p in s.items() if p["type"] == "relation" and p["relation"]["database_id"].replace("-", "") == DBS["applications"].replace("-", "")]
    rows = [r for r in query_all("leads") if r.get("Status") in ("Applied", "Applying") and not any(r.get(k) for k in rel)]
    print(json.dumps([{k: r.get(k) for k in ("id", "Posting", "Company", "Status", "URL", "Found")} for r in rows], indent=1, ensure_ascii=False))
    print("(%d leads to move; relation property: %s)" % (len(rows), ", ".join(rel) or "none found"), file=sys.stderr)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("schema"); s.add_argument("db")
    q = sub.add_parser("query"); q.add_argument("db")
    q.add_argument("--where", action="append", default=[]); q.add_argument("--not", dest="exclude", action="append", default=[])
    q.add_argument("--empty", action="append", default=[]); q.add_argument("--fields"); q.add_argument("--json", action="store_true")
    g = sub.add_parser("get"); g.add_argument("page")
    st = sub.add_parser("set"); st.add_argument("page"); st.add_argument("pairs", nargs="*"); st.add_argument("--append", action="append", default=[])
    c = sub.add_parser("create"); c.add_argument("db"); c.add_argument("pairs", nargs="+")
    b = sub.add_parser("body"); b.add_argument("page"); b.add_argument("--write"); b.add_argument("--text")
    p = sub.add_parser("pipeline"); p.add_argument("--json", action="store_true")
    asx = sub.add_parser("assess"); asx.add_argument("--evidence"); asx.add_argument("--today")
    sub.add_parser("leads-applied")
    a = ap.parse_args()
    {"schema": cmd_schema, "query": cmd_query, "get": cmd_get, "set": cmd_set, "create": cmd_create,
     "body": cmd_body, "pipeline": cmd_pipeline, "assess": cmd_assess, "leads-applied": cmd_leads_applied}[a.cmd](a)


if __name__ == "__main__":
    main()
