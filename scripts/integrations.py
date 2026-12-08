#!/usr/bin/env python3
"""Which skill needs which integration, and can it run in a cloud task.

Each .claude/skills/<name>/SKILL.md declares its needs in frontmatter:
    metadata:
      needs: notion-api gmail          # required integration ids, or none
      optional: google-calendar        # used when present
      uses-skills: notion-crm          # skills it runs; their needs count as its own
      runs-in: local cloud
docs/integrations.json defines every integration id and every cloud task.

  python3 scripts/integrations.py check    findings; exit 1 on any error
  python3 scripts/integrations.py render   write docs/integrations.md, then check
  python3 scripts/integrations.py hook     render; print a systemMessage if check fails; always exit 0
Standard library only (Python 3.9).
"""
import argparse, datetime, difflib, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SKILLS = os.path.join(ROOT, ".claude", "skills")
REGISTRY = os.path.join(ROOT, "docs", "integrations.json")
OUT = os.path.join(ROOT, "docs", "integrations.md")
WRONG_ACCOUNT = "NOT the job-search account"
FIELDS = {"needs": "needs", "optional": "optional", "uses-skills": "uses_skills", "runs-in": "runs_in"}
PLACES = ("local", "cloud")
OTHER_KEYS = ("version", "reads", "writes")          # metadata keys other tools use; anything else is a typo


# ---------- reading ----------
def parse_skill(text, path):
    lines = text.splitlines()
    end = next((i for i, l in enumerate(lines[1:], 1) if l.strip() == "---"), 0) if lines and lines[0].strip() == "---" else 0
    front, body = lines[1:end], "\n".join(lines[end + 1:])
    s = {"name": os.path.basename(os.path.dirname(path)) or path, "path": path, "text": body, "has_metadata": False,
         "needs": [], "optional": [], "uses_skills": [], "runs_in": [], "bad_keys": []}
    in_meta = False
    for l in front:
        m = re.match(r"^name:\s*(\S+)", l)
        if m:
            s["name"] = m.group(1)
        if re.match(r"^metadata:\s*$", l):
            in_meta = True
            continue
        if in_meta:
            if l and not l[0].isspace():
                in_meta = False
                continue
            m = re.match(r"^\s+([a-z-]+):\s*(.*)$", l)
            if m and m.group(1) not in FIELDS and m.group(1) not in OTHER_KEYS:
                s["bad_keys"].append(m.group(1))
            if m and m.group(1) in FIELDS:
                s["has_metadata"] = s["has_metadata"] or m.group(1) in ("needs", "runs-in")
                s[FIELDS[m.group(1)]] = [v for v in m.group(2).replace(",", " ").split() if v != "none"]
    return s


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def read_skill(path):
    return parse_skill(_read(path), path)


def read_skills(folder=SKILLS):
    out = {}
    for d in sorted(os.listdir(folder)):
        p = os.path.join(folder, d, "SKILL.md")
        if os.path.isfile(p):
            s = read_skill(p)
            out[s["name"]] = s
    return out


def load_registry(path=REGISTRY):
    return json.loads(_read(path))


# ---------- logic ----------
def paths(name, skills):
    """Every integration reachable from a skill, with the first chain of skills that leads to it.
    Returns ({id: chain} required, {id: chain} optional, visit order)."""
    req, opt, order, queue, seen = {}, {}, [], [(name, [name])], set()
    while queue:
        cur, chain = queue.pop(0)
        if cur in seen or cur not in skills:
            continue
        seen.add(cur)
        order.append(cur)
        for i in skills[cur]["needs"]:
            req.setdefault(i, chain)
        for i in skills[cur]["optional"]:
            opt.setdefault(i, chain)
        queue += [(u, chain + [u]) for u in skills[cur]["uses_skills"]]
    return req, {k: v for k, v in opt.items() if k not in req}, order


def closure(name, skills):
    req, opt, order = paths(name, skills)
    return set(req), set(opt), order


def check(skills, reg):
    known = reg["integrations"]
    out = []
    for name, s in sorted(skills.items()):
        if not s["has_metadata"]:
            out.append(("error", name, "no metadata block"))
            continue
        for k in s["bad_keys"]:
            hint = difflib.get_close_matches(k, list(FIELDS), n=1)
            out.append(("error", name, "unknown metadata key %r%s" % (k, " (did you mean %s?)" % hint[0] if hint else "")))
        if not s["runs_in"]:
            out.append(("error", name, "runs-in is missing; write local, cloud or both"))
        for i in s["needs"] + s["optional"]:
            if i not in known:
                hint = difflib.get_close_matches(i, list(known), n=1)
                out.append(("error", name, "unknown integration %r%s" % (i, " (did you mean %s?)" % hint[0] if hint else "")))
        for u in s["uses_skills"]:
            if u not in skills:
                out.append(("error", name, "uses-skills names %r, which is not a skill" % u))
        for r in s["runs_in"]:
            if r not in PLACES:
                out.append(("error", name, "runs-in %r is not one of %s" % (r, ", ".join(PLACES))))
        req, opt, _ = paths(name, skills)
        if "cloud" in s["runs_in"]:
            local = [i for i in req if i in known and not known[i].get("cloud")]
            if local:
                out.append(("error", name, "runs-in says cloud, but it needs %s, which a cloud task cannot reach (make it optional or drop cloud)" % ", ".join(sorted(local))))
        declared = set(req) | set(opt)
        for iid, i in known.items():
            if iid in declared:
                continue
            hit = next((p for p in i.get("patterns", []) if re.search(p, s["text"], re.I)), None)
            if hit:
                out.append(("warning", name, "mentions %s (matches %r) but does not declare it" % (iid, hit)))
    for tname, t in sorted(reg.get("tasks", {}).items()):
        where = "task %s" % tname
        if t["skill"] not in skills:
            out.append(("error", where, "runs skill %r, which does not exist" % t["skill"]))
            continue
        req, _, _ = paths(t["skill"], skills)
        attached = set(t.get("connectors", []))
        for iid, chain in sorted(req.items()):
            i = known.get(iid)
            if not i:
                continue
            if not i.get("cloud"):
                out.append(("error", where, "%s needs %s, which a cloud task cannot reach" % (" -> ".join(chain), iid)))
            elif i.get("connector") and i["connector"] not in attached:
                out.append(("error", where, "attach connector %s (%s, needed by %s)" % (i["connector"], iid, " -> ".join(chain))))
        for c in sorted(attached):
            for iid, i in known.items():
                if i.get("connector") == c and WRONG_ACCOUNT in (i.get("account") or ""):
                    out.append(("warning", where, "attaches %s, signed into %s" % (c, i["account"])))
    return out


def render(skills, reg):
    known = reg["integrations"]
    used = [i for i in known if any(i in s["needs"] or i in s["optional"] for s in skills.values())]
    findings = check(skills, reg)
    L = ["# Integrations: which skill needs what",
         "",
         "Generated by scripts/integrations.py on %s. Do not edit; edit the `metadata` block in a"
         " SKILL.md or docs/integrations.json, then run `python3 scripts/integrations.py render`." % datetime.date.today().isoformat(),
         "",
         "x = needs, o = optional. Needs of the skills a skill uses are not repeated in its row.",
         "",
         "| Skill | " + " | ".join(used) + " | uses skills | runs in |",
         "|---|" + "---|" * (len(used) + 2)]
    for name, s in sorted(skills.items()):
        cells = ["x" if i in s["needs"] else "o" if i in s["optional"] else "" for i in used]
        L.append("| %s | %s | %s | %s |" % (name, " | ".join(cells), " ".join(s["uses_skills"]), " ".join(s["runs_in"]) or "?"))
    L += ["", "## Integrations", "",
          "| Id | What | Where | Account | Cloud task can reach | Secret | Note |", "|---|---|---|---|---|---|---|"]
    for iid, i in known.items():
        cloud = ("yes, attach %s" % i["connector"]) if i.get("cloud") and i.get("connector") else ("yes" if i.get("cloud") else "no")
        L.append("| %s | %s | %s | %s | %s | %s | %s |" % (iid, i.get("what", ""), i.get("where", ""), i.get("account", ""),
                                                           cloud, i.get("secret", ""), i.get("note", "")))
    L += ["", "## Cloud tasks", "", "| Task | Skill | Connectors | Status | Check |", "|---|---|---|---|---|"]
    for tname, t in reg.get("tasks", {}).items():
        errs = [m for lvl, w, m in findings if w == "task %s" % tname and lvl == "error"]
        L.append("| %s | %s | %s | %s | %s |" % (tname, t["skill"], ", ".join(t.get("connectors", [])) or "none",
                                                  t.get("status", ""), errs[0] if errs else "ok"))
    L += ["", "## Findings", ""]
    L += ["- %s, %s: %s" % (lvl, w, m) for lvl, w, m in findings] or ["- none"]
    return "\n".join(L) + "\n"


# ---------- CLI ----------
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("check", "render", "hook"))
    ap.add_argument("--skills", default=SKILLS)
    ap.add_argument("--registry", default=REGISTRY)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    if a.cmd == "hook":
        try:
            return run(a)
        except Exception as e:  # a hook warns and never blocks the commit
            print(json.dumps({"systemMessage": "integrations hook crashed: %s: %s" % (type(e).__name__, str(e)[:200])}))
            return 0
    return run(a)


def run(a):
    skills, reg = read_skills(a.skills), load_registry(a.registry)
    findings = check(skills, reg)
    errs = [f for f in findings if f[0] == "error"]
    if a.cmd in ("render", "hook"):
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(render(skills, reg))
    if a.cmd == "hook":
        if errs:
            print(json.dumps({"systemMessage": "integrations check failed (%d errors): run python3 scripts/integrations.py check" % len(errs)}))
        return 0
    for lvl, w, m in findings:
        print("%-7s %s: %s" % (lvl.upper(), w, m))
    print("%d errors, %d warnings" % (len(errs), len(findings) - len(errs)), file=sys.stderr)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
