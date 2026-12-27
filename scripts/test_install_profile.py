"""Regression checks for team discovery, role boundaries and interrupted refreshes."""
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import tomllib
import unittest


ROOT = Path(__file__).resolve().parents[1]
# An independent expectation for the CLI output, including shared skills.
PAIRS = {
    "athena": {"nike"}, "zeus": {"clio", "calliope"}, "apollo": {"pythia"},
    "artemis": {"orion"}, "hephaestus": {"talos"}, "aphrodite": {"aglaia"},
    "hera": {"argus"}, "ares": {"phobos"}, "poseidon": {"triton"},
    "dionysus": {"silenus"}, "hermes": {"iris"},
}
EXECUTORS = set().union(*PAIRS.values())
ENTRIES = set(PAIRS) | {"demeter", "hestia"}
PROFILES = ENTRIES | EXECUTORS
DEVELOPMENT = PROFILES - {"dionysus", "silenus", "hermes", "iris", "demeter", "hestia"}


def scope(name):
    return DEVELOPMENT if name == "athena" else {name} | PAIRS.get(name, set())


def source_skills(name):
    return {f"{member}:{path.parent.name}" for member in scope(name)
            for path in (ROOT / member / "skills").rglob("SKILL.md")}


def links(page):
    destinations = re.findall(r"\]\(([^)#?]+)", page.read_text(encoding="utf-8"))
    return [(page.parent / path).resolve() for path in destinations if "://" not in path]


class CatalogTests(unittest.TestCase):
    def test_shared_rules_apply_once_to_direct_and_delegated_roles(self):
        installer = runpy.run_path(str(ROOT / "scripts/install-profile.py"))
        rules = installer["shared_instructions"]()
        self.assertEqual(re.findall(r"^(\d+)\. ", rules, re.MULTILINE), ["1", "2", "3", "4"])
        for name in PROFILES:
            with self.subTest(role=name):
                source = tomllib.loads((ROOT / name / "profile.toml").read_text(encoding="utf-8"))
                self.assertNotIn(rules, source["developer_instructions"])
                expected = source["developer_instructions"].strip() + "\n\n" + rules
                direct = tomllib.loads(installer["named_profile"](name))
                child = tomllib.loads(installer["role_instructions"](name))
                self.assertEqual(direct["developer_instructions"], expected)
                self.assertEqual(child, {"developer_instructions": expected})
                self.assertEqual({key.split("@")[0] for key, plugin in direct["plugins"].items()
                                  if plugin["enabled"]}, scope(name))

    def test_one_primary_action_for_each_shared_operation(self):
        # The owner can use each executor action directly, without a local copy.
        for owner, executors in PAIRS.items():
            primary = {p.parent.name for p in (ROOT / owner / "skills/actions").glob("*/SKILL.md")}
            source = tomllib.loads((ROOT / owner / "profile.toml").read_text(encoding="utf-8"))
            routes = set(re.findall(r"\b[a-z]+:[\w-]+", source["developer_instructions"]))
            for executor in executors:
                actions = {p.parent.name for p in (ROOT / executor / "skills/actions").glob("*/SKILL.md")}
                with self.subTest(owner=owner, executor=executor):
                    self.assertTrue(primary.isdisjoint(actions))
                    self.assertLessEqual({f"{executor}:{name}" for name in actions}, routes)
                primary.update(actions)

        # Protect the handoffs that can otherwise cause duplicate work.
        handoffs = {
            "athena:deliver-change": {"athena:plan-delivery", "nike:check-delivery"},
            "zeus:govern-wiki": {"calliope:write-technical-docs", "calliope:verify-technical-docs", "clio:record-history"},
            "demeter:generate-article": {"demeter:create-blog", "demeter:build-blog",
                                         "demeter:render-markdown", "demeter:compile-article"},
            "hermes:plan-publication": {"iris:publish-post"},
            "hermes:market-product": {"hermes:draft-marketing-copy"},
            "poseidon:plan-recovery": {"triton:verify-restore"},
            "hera:test-change": {"argus:write-tests", "argus:run-tests"},
            "argus:write-tests": {"argus:run-tests"},
        }
        for skill, targets in handoffs.items():
            owner, name = skill.split(":")
            path, = (ROOT / owner / "skills").glob(f"*/{name}/SKILL.md")
            with self.subTest(skill=skill):
                refs = set(re.findall(r"`([a-z]+:[\w-]+)`", path.read_text(encoding="utf-8")))
                self.assertLessEqual(targets, refs)
                for target in targets:
                    provider, action = target.split(":")
                    self.assertTrue((ROOT / provider / "skills/actions" / action / "SKILL.md").is_file())

    def test_help_lists_only_domain_profiles_and_bulk_install(self):
        command = [sys.executable, str(ROOT / "scripts/install-profile.py")]
        help_text = subprocess.check_output([*command, "--help"], encoding="utf-8")
        self.assertEqual(set(re.findall(r"\b[a-z]+\b", help_text)) & PROFILES, ENTRIES)
        self.assertIn("olympus", help_text)
        invalid = subprocess.run([*command, "unknown"], capture_output=True, encoding="utf-8")
        self.assertEqual(invalid.returncode, 2)
        self.assertFalse(set(re.findall(r"\b[a-z]+\b", invalid.stderr)) & EXECUTORS)

    def test_demeter_is_a_standalone_blog_profile(self):
        installer = runpy.run_path(str(ROOT / "scripts/install-profile.py"))
        self.assertEqual(installer["members"]("demeter"), ("demeter",))
        self.assertNotIn("demeter", installer["members"]("athena"))
        self.assertIn("demeter", installer["members"]("olympus"))
        self.assertEqual(source_skills("demeter"), {
            "demeter:create-blog", "demeter:build-blog", "demeter:generate-article",
            "demeter:research-topic", "demeter:draft-article",
            "demeter:render-markdown", "demeter:compile-article",
        })
        # Only the flow chooses whether to initialize and then build.
        for action, other in [("create-blog", "build-blog"), ("build-blog", "create-blog")]:
            page = ROOT / "demeter/skills/actions" / action / "SKILL.md"
            self.assertNotIn(f"demeter:{other}", page.read_text(encoding="utf-8"))

    def test_unknown_executor_is_rejected_before_install(self):
        with TemporaryDirectory() as directory:
            home = Path(directory) / "codex"
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts/install-profile.py"), "persephone", "--codex-home", str(home)],
                capture_output=True, encoding="utf-8",
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("Unknown profile", result.stderr)
            self.assertFalse(home.exists())

    def test_source_catalog_and_references(self):
        registry = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
        self.assertCountEqual([p["name"] for p in registry["plugins"]], PROFILES)
        for plugin in registry["plugins"]:
            self.assertEqual(plugin["source"]["path"], f"./{plugin['name']}/.build")
        self.assertEqual({p.parent.name for p in ROOT.glob("*/profile.toml")}, PROFILES)
        skills = {name: list((ROOT / name / "skills").rglob("SKILL.md")) for name in PROFILES}
        for name, entries in skills.items():
            with self.subTest(role=name):
                self.assertTrue(entries)
                manifest = json.loads((ROOT / name / "plugin.json").read_text(encoding="utf-8"))
                plugin = json.loads((ROOT / name / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
                self.assertEqual(manifest["name"], name)
                for key in ("name", "version", "description"):
                    self.assertEqual(manifest[key], plugin[key])
                config = tomllib.loads((ROOT / name / "profile.toml").read_text(encoding="utf-8"))
                self.assertTrue(config["plugins"][f"{name}@olympus"]["enabled"])
                self.assertTrue(config["developer_instructions"].startswith(f"You are {name.title()}"))
                catalog = {f"{owner}:{p.parent.name}" for owner in scope(name) for p in skills[owner]}
                for path in entries:
                    text = path.read_text(encoding="utf-8")
                    self.assertIn(f"\nname: {path.parent.name}\n", text)
                    kind = re.search(r"^  olympus-type: (flow|action)$", text, re.MULTILINE)
                    self.assertIsNotNone(kind, path)
                    expected = ROOT / name / "skills" / (kind[1] + "s")
                    self.assertEqual(path.parent.parent, expected)
                    references = set(re.findall(r"`([a-z]+:[\w-]+)`", text))
                    self.assertLessEqual(references, catalog)
                references = set(re.findall(r"\b\w+:[\w-]+", config["developer_instructions"]))
                self.assertLessEqual(references, catalog)
                self.assertLessEqual({f"{name}:{path.parent.name}" for path in entries}, references)

    def test_flow_decisions_and_skill_acceptance(self):
        for path in ROOT.glob("*/skills/**/SKILL.md"):
            with self.subTest(skill=path.relative_to(ROOT)):
                text = path.read_text(encoding="utf-8")
                # A named section needs actual content before the next heading.
                sections = re.split(r"^## (.+)$", text, flags=re.MULTILINE)
                headings = sections[1::2]
                body = dict(zip(headings, sections[2::2]))
                self.assertEqual(headings.count("交付與驗收"), 1)
                self.assertTrue(body["交付與驗收"].strip())
                flow = path.parent.parent.name == "flows"
                self.assertEqual(headings.count("階段與判斷"), int(flow))
                if flow:
                    self.assertLess(headings.index("階段與判斷"), headings.index("交付與驗收"))
                    self.assertTrue(body["階段與判斷"].strip())

    def test_shared_guides_use_current_paths(self):
        for page in (ROOT / "README.md", ROOT / "principle/README.md", *ROOT.glob("docs/*.md")):
            for target in links(page):
                with self.subTest(guide=page.name, target=target):
                    self.assertTrue(target.is_relative_to(ROOT) and target.exists())

    def test_role_guides_and_resources(self):
        for name in PROFILES:
            with self.subTest(role=name):
                role = ROOT / name
                guide = role / "README.md"
                skills = set((role / "skills").rglob("SKILL.md"))
                self.assertEqual({p for p in links(guide) if p.name == "SKILL.md"}, skills)
                self.assertTrue(all(p.exists() for p in links(guide)))
                resources = {p for folder in ("references", "skills", "templates")
                             for p in (role / folder).rglob("*.md")} - skills
                catalog = source_skills(name)
                targets = []
                for page in skills | resources:
                    for target in links(page):
                        self.assertTrue(target.is_relative_to(role) and target.exists(), (page, target))
                        targets.append(target)
                    refs = re.findall(r"`([a-z]+:[\w-]+)`", page.read_text(encoding="utf-8"))
                    self.assertLessEqual(set(refs), catalog, page)
                self.assertFalse(resources - set(targets), name)
                for doc in (role / "references").glob("*.md"):
                    self.assertGreaterEqual(targets.count(doc), 2, doc)

    def test_build_includes_shared_assets_and_preserves_prior_build_on_failure(self):
        build = runpy.run_path(str(ROOT / "scripts/install-profile.py"))["build"]
        with TemporaryDirectory() as directory:
            role = Path(directory).resolve()
            for folder in (".codex-plugin", "references", "scripts/__pycache__", "templates",
                           "skills/actions/create", "skills/flows/plan"):
                (role / folder).mkdir(parents=True)
            for file in ("plugin.json", ".codex-plugin/plugin.json", "references/note.md",
                         "scripts/tool.py", "scripts/__pycache__/tool.pyc", "templates/example.md",
                         "skills/actions/create/SKILL.md", "private.config.toml"):
                (role / file).touch()
            page = role / "skills/flows/plan/SKILL.md"
            source = ("[note](../../../references/note.md#section) [tool](../../../scripts/tool.py) "
                      "[example](../../../templates/example.md) [create](../../actions/create/SKILL.md)")
            page.write_text(source, encoding="utf-8")
            build(role)
            self.assertEqual(page.read_text(encoding="utf-8"), source)
            package = role / ".build"
            installed = package / "skills/plan/SKILL.md"
            self.assertEqual(links(installed), [
                package / file for file in ("references/note.md", "scripts/tool.py",
                                            "templates/example.md", "skills/create/SKILL.md")])
            self.assertTrue(all(path.is_file() for path in links(installed)))
            self.assertFalse((package / "private.config.toml").exists())
            self.assertFalse((package / "scripts/__pycache__").exists())
            previous = installed.read_bytes()
            page.write_text("[missing](../../../references/missing.md)", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "missing plugin resource"):
                build(role)
            self.assertEqual(installed.read_bytes(), previous)

    def test_engineering_guide_covers_each_skill_under_its_owner(self):
        guide = ROOT / "docs/engineering-skills.md"
        areas, owners, linked = set(), set(), set()
        for row in guide.read_text(encoding="utf-8").splitlines():
            if not row.startswith("| ") or "](" not in row:
                continue
            area, owner, request, criteria, actions = (cell.strip() for cell in row.strip("|").split("|"))
            owner = owner.strip("`")
            self.assertIn(owner, ENTRIES)
            self.assertTrue(request and criteria)
            owners.add(owner)
            number = area.split()[0]
            if number.isdigit():
                areas.add(int(number))
                self.assertIn(owner, DEVELOPMENT | {"hestia"})
            links = re.findall(r"\]\(([^)]+/SKILL\.md)\)", actions)
            self.assertTrue(links, row)
            for link in links:
                path = (guide.parent / link).resolve()
                self.assertTrue(path.is_file(), link)
                self.assertIn(path.relative_to(ROOT).parts[0], {owner} | PAIRS.get(owner, set()), row)
                linked.add(path)
        self.assertEqual(areas, set(range(1, 19)))
        self.assertEqual(owners, ENTRIES)
        self.assertEqual(linked, set(ROOT.glob("*/skills/**/SKILL.md")))

    def test_each_owner_references_a_skill_that_requests_its_subagents(self):
        # Some CLI modes require an applicable skill to request delegation explicitly.
        for owner, executors in PAIRS.items():
            with self.subTest(owner=owner):
                profile = tomllib.loads((ROOT / owner / "profile.toml").read_text(encoding="utf-8"))
                instructions = profile["developer_instructions"]
                routes = set()
                for path in (ROOT / owner / "skills").rglob("SKILL.md"):
                    if f"{owner}:{path.parent.name}" in instructions:
                        for line in path.read_text(encoding="utf-8").splitlines():
                            if "`agent_type`" in line:
                                routes.update(re.findall(r"`([a-z]+)`", line))
                self.assertEqual(routes, executors)


@unittest.skipUnless(shutil.which("codex"), "Codex CLI required")
class TeamInstallTests(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.home = Path(work.name).resolve() / "codex home"
        self.home.mkdir()
        self.config = self.home / "config.toml"

    def install(self, name="athena", check=True, refresh=False):
        command = [sys.executable, str(ROOT / "scripts/install-profile.py"), name, "--codex-home", str(self.home)]
        if refresh:
            command.append("--refresh-profiles")
        result = subprocess.run(command, cwd=self.home.parent, capture_output=True, encoding="utf-8")
        if check:
            self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def codex(self, *arguments):
        result = subprocess.run(
            [shutil.which("codex"), *arguments], cwd=self.home.parent,
            env=dict(os.environ, CODEX_HOME=str(self.home)),
            capture_output=True, encoding="utf-8", check=True, timeout=60,
        )
        return json.loads(result.stdout)

    def skill_names(self, name):
        prompt = json.dumps(self.codex("--profile", name, "debug", "prompt-input"))
        self.assertIn(f"You are {name.title()}", prompt)
        return set(re.findall(r"- (\w+:[\w-]+): \(file:", prompt))

    def visible_skills(self, name):
        return {skill.split(":")[0] for skill in self.skill_names(name)}

    def enabled_servers(self, name):
        servers = self.codex("--profile", name, "mcp", "list", "--json")
        return {server["name"] for server in servers if server["enabled"]}

    def profiles(self):
        return {file.name.removesuffix(".config.toml") for file in self.home.glob("*.config.toml")}

    def test_development_only(self):
        self.install()
        self.assertEqual(self.profiles(), DEVELOPMENT & ENTRIES)
        profile = tomllib.loads((self.home / "athena.config.toml").read_text(encoding="utf-8"))
        self.assertEqual(set(profile["agents"]), DEVELOPMENT - {"athena"})
        cache = self.home / "plugins/cache/olympus"
        self.assertEqual({path.name for path in cache.iterdir()}, DEVELOPMENT)
        skills = {name: set((cache / name).glob("*/skills/*/SKILL.md")) for name in DEVELOPMENT}
        self.assertEqual({p.parent.name for p in skills["athena"]},
                         {"deliver-change", "work-items",
                          "create-dev-ticket", "assign-task", "plan-delivery", "integrate-changes"})
        self.assertNotIn("hestia", profile["agents"])
        self.assertFalse(profile["plugins"]["hestia@olympus"]["enabled"])
        self.assertEqual({p.parent.name for p in skills["zeus"]},
                         {"define-rules", "govern-wiki"})
        self.assertEqual({p.parent.name for p in skills["calliope"]},
                         {"write-technical-docs", "verify-technical-docs"})
        docs = next(p.parent for p in skills["calliope"] if p.parent.name == "write-technical-docs")
        self.assertTrue((docs / "templates/spec-draft.md").is_file())
        metrics = next(p.parent for p in skills["nike"] if p.parent.name == "measure-delivery")
        self.assertTrue((metrics / "scripts/delivery_metrics.py").is_file())
        self.assertEqual({p.parent.name for p in skills["apollo"]},
                         {"collect-user-stories", "discover-specs"})
        self.assertEqual({p.parent.name for p in skills["pythia"]}, {"find-specs"})
        self.assertEqual({p.parent.name for p in skills["artemis"]}, {"hunt-practices"})
        self.assertEqual({p.parent.name for p in skills["talos"]},
                         {"implement-change", "build-application"})
        self.assertEqual({p.parent.name for p in skills["argus"]},
                         {"write-tests", "run-tests"})
        self.assertEqual({p.parent.name for p in skills["poseidon"]},
                         {"plan-iac", "manage-deployment", "prepare-maintenance-notice",
                          "plan-recovery", "respond-to-incident"})
        self.assertEqual({p.parent.name for p in skills["triton"]},
                         {"check-environment", "execute-iac", "configure-pipeline", "deploy-release", "verify-restore"})
        code_skills = {p.parent.name for p in skills["hephaestus"]}
        self.assertEqual(code_skills, {"analyze-source-code", "review-change", "design-code-architecture"})
        all_paths = set().union(*skills.values())
        rules = runpy.run_path(str(ROOT / "scripts/install-profile.py"))["shared_instructions"]()
        base = json.dumps(self.codex("debug", "prompt-input"))
        team = json.dumps(self.codex("--profile", "athena", "debug", "prompt-input"))
        self.assertIn(json.dumps(rules)[1:-1], team)
        self.assertNotIn(json.dumps(rules)[1:-1], base)
        for name, paths in skills.items():
            with self.subTest(role=name):
                self.assertTrue(paths)
                for path in paths:
                    label = f"{name}:{path.parent.name}: (file:"
                    self.assertIn(label, team)
                    self.assertNotIn(label, base)
                source = tomllib.loads((ROOT / name / "profile.toml").read_text(encoding="utf-8"))
                role = profile
                if name != "athena":
                    agent = profile["agents"][name]
                    self.assertIn(agent["description"], team)
                    role = tomllib.loads((self.home / agent["config_file"]).read_text(encoding="utf-8"))
                    disabled = {Path(rule["path"]) for rule in role["skills"]["config"] if not rule["enabled"]}
                    allowed = set().union(*(skills[member] for member in scope(name)))
                    self.assertEqual(disabled, all_paths - allowed)
                self.assertEqual(role["developer_instructions"], source["developer_instructions"].strip() + "\n\n" + rules)
        self.assertNotIn("athena_plane", self.enabled_servers("athena"))
        self.assertFalse(self.enabled_servers("zeus") & {"plane", "athena_plane"})
        self.assertEqual(self.visible_skills("hera"), {"hera", "argus"})

    def test_innovation_and_public_relations_have_separate_skills(self):
        self.install("dionysus")
        self.assertEqual(self.profiles(), {"dionysus"})
        self.install("hermes")
        self.assertEqual(self.profiles(), {"dionysus", "hermes"})
        self.assertEqual(self.skill_names("dionysus"), {
            "dionysus:explore-alternatives", "silenus:generate-variants",
        })
        self.assertEqual(self.skill_names("hermes"), {
            "hermes:manage-public-relations", "hermes:analyze-feedback",
            "hermes:market-product", "hermes:draft-marketing-copy",
            "hermes:plan-publication", "iris:publish-post",
        })

    def test_bulk_installs_owner_profiles_with_internal_agents(self):
        self.config.write_text('[plugins."hermes@olympus"]\nenabled = true\n', encoding="utf-8")
        self.install("hera")
        self.assertEqual(self.profiles(), {"hera"})
        self.assertEqual(self.visible_skills("hera"), {"hera", "argus"})
        hera = self.home / "hera.config.toml"
        original = hera.read_bytes()
        result = self.install("olympus")
        for entry in ("hephaestus", "athena", "hestia"):
            self.assertIn(f"codex --profile {entry}", result.stdout)
        self.assertFalse(set(re.findall(r"\b[a-z]+\b", result.stdout)) & EXECUTORS)
        self.assertEqual(hera.read_bytes(), original)
        self.assertEqual(self.profiles(), ENTRIES)
        cache = self.home / "plugins/cache/olympus"
        self.assertEqual({path.name for path in cache.iterdir()}, PROFILES)
        for name in PROFILES:
            package, = (cache / name).iterdir()
            for page in package.rglob("*.md"):
                for target in links(page):
                    self.assertTrue(target.is_relative_to(package) and target.exists(), (page, target))
        athena, = (cache / "athena").iterdir()
        for path in (".mcp.json", "mcp.json", "scripts/plane_mcp.py", "references/plane-api-v1.md"):
            self.assertTrue((athena / path).is_file(), path)
        self.assertFalse((athena / "athena.config.toml").exists())
        self.assertFalse((athena / "scripts/install_plugin.py").exists())
        workflow = athena / "skills/deliver-change/SKILL.md"
        hestia, = (cache / "hestia").iterdir()
        tabs = hestia / "skills/olympus-herdr-tab/SKILL.md"
        sessions = hestia / "skills/herdr-multi-agent/SKILL.md"
        self.assertIn(tabs, links(sessions))
        self.assertEqual(self.skill_names("hestia"), {"hestia:olympus-herdr-tab", "hestia:herdr-multi-agent"})
        self.assertEqual(self.skill_names("demeter"), source_skills("demeter"))
        self.assertNotIn("demeter", self.visible_skills("athena"))
        demeter, = (cache / "demeter").iterdir()
        self.assertFalse((demeter / "scripts/setup.py").exists())
        self.assertTrue((demeter / "scripts/demeter_core/renderer.py").is_file())
        project = self.home.parent / "example blog"
        subprocess.run(
            [sys.executable, str(demeter / "skills/create-blog/scripts/create_blog.py"),
             str(project), "--build"],
            env=dict(os.environ, CODEX_HOME=str(self.home)), check=True, capture_output=True,
        )
        for lang in ("zh-TW", "en-US"):
            self.assertTrue((project / "static" / lang / "index.html").is_file())
            self.assertTrue((project / "static" / lang / "rss.xml").is_file())
        self.assertIn("Code ICU", (project / "README.md").read_text(encoding="utf-8"))
        self.assertFalse((project / "static/.env").exists())
        # An installed startup can initialize in place and rebuild without repeating setup.
        workdir = self.home.parent / "in-place"
        workdir.mkdir()
        for answers in ("全部用預設\n", ""):
            subprocess.run([sys.executable, str(demeter / "scripts/start.py"), "--build-only"],
                           input=answers, encoding="utf-8", cwd=workdir, capture_output=True, check=True,
                           env=dict(os.environ, CODEX_HOME=str(self.home), PYTHONUTF8="1", PYTHONIOENCODING="utf-8"))
            self.assertTrue((workdir / "static/index.html").is_file())
            self.assertEqual(json.loads((workdir / "blog.json").read_text(encoding="utf-8"))["title"], workdir.name)
        # The standalone actions also work with the flattened plugin and no blog project.
        article = self.home.parent / "article"
        article.mkdir()
        (article / "source.md").write_text("# Example\n\nSample body.\n", encoding="utf-8")
        for action, source, output in (("render-markdown", "source.md", "html"),
                                       ("compile-article", "html", "static")):
            entry = demeter / "skills" / action / "scripts" / (action.replace("-", "_") + ".py")
            subprocess.run([sys.executable, str(entry), source, "--output", output], cwd=article,
                           env=dict(os.environ, CODEX_HOME=str(self.home)), check=True, capture_output=True)
            self.assertIn("Sample body.", (article / output / "index.html").read_text(encoding="utf-8"))
        self.assertNotIn("hestia", self.visible_skills("athena"))
        self.assertEqual(self.visible_skills("hephaestus"), {"hephaestus", "talos"})
        self.assertIn(hestia / "scripts/herdr_tabs.py", links(tabs))
        self.assertFalse((athena / "scripts/herdr_tabs.py").exists())
        self.assertFalse((hestia / ".olympus/herdr.toml").exists())
        self.assertIn(athena / "references/routing.md", links(workflow))
        convention = tabs.parent / "references/tabs.md"
        self.assertIn(convention, links(tabs))
        self.assertIn("| `docs` | `zeus` |", convention.read_text(encoding="utf-8"))
        self.assertTrue((self.home / "zeus.config.toml").is_file())
        rules = runpy.run_path(str(ROOT / "scripts/install-profile.py"))["shared_instructions"]()
        for name in ENTRIES:
            config = tomllib.loads((self.home / f"{name}.config.toml").read_text(encoding="utf-8"))
            self.assertEqual(config["developer_instructions"].count(rules), 1, name)
        for role, executors in PAIRS.items():
            with self.subTest(role=role):
                self.assertEqual(self.skill_names(role), source_skills(role))
                config = tomllib.loads((self.home / f"{role}.config.toml").read_text(encoding="utf-8"))
                instructions = config["developer_instructions"]
                self.assertIn("agent_type", instructions)
                self.assertIn("solo", instructions)
                self.assertLessEqual(executors, set(re.findall(r"\b[a-z]+\b", instructions)))
                self.assertEqual(set(config["agents"]), scope(role) - {role})
                for name, agent in config["agents"].items():
                    path = self.home / agent["config_file"]
                    self.assertTrue(path.is_relative_to(self.home / "olympus/roles"))
                    child = tomllib.loads(path.read_text(encoding="utf-8"))
                    self.assertTrue(child["developer_instructions"].startswith(f"You are {name.title()}"))
                    self.assertEqual(child["developer_instructions"].count(rules), 1, name)
                    self.assertNotIn("agents", child)
                    disabled = {Path(rule["path"]) for rule in child["skills"]["config"] if not rule["enabled"]}
                    expected = {p for member in scope(role) - scope(name)
                                for p in (cache / member).glob("*/skills/*/SKILL.md")}
                    self.assertEqual(disabled, expected)

    def test_plane_installer_also_sets_up_development(self):
        self.config.write_text('[mcp_servers.plane]\ncommand = "python"\n', encoding="utf-8")
        self.install()
        active = self.enabled_servers("athena")
        self.assertIn("plane", active)
        self.assertNotIn("athena_plane", active)
        self.assertFalse(self.enabled_servers("zeus") & {"plane", "athena_plane"})
        subprocess.run(
            [sys.executable, str(ROOT / "athena/scripts/install_plugin.py"), "--codex-home", str(self.home)],
            cwd=self.home.parent, capture_output=True, check=True,
        )
        self.assertEqual(self.visible_skills("athena"), DEVELOPMENT)
        self.install()
        active = self.enabled_servers("athena")
        self.assertIn("athena_plane", active)
        self.assertNotIn("plane", active)
        self.assertFalse(self.enabled_servers("zeus") & {"plane", "athena_plane"})
        config = tomllib.loads(self.config.read_text(encoding="utf-8"))
        self.assertFalse(config["mcp_servers"]["plane"]["enabled"])
        self.assertEqual(config["mcp_servers"]["plane"]["command"], "python")

    def test_executors_install_independently_without_plane(self):
        self.config.write_text(
            '[mcp_servers.plane]\nurl = "http://127.0.0.1:9/mcp"\n'
            '[mcp_servers.athena_plane]\ncommand = "python"\n'
            '[mcp_servers.docs]\ncommand = "python"\n',
            encoding="utf-8",
        )
        for role in (*sorted(EXECUTORS), "zeus", "hestia"):
            with self.subTest(role=role):
                self.install(role)
                self.assertEqual(self.skill_names(role), source_skills(role))
                self.assertEqual(self.enabled_servers(role), {"docs"})
                self.assertFalse((self.home / "athena.config.toml").exists())
        self.assertEqual(self.profiles(), EXECUTORS | {"zeus", "hestia"})
        base = self.codex("mcp", "list", "--json")
        self.assertEqual({s["name"] for s in base if s["enabled"]}, {"plane", "athena_plane", "docs"})

    def test_installed_controller_uses_the_target_project(self):
        self.install("hestia")
        self.assertEqual(self.profiles(), {"hestia"})
        self.assertEqual(self.skill_names("hestia"), source_skills("hestia"))
        config = tomllib.loads((self.home / "hestia.config.toml").read_text(encoding="utf-8"))
        self.assertNotIn("agents", config)
        controller, = (self.home / "plugins/cache/olympus/hestia").iterdir()
        project = self.home.parent / "target project"
        (project / ".olympus").mkdir(parents=True)
        (project / ".git").mkdir()
        (project / ".olympus/herdr.toml").write_text(
            '[scenarios.feature]\ntabs = ["hera", "zeus"]\n', encoding="utf-8",
        )
        result = subprocess.run(
            [sys.executable, str(controller / "scripts/herdr_tabs.py"), "feature", "--existing", "hera"],
            cwd=project, capture_output=True, encoding="utf-8", check=True,
        )
        self.assertEqual(json.loads(result.stdout), {
            "tabs": ["hera", "zeus"], "reuse": ["hera"], "missing": ["zeus"],
        })

    def test_refresh_existing_profile_is_opt_in(self):
        profile = self.home / "talos.config.toml"
        profile.write_text("# custom\n", encoding="utf-8")
        self.install("hephaestus")
        self.assertEqual(profile.read_text(encoding="utf-8"), "# custom\n")
        self.install("hephaestus", refresh=True)
        self.assertEqual(self.visible_skills("talos"), {"talos"})
        saved = list((self.home / "backups").glob("*/talos.config.toml"))
        self.assertEqual([p.read_text(encoding="utf-8") for p in saved], ["# custom\n"])
        self.install("olympus", refresh=True)
        self.assertEqual(self.profiles(), ENTRIES | {"talos"})

    def test_failed_refresh_restores_prior_packages_and_settings(self):
        self.config.write_text('[plugins."hera@olympus"]\nenabled = true\n', encoding="utf-8")
        self.install()
        original = self.config.read_bytes()
        self.assertTrue(tomllib.loads(original.decode())["plugins"]["hera@olympus"]["enabled"])
        cache = self.home / "plugins/cache/olympus"
        skill = next((cache / "athena").glob("*/skills/deliver-change/SKILL.md"))
        skill.write_text("prior cached version", encoding="utf-8")
        # A directory in place of the last config file forces a late publish failure.
        profile = self.home / "athena.config.toml"
        profile.rename(self.home / "saved.toml")
        profile.mkdir()
        result = self.install(check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unexpected destination type", result.stderr)
        self.assertTrue(profile.is_dir())
        self.assertEqual(skill.read_text(encoding="utf-8"), "prior cached version")
        self.assertEqual(self.config.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
