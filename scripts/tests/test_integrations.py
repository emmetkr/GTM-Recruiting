"""Run from the repo root: python3 scripts/tests/test_integrations.py"""
import json, os, re, sys, unittest


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
REGISTRY = os.path.join(ROOT, "docs", "integrations.json")
SKILLS = os.path.join(ROOT, ".claude", "skills")


class Registry(unittest.TestCase):
    def test_registry_is_complete(self):
        reg = json.loads(read(REGISTRY))
        for iid, i in reg["integrations"].items():
            self.assertRegex(iid, r"^[a-z0-9]+(-[a-z0-9]+)*$")
            for key in ("what", "where", "cloud", "patterns"):
                self.assertIn(key, i, "%s lacks %s" % (iid, key))
        for name, t in reg["tasks"].items():
            self.assertTrue(os.path.isdir(os.path.join(SKILLS, t["skill"])), "%s: no skill %s" % (name, t["skill"]))
        raw = read(REGISTRY)
        self.assertIsNone(re.search(r"ntn_|sk-|secret_[A-Za-z0-9]{10}", raw), "registry holds a secret value")


sys.path.insert(0, os.path.join(ROOT, "scripts"))


def skill(name, needs="none", optional="", uses="", runs="local cloud", body="", meta=True):
    m = ("metadata:\n  needs: %s\n  optional: %s\n  uses-skills: %s\n  runs-in: %s\n" % (needs, optional, uses, runs)) if meta else ""
    return "---\nname: %s\ndescription: >\n  A folded\n  description.\n%s---\n\n# %s\n%s\n" % (name, m, name, body)


REG = {"integrations": {
    "gmail": {"what": "", "where": "", "cloud": True, "connector": "Gmail", "patterns": ["gmail"]},
    "web": {"what": "", "where": "", "cloud": True, "patterns": ["web ?search"]},
    "linkedin-export": {"what": "", "where": "", "cloud": False, "patterns": ["connections\\.csv"]},
    "clay": {"what": "", "where": "", "cloud": False, "patterns": ["clay (searches|routines)"]},
    "google-calendar": {"what": "", "where": "", "cloud": True, "connector": "Google_Calendar",
                        "account": "emmet@kartel.ai, NOT the job-search account", "patterns": ["calendar"]}},
    "tasks": {}}


def load(*texts):
    import integrations as I
    out = {}
    for t in texts:
        s = I.parse_skill(t, "fixture")
        out[s["name"]] = s
    return out


def errors(findings):
    return [f for f in findings if f[0] == "error"]


def warnings(findings):
    return [f for f in findings if f[0] == "warning"]


class Checker(unittest.TestCase):
    def setUp(self):
        import integrations
        self.I = integrations

    def test_read_skill_parses_folded_frontmatter(self):
        s = load(skill("a", needs="gmail web", optional="clay", uses="b", runs="local"))["a"]
        self.assertEqual((s["needs"], s["optional"], s["uses_skills"], s["runs_in"], s["has_metadata"]),
                         (["gmail", "web"], ["clay"], ["b"], ["local"], True))

    def test_missing_metadata_is_error(self):
        f = self.I.check(load(skill("bare", meta=False)), REG)
        self.assertIn(("error", "bare", "no metadata block"), f)

    def test_metadata_without_needs_is_error(self):
        text = "---\nname: versioned\ndescription: x\nmetadata:\n  version: \"4.0.0\"\n---\n\n# v\n"
        f = self.I.check(load(text), REG)
        self.assertIn(("error", "versioned", "no metadata block"), f)

    def test_unknown_metadata_key_is_error(self):
        text = "---\nname: k\ndescription: x\nmetadata:\n  need: linkedin-export\n  runs-in: local cloud\n---\n\n# k\n"
        e = errors(self.I.check(load(text), REG))
        self.assertEqual(len(e), 1)
        self.assertIn("'need'", e[0][2])
        self.assertIn("needs", e[0][2])

    def test_missing_runs_in_is_error(self):
        text = "---\nname: r\ndescription: x\nmetadata:\n  needs: gmail\n---\n\n# r\ngmail\n"
        e = errors(self.I.check(load(text), REG))
        self.assertEqual(len(e), 1)
        self.assertIn("runs-in", e[0][2])

    def test_unknown_id_suggests(self):
        e = errors(self.I.check(load(skill("typo", needs="gmial")), REG))
        self.assertEqual(len(e), 1)
        self.assertIn("gmail", e[0][2])

    def test_cycle_terminates(self):
        sk = load(skill("a", needs="web", uses="b"), skill("b", needs="gmail", uses="a"))
        needs, optional, chain = self.I.closure("a", sk)
        self.assertEqual(needs, {"web", "gmail"})
        self.assertEqual(chain, ["a", "b"])

    def test_keyword_hit_is_warning_only(self):
        f = self.I.check(load(skill("companies", body="Watchlist: Clay, Notion, Linear.")), REG)
        self.assertEqual(f, [])
        f = self.I.check(load(skill("cmd", body="Run clay searches query-mode create.")), REG)
        self.assertEqual(errors(f), [])
        self.assertEqual(len(warnings(f)), 1)
        self.assertIn("clay", warnings(f)[0][2])

    def test_cloud_task_needs_local_integration(self):
        reg = dict(REG, tasks={"T": {"skill": "outer", "connectors": [], "status": ""}})
        f = self.I.check(load(skill("outer", uses="inner"), skill("inner", needs="linkedin-export", runs="local")), reg)
        msgs = [m for lvl, where, m in errors(f) if where == "task T"]
        self.assertEqual(len(msgs), 1)
        self.assertIn("outer -> inner", msgs[0])
        self.assertIn("linkedin-export", msgs[0])
        f = self.I.check(load(skill("outer", uses="inner"), skill("inner", optional="linkedin-export")), reg)
        self.assertEqual(errors(f), [])

    def test_cloud_task_missing_connector(self):
        reg = dict(REG, tasks={"T": {"skill": "mailer", "connectors": [], "status": ""}})
        e = errors(self.I.check(load(skill("mailer", needs="gmail", body="gmail")), reg))
        self.assertEqual(len(e), 1)
        self.assertIn("Gmail", e[0][2])

    def test_wrong_account_warns(self):
        reg = dict(REG, tasks={"T": {"skill": "cal", "connectors": ["Google_Calendar"], "status": ""}})
        w = warnings(self.I.check(load(skill("cal", optional="google-calendar", body="calendar")), reg))
        self.assertEqual(len(w), 1)
        self.assertIn("NOT the job-search account", w[0][2])

    def test_runs_in_cloud_contradiction(self):
        e = errors(self.I.check(load(skill("local-only", needs="linkedin-export", runs="local cloud", body="connections.csv")), REG))
        self.assertEqual(len(e), 1)
        self.assertIn("runs-in", e[0][2])

    def test_unknown_skill_in_uses(self):
        e = errors(self.I.check(load(skill("a", uses="ghost")), REG))
        self.assertIn("ghost", e[0][2])

    def test_render_has_every_skill_and_integration(self):
        sk = load(skill("a", needs="gmail", optional="web", body="gmail web search"), skill("b"))
        md = self.I.render(sk, REG)
        self.assertIn("| a |", md)
        self.assertIn("| b |", md)
        self.assertIn("gmail", md.splitlines()[[i for i, l in enumerate(md.splitlines()) if l.startswith("| Skill")][0]])
        self.assertIn("Generated by scripts/integrations.py", md)

    def test_hook_warns_never_blocks(self):
        import subprocess, tempfile
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, "skills", "bare"))
        write(os.path.join(d, "skills", "bare", "SKILL.md"), skill("bare", meta=False))
        write(os.path.join(d, "reg.json"), json.dumps(REG))
        cmd = [sys.executable, os.path.join(ROOT, "scripts", "integrations.py"), "hook",
               "--skills", os.path.join(d, "skills"), "--registry", os.path.join(d, "reg.json"), "--out", os.path.join(d, "out.md")]
        r = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertTrue(json.loads(r.stdout)["systemMessage"].startswith("integrations check failed"))
        write(os.path.join(d, "skills", "bare", "SKILL.md"), skill("bare"))
        r = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_hook_survives_broken_registry(self):
        import subprocess, tempfile
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, "skills", "a"))
        write(os.path.join(d, "skills", "a", "SKILL.md"), skill("a"))
        write(os.path.join(d, "reg.json"), '{"integrations": {')
        cmd = [sys.executable, os.path.join(ROOT, "scripts", "integrations.py"), "hook",
               "--skills", os.path.join(d, "skills"), "--registry", os.path.join(d, "reg.json"), "--out", os.path.join(d, "out.md")]
        r = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertTrue(json.loads(r.stdout)["systemMessage"].startswith("integrations hook crashed"))


if __name__ == "__main__":
    unittest.main(verbosity=1)
