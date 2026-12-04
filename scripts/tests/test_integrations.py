"""Run from the repo root: python3 scripts/tests/test_integrations.py"""
import json, os, re, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
REGISTRY = os.path.join(ROOT, "docs", "integrations.json")
SKILLS = os.path.join(ROOT, ".claude", "skills")


class Registry(unittest.TestCase):
    def test_registry_is_complete(self):
        reg = json.load(open(REGISTRY, encoding="utf-8"))
        for iid, i in reg["integrations"].items():
            self.assertRegex(iid, r"^[a-z0-9]+(-[a-z0-9]+)*$")
            for key in ("what", "where", "cloud", "patterns"):
                self.assertIn(key, i, "%s lacks %s" % (iid, key))
        for name, t in reg["tasks"].items():
            self.assertTrue(os.path.isdir(os.path.join(SKILLS, t["skill"])), "%s: no skill %s" % (name, t["skill"]))
        raw = open(REGISTRY, encoding="utf-8").read()
        self.assertIsNone(re.search(r"ntn_|sk-|secret_[A-Za-z0-9]{10}", raw), "registry holds a secret value")


if __name__ == "__main__":
    unittest.main(verbosity=1)
