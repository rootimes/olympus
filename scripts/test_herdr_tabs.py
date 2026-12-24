"""Exercise Hestia's read-only Herdr tab planner and the published project example."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import tomllib
import unittest


ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "hestia/scripts/herdr_tabs.py"
FEATURE = """[scenarios.feature]
description = "Add feature"
tabs = ["athena", "hephaestus", "hera"]
"""


def configure(repo, text):
    config = repo / ".olympus/herdr.toml"
    config.parent.mkdir(exist_ok=True)
    config.write_text(text, encoding="utf-8")


class HerdrTabsTests(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.repo = Path(work.name)
        (self.repo / ".git").mkdir()

    def snapshot(self):
        return {p: p.read_bytes() if p.is_file() else None for p in self.repo.rglob("*")}

    def invoke(self, *args, cwd=None, error=False):
        before = self.snapshot()
        result = subprocess.run(
            [sys.executable, "-B", CLI, *args], cwd=cwd or self.repo,
            capture_output=True, encoding="utf-8",
        )
        self.assertEqual(self.snapshot(), before)
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(result.stdout)
            self.assertTrue(result.stderr.strip())
            self.assertNotIn("Traceback", result.stderr)
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_list_published_scenarios(self):
        with (ROOT / ".olympus/herdr.toml").open("rb") as stream:
            example = tomllib.load(stream)
        listing = self.invoke("--repo", ROOT)
        self.assertEqual(listing, example)
        self.assertIn("feature", listing["scenarios"])
        self.assertIn("docs", listing["scenarios"])

    def test_direct_role_tabs_without_a_coordinator(self):
        configure(self.repo, '[scenarios.api]\ntabs = ["hephaestus", "hera"]')
        plan = self.invoke("api", "--existing", "hera", "--existing", "athena")
        self.assertEqual(plan, {"tabs": ["hephaestus", "hera"], "reuse": ["hera"],
                                "missing": ["hephaestus"]})

    def test_list_from_subdirectory(self):
        configure(self.repo, FEATURE)
        src = self.repo / "src/api"
        src.mkdir(parents=True)
        self.assertEqual(self.invoke(cwd=src), {"scenarios": {
            "feature": {"description": "Add feature", "tabs": ["athena", "hephaestus", "hera"]},
        }})

    def test_explicit_repository_has_its_own_feature_tabs(self):
        configure(self.repo, FEATURE)
        other = self.repo / "other project"
        other.mkdir()
        (other / ".git").touch()
        configure(other, '[scenarios.feature]\ntabs = ["hera"]')
        self.assertEqual(self.invoke("--repo", other, "feature"),
                         {"tabs": ["hera"], "reuse": [], "missing": ["hera"]})

    def test_merge_in_request_order_and_reuse_existing_tabs(self):
        configure(self.repo, FEATURE + '[scenarios.review]\ntabs = ["hera", "zeus"]')
        plan = self.invoke("review", "feature", "--existing", "athena", "--existing", "zhus",
                           "--existing", "notes", "--existing", "notes")
        self.assertEqual(plan, {
            "tabs": ["hera", "zeus", "athena", "hephaestus"],
            "reuse": ["zeus", "athena"],
            "missing": ["hera", "hephaestus"],
        })

    def test_missing_config_never_inherits_from_outside_repository(self):
        configure(self.repo, FEATURE)
        for name in ("nested", "worktree"):
            with self.subTest(name=name):
                repo = self.repo / name
                (repo / "src").mkdir(parents=True)
                marker = repo / ".git"
                if name == "nested":
                    marker.mkdir()
                else:
                    marker.write_text("gitdir: ../.git/worktrees/worktree\n", encoding="utf-8")
                self.assertIn("herdr.toml", self.invoke("feature", cwd=repo / "src", error=True))

    def test_unknown_scenario_rejects_whole_plan(self):
        configure(self.repo, FEATURE)
        self.assertIn("absent", self.invoke("feature", "absent", error=True))

    def test_duplicate_live_labels_include_legacy_alias(self):
        configure(self.repo, '[scenarios.review]\ntabs = ["zeus"]')
        for label in ("zeus", "zhus"):
            with self.subTest(label=label):
                self.invoke("review", "--existing", "zeus", "--existing", label, error=True)

    def test_reject_invalid_scenario_tables(self):
        for text in ("", '[scenarios." "]\ntabs = ["hera"]', '[scenarios.-bad]\ntabs = ["hera"]',
                     'command = "exit"\n' + FEATURE):
            with self.subTest(text=text):
                configure(self.repo, text)
                self.invoke(error=True)

    def test_reject_invalid_configuration(self):
        for body in ('tabs = [', 'tabs = []', 'tabs = "hera"', 'tabs = [1]', 'tabs = ["unknown"]',
                     'tabs = ["zhus"]', 'tabs = ["hera", "hera"]', 'tabs = ["hera"]\ncommand = "exit"',
                     'description = 42\ntabs = ["hera"]', 'description = "Missing tabs"'):
            with self.subTest(body=body):
                configure(self.repo, "[scenarios.feature]\n" + body)
                self.invoke("feature", error=True)


if __name__ == "__main__":
    unittest.main()
