#!/usr/bin/env python3
"""The skills catalog: one Notion page that lists every skill in .claude/skills/.

Built only from each SKILL.md's frontmatter (name, description, metadata needs / optional /
uses-skills / runs-in / reads / writes). The repo stays the source of truth; Notion is where the
skills are browsed. Rerun after any skill changes.

  python3 scripts/skills_catalog.py check    every skill declares reads and writes; exit 1 if not
  python3 scripts/skills_catalog.py render   write docs/skills.md (Notion-flavored markdown)
  python3 scripts/skills_catalog.py push     render, then replace the Notion page body over the
                                             REST API (needs NOTION_TOKEN, as notion.py does)
Locally without NOTION_TOKEN: render, then paste docs/skills.md into the page with the Notion MCP
(notion-update-page, replace_content). Standard library only (Python 3.9).
"""
import argparse, datetime, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SKILLS = os.path.join(ROOT, ".claude", "skills")
OUT = os.path.join(ROOT, "docs", "skills.md")
PAGE_ID = "4305f51d-5366-8127-94e3-d00911b7491d"   # Notion page "Skills" under Job Search (created 2026-12-08)

# Order and grouping follow CLAUDE.md.
GROUPS = [
    ("Knowledge layer", "Read by every workflow, edited rarely.",
     ["my-context", "interview-playbook", "scoring-rubric", "notion-crm", "humanizer"]),
    ("Workflows", "Run these from Claude Code in the job-search folder.",
     ["job-recommender", "warm-connections", "apply", "prep", "intake", "pipeline-review", "crm-sync", "linkedin-inbox"]),
    ("Scheduled and queue", "Cloud tasks run these on a schedule; they also run locally on request.",
     ["scout", "outbound", "weekly-prep", "weekly-recap", "requests"]),
]


def parse(path):
    lines = open(path, encoding="utf-8").read().splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    end = next(i for i, l in enumerate(lines[1:], 1) if l.strip() == "---")
    front = lines[1:end]
    s = {"name": os.path.basename(os.path.dirname(path)), "description": "", "meta": {}}
    i = 0
    while i < len(front):
        l = front[i]
        m = re.match(r"^name:\s*(\S+)", l)
        if m:
            s["name"] = m.group(1)
        m = re.match(r"^description:\s*(.*)$", l)
        if m:
            first = m.group(1).strip()
            parts = [] if first in (">", "|", ">-", "|-") else [first]
            while i + 1 < len(front) and (front[i + 1].startswith(" ") or not front[i + 1].strip()):
                i += 1
                parts.append(front[i].strip())
            s["description"] = " ".join(p for p in parts if p)
        if re.match(r"^metadata:\s*$", l):
            while i + 1 < len(front) and front[i + 1].startswith(" "):
                i += 1
                mm = re.match(r"^\s+([a-z-]+):\s*(.*)$", front[i])
                if mm:
                    s["meta"][mm.group(1)] = mm.group(2).strip().strip('"')
        i += 1
    return s


def read_all():
    out = {}
    for d in sorted(os.listdir(SKILLS)):
        p = os.path.join(SKILLS, d, "SKILL.md")
        if os.path.isfile(p):
            s = parse(p)
            if s:
                out[s["name"]] = s
    return out


def triggers(desc):
    """Quoted example phrases from the description, e.g. "prep me for [company]"."""
    return re.findall(r'"([^"]{3,80})"', desc)


def words(v):
    return [x for x in v.replace(",", " ").split() if x and x != "none"]


def entry(s):
    m = s["meta"]
    out = ["### " + s["name"], s["description"], ""]
    say = triggers(s["description"])
    how = "In Claude Code in the job-search folder, type /%s" % s["name"]
    if say:
        how += ", or say " + "; ".join('"%s"' % t for t in say[:4])
    out.append("- How to run it: " + how + ".")
    out.append("- Reads: " + m.get("reads", "not declared") + ".")
    out.append("- Writes: " + m.get("writes", "not declared") + ".")
    if words(m.get("uses-skills", "")):
        out.append("- Uses skills: " + ", ".join(words(m["uses-skills"])) + ".")
    need = words(m.get("needs", ""))
    opt = words(m.get("optional", ""))
    out.append("- Integrations: " + (", ".join(need) if need else "none")
               + ("; optional: " + ", ".join(opt) if opt else "") + ".")
    out.append("- Runs in: " + (", ".join(words(m.get("runs-in", ""))) or "local") + ".")
    out.append("- Source: .claude/skills/%s/SKILL.md" % s["name"])
    out.append("")
    return out


def render(skills):
    today = datetime.date.today().isoformat()
    lines = [
        "Generated %s by scripts/skills_catalog.py from each skill's frontmatter. Do not edit this page "
        "by hand: change the skill in the repo and rerun the script." % today,
        "",
        "Every skill lives in the git repo under .claude/skills/. Run one from Claude Code in the "
        "job-search folder, or file a row in the Requests database and the hourly task runs it. Nothing "
        "here sends an email or a message; drafts wait for Emmet.",
        "",
    ]
    placed = set()
    for title, blurb, names in GROUPS:
        lines += ["## " + title, blurb, ""]
        for n in names:
            if n in skills:
                lines += entry(skills[n])
                placed.add(n)
    rest = [n for n in skills if n not in placed]
    if rest:
        lines += ["## Other", ""]
        for n in rest:
            lines += entry(skills[n])
    md = "\n".join(lines).rstrip() + "\n"
    # File names in code formatting, or Notion turns SKILL.md into a link to http://SKILL.md.
    return re.sub(r"(?<![`\w/.])((?:[\w.<>-]+/)*[\w-]+\.(?:md|py|json))(?![`\w])", r"`\1`", md)


def check(skills):
    bad = [n for n, s in skills.items() if not s["meta"].get("reads") or not s["meta"].get("writes")]
    for n in bad:
        print("missing reads or writes in metadata: %s" % n)
    print("%d skills, %d missing reads/writes" % (len(skills), len(bad)))
    return 1 if bad else 0


# ---------- push over the REST API (cloud, or locally with NOTION_TOKEN) ----------
def _rt(text):
    out = []
    for n, part in enumerate(re.split(r"`", text)):
        for i in range(0, len(part), 1900):
            out.append({"type": "text", "text": {"content": part[i:i + 1900]},
                        "annotations": {"code": n % 2 == 1}})
    return out


def to_blocks(md):
    blocks = []
    for l in md.splitlines():
        if not l.strip():
            continue
        if l.startswith("### "):
            blocks.append({"type": "heading_3", "heading_3": {"rich_text": _rt(l[4:])}})
        elif l.startswith("## "):
            blocks.append({"type": "heading_2", "heading_2": {"rich_text": _rt(l[3:])}})
        elif l.startswith("- "):
            blocks.append({"type": "bulleted_list_item", "bulleted_list_item": {"rich_text": _rt(l[2:])}})
        else:
            blocks.append({"type": "paragraph", "paragraph": {"rich_text": _rt(l)}})
    return blocks


def _children(notion, pid):
    out, cursor = [], None
    while True:
        q = "/blocks/%s/children?page_size=100" % pid + ("&start_cursor=" + cursor if cursor else "")
        r = notion.call("GET", q)
        out += r["results"]
        if not r.get("has_more"):
            return out
        cursor = r["next_cursor"]


def _replace_body(notion, pid, blocks, keep_child_pages=False):
    for b in _children(notion, pid):
        if keep_child_pages and b["type"] == "child_page":
            continue
        notion.call("DELETE", "/blocks/" + b["id"])
    for i in range(0, len(blocks), 100):
        notion.call("PATCH", "/blocks/%s/children" % pid, {"children": blocks[i:i + 100]})


def _code_block(text):
    rich = [{"type": "text", "text": {"content": text[i:i + 1900]}} for i in range(0, len(text), 1900)]
    out = []
    for i in range(0, len(rich), 100):   # 100 rich-text items per block
        out.append({"type": "code", "code": {"language": "markdown", "rich_text": rich[i:i + 100]}})
    return out


def render_index(skills):
    """Body of the main Skills page: what it is, then one line per skill by group.
    The skill pages themselves sit above this text as sub-pages."""
    lines = [
        "Generated by `scripts/skills_catalog.py` from each skill's frontmatter. Do not edit by hand: "
        "change the skill in the repo and the autosync hook rebuilds these pages.",
        "Each sub-page above is one skill: what it does, how to run it, what it reads and writes, and "
        "the full skill file. Run a skill from Claude Code in the job-search folder, or from the Ask "
        "Claude table on the Job Search page. Nothing here sends an email or a message.",
    ]
    for title, blurb, names in GROUPS:
        lines += ["## " + title, blurb]
        for n in names:
            if n in skills:
                first = re.split(r"(?<=[.:])\s", skills[n]["description"], 1)[0].rstrip(":.")
                lines.append("- %s: %s." % (n, first))
    md = "\n".join(lines) + "\n"
    return re.sub(r"(?<![`\w/.])((?:[\w.<>-]+/)*[\w-]+\.(?:md|py|json))(?![`\w])", r"`\1`", md)


def push(md, skills):
    sys.path.insert(0, os.path.join(SKILLS, "notion-crm", "scripts"))
    import notion  # noqa: E402  (token handling and transport live there)
    import time
    raw = notion.call

    def call(*a, **k):                     # notion.call exits on any HTTP error; retry rate limits
        for wait in (2, 5, 10, 20, 40):
            try:
                return raw(*a, **k)
            except SystemExit as e:
                if "429" not in str(e):
                    raise
                time.sleep(wait)
        return raw(*a, **k)
    notion.call = call
    pid = notion.page_id(PAGE_ID)
    existing = {b["child_page"]["title"]: b["id"] for b in _children(notion, pid) if b["type"] == "child_page"}
    order = [n for _, _, names in GROUPS for n in names if n in skills] + \
            [n for n in skills if n not in {x for _, _, ns in GROUPS for x in ns}]
    made = 0
    for n in order:
        s = skills[n]
        body = "\n".join(entry(s)[1:])          # drop the "### name" heading; the page title is the name
        body = re.sub(r"(?<![`\w/.])((?:[\w.<>-]+/)*[\w-]+\.(?:md|py|json))(?![`\w])", r"`\1`", body)
        blocks = to_blocks(body)
        blocks.append({"type": "heading_2", "heading_2": {"rich_text": _rt("Full skill file")}})
        blocks += _code_block(open(os.path.join(SKILLS, n, "SKILL.md"), encoding="utf-8").read())
        if n in existing:
            _replace_body(notion, existing[n], blocks)
        else:
            notion.call("POST", "/pages", {"parent": {"page_id": pid},
                                           "properties": {"title": {"title": [{"text": {"content": n}}]}},
                                           "children": blocks[:100]})
            made += 1
            # a skill file long enough for more than 100 blocks is appended on the next push
    for title, bid in existing.items():
        if title not in skills:
            notion.call("DELETE", "/blocks/" + bid)   # skill removed from the repo: trash its page
    _replace_body(notion, pid, to_blocks(render_index(skills)), keep_child_pages=True)
    print("pushed %d skill pages (%d new) under %s" % (len(order), made, pid))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "render", "push"])
    a = ap.parse_args()
    skills = read_all()
    if a.cmd == "check":
        sys.exit(check(skills))
    md = render(skills)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(md)
    print("wrote %s (%d skills)" % (os.path.relpath(OUT, ROOT), len(skills)))
    rc = check(skills)
    if a.cmd == "push":
        push(md, skills)
    sys.exit(rc)


if __name__ == "__main__":
    main()
