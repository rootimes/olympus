"""Install Olympus domain profiles with their execution agents."""
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import posixpath
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import tomllib
import venv


ROOT = Path(__file__).resolve().parents[1]
# A domain owner can use every skill of its executors. The reverse never applies.
EXECUTORS = {
    "athena": ("nike",),
    "zeus": ("clio", "calliope"),
    "apollo": ("pythia",),
    "artemis": ("orion",),
    "hephaestus": ("talos",),
    "aphrodite": ("aglaia",),
    "hera": ("argus",),
    "ares": ("phobos",),
    "poseidon": ("triton",),
    "dionysus": ("silenus",),
    "hermes": ("iris",),
}
# Blogging and workspace control each have a standalone profile.
ENTRIES = (*EXECUTORS, "demeter", "hestia")
STANDALONE = ("dionysus", "hermes", "demeter", "hestia")
PROFILES = tuple(name for owner in ENTRIES for name in (owner, *EXECUTORS.get(owner, ())))
DEVELOPMENT = tuple(name for owner in ENTRIES if owner not in STANDALONE
                    for name in (owner, *EXECUTORS.get(owner, ())))
BUILD_MARKER = ".olympus-generated"


def members(name):
    if name == "olympus":
        return PROFILES
    if name == "athena":
        return DEVELOPMENT
    return (name, *EXECUTORS.get(name, ()))


def packaged_path(path):
    """Codex discovers skills one level below skills/ in the installed plugin."""
    if path.startswith(("skills/actions/", "skills/flows/")):
        return "skills/" + path.split("/", 2)[2]
    return path


def copy_resources(profile, source, staging):
    """Keep Markdown links valid when skills move up one directory."""
    target = staging / packaged_path(source.relative_to(profile).as_posix())
    omitted = ["__pycache__", "*.pyc"]
    # Compatibility installers depend on the source checkout, not the installed plugin.
    installers = {"athena": "install_plugin.py", "demeter": "setup.py"}
    if source == profile / "scripts" and profile.name in installers:
        omitted.append(installers[profile.name])
    ignore = shutil.ignore_patterns(*omitted)
    shutil.copytree(source, target, ignore=ignore)
    for page in target.rglob("*.md"):
        original = (source / page.relative_to(target)).parent.relative_to(profile)
        installed = page.parent.relative_to(staging)

        def replace(match):
            path = posixpath.normpath(posixpath.join(original.as_posix(), match[0]))
            if path == ".." or path.startswith("../") or not (profile / path).exists():
                raise ValueError(f"{profile.name}/{original}: missing plugin resource {match[0]}")
            return posixpath.relpath(packaged_path(path), installed.as_posix())

        content = page.read_text(encoding="utf-8")
        updated = re.sub(r"(?<=\]\()\.\./[^)#?]+", replace, content)
        if updated != content:
            page.write_text(updated, encoding="utf-8")


def build(profile):
    skills = sorted(profile.glob("skills/*/*/SKILL.md"))
    names = [entry.parent.name for entry in skills]
    if not names or len(names) != len(set(names)):
        raise ValueError(f"{profile.name}: expected nonempty and unique skill names.")
    output = profile / ".build"
    if output.is_symlink() or output.resolve() != output:
        raise ValueError(f"{profile.name}: the build folder must be local to the profile.")
    old_demeter = profile.name == "demeter" and (output / ".demeter-generated").is_file()
    if output.exists() and not (output / BUILD_MARKER).is_file() and not old_demeter:
        raise ValueError(f"{profile.name}: the existing .build folder has no Olympus build marker.")

    with TemporaryDirectory(prefix=".build-", dir=profile) as directory:
        staging = Path(directory) / "plugin"
        staging.mkdir()
        (staging / BUILD_MARKER).write_text(profile.name + "\n", encoding="utf-8")
        shutil.copy2(profile / "plugin.json", staging / "plugin.json")
        shutil.copytree(profile / ".codex-plugin", staging / ".codex-plugin")
        for file in (".mcp.json", "mcp.json"):
            if (profile / file).is_file():
                shutil.copy2(profile / file, staging / file)
        for folder in ("references", "templates", "scripts"):
            if (profile / folder).is_dir():
                copy_resources(profile, profile / folder, staging)
        for entry in skills:
            copy_resources(profile, entry.parent, staging)

        previous = Path(directory) / "previous"
        if output.exists():
            output.rename(previous)
        try:
            staging.rename(output)
        except OSError:
            if previous.exists() and not output.exists():
                previous.rename(output)
            raise
    return names


def disable_section(content, section):
    heading = re.search(r"(?m)^\[" + re.escape(section) + r"\][ \t]*(?:#.*)?$", content)
    if heading:
        remainder = content[heading.end():]
        next_section = re.search(r"(?m)^[ \t]*\[", remainder)
        end = heading.end() + next_section.start() if next_section else len(content)
        body = content[heading.end():end]
        pattern = r"(?m)^([ \t]*enabled[ \t]*=[ \t]*)(true|false)([ \t]*(?:#.*)?)$"
        body, count = re.subn(pattern, r"\g<1>false\g<3>", body)
        if not count:
            body = "\nenabled = false" + body
        updated = content[:heading.end()] + body + content[end:]
    else:
        updated = content.rstrip() + f"\n\n[{section}]\nenabled = false\n"
    tomllib.loads(updated)
    return updated


def toml_string(value):
    return json.dumps(str(value), ensure_ascii=False)


def disable_skills(paths):
    return "".join(
        f"\n[[skills.config]]\npath = {toml_string(path)}\nenabled = false\n"
        for path in paths
    )


def shared_instructions():
    """The marked section is the sole source for the rules installed with every role."""
    guide = (ROOT / "principle/README.md").read_text(encoding="utf-8")
    start, end = "<!-- olympus-shared-start -->", "<!-- olympus-shared-end -->"
    rules = guide.partition(start)[2].partition(end)[0].strip()
    if (guide.count(start) != 1 or guide.count(end) != 1 or guide.index(start) > guide.index(end)
            or re.findall(r"^(\d+)\. ", rules, re.MULTILINE) != ["1", "2", "3", "4"]):
        raise ValueError("Expected four shared rules in principle/README.md.")
    return rules


def role_instructions(name):
    source = ROOT / name / "profile.toml"
    instructions = tomllib.loads(source.read_text(encoding="utf-8"))["developer_instructions"]
    combined = instructions.strip() + "\n\n" + shared_instructions()
    return f"developer_instructions = {toml_string(combined)}\n"


def named_profile(name, global_servers=()):
    """Scope Olympus plugins and global Plane connections to the selected role."""
    source = ROOT / name / "profile.toml"
    profile = source.read_text(encoding="utf-8")
    declared = tomllib.loads(profile)["plugins"]
    # Keep all role-specific tables and comments. Use the same instructions as a child agent.
    profile, replaced = re.subn(
        r'(?ms)^developer_instructions\s*=\s*""".*?"""[ \t]*$',
        lambda _: role_instructions(name).rstrip(), profile,
    )
    if replaced != 1:
        raise ValueError(f"{name}: expected one multiline developer_instructions field.")
    for other in PROFILES:
        if f"{other}@olympus" not in declared:
            enabled = "true" if other in members(name) else "false"
            profile += f'\n[plugins."{other}@olympus"]\nenabled = {enabled}\n'

    if name == "zeus" or name not in EXECUTORS:
        # A server override needs an existing transport in the base config.
        for server in ("plane", "athena_plane"):
            if server in global_servers:
                profile += f"\n[mcp_servers.{server}]\nenabled = false\n"

    legacy = ROOT / ".codex" / "skills"
    links = [legacy / path.parent.name / "SKILL.md" for path in (ROOT / "athena/skills").glob("*/*/SKILL.md")]
    # Old Windows reparse points may no longer resolve after a skill moves.
    return profile + disable_skills(path for path in links if os.path.isfile(path))


def profile_files(home, owner, skills, global_servers, use_bundled_plane):
    """Use a separate set of skill exclusions for each parent session."""
    files = {}
    profile = named_profile(owner, global_servers)
    if owner == "athena":
        profile += '\n[plugins."athena@olympus".mcp_servers.athena_plane]\n'
        profile += f"enabled = {str(use_bundled_plane).lower()}\n"
    group = members(owner)
    directory = "olympus/roles" if owner == "athena" else f"olympus/roles/{owner}"
    for name in group[1:]:
        manifest = json.loads((ROOT / name / "plugin.json").read_text(encoding="utf-8"))
        role_file = f"{directory}/{name}.toml"
        allowed = members(name)
        other_skills = [path for role in group if role not in allowed for path in skills[role]]
        files[role_file] = role_instructions(name) + disable_skills(other_skills)
        # The CLI resolves agents before it has a base path for merged MCP overrides.
        profile += (
            f'\n[agents.{name}]\n'
            f'description = {toml_string(manifest["description"])}\n'
            f'config_file = {toml_string(home / role_file)}\n'
        )

    files[f"{owner}.config.toml"] = profile
    return files


def stage_plugins(name, plugins, home, staging):
    """Use the CLI's installed paths, translating them to the final Codex home."""
    codex = shutil.which("codex")
    if not codex:
        raise ValueError("Codex CLI must be on PATH.")
    environment = dict(os.environ, CODEX_HOME=str(staging))
    subprocess.run(
        [codex, "plugin", "marketplace", "add", str(ROOT), "--json"],
        env=environment, check=True, stdout=subprocess.DEVNULL,
    )
    config = staging / "config.toml"
    desired = config.read_text(encoding="utf-8")
    previous = tomllib.loads(desired).get("plugins", {})
    packages = []
    skills = {}
    for plugin in plugins:
        key = f"{plugin}@olympus"
        if (name == plugin and name != "athena") or key not in previous:
            desired = disable_section(desired, f'plugins."{key}"')
        result = subprocess.run(
            [codex, "plugin", "add", key, "--json"], env=environment,
            check=True, stdout=subprocess.PIPE, encoding="utf-8",
        )
        installed = Path(json.loads(result.stdout)["installedPath"]).resolve()
        relative = installed.relative_to(staging)
        entries = sorted((installed / "skills").glob("*/SKILL.md"))
        if not entries or not relative.parts or relative.parts[0] != "plugins":
            raise ValueError(f"{plugin}: expected installed Olympus skills.")
        packages.append(relative)
        skills[plugin] = [home / entry.relative_to(staging) for entry in entries]
    config.write_text(desired, encoding="utf-8")
    return packages, skills


def publish(home, staging, paths, backup):
    """Replace each package or file on the same filesystem and roll back as a set."""
    previous = staging / "previous"
    changed = []
    try:
        for path in paths:
            target = home / path
            saved = previous / path
            source = staging / path
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists():
                if source.is_dir() != target.is_dir():
                    raise ValueError(f"Unexpected destination type: {target}")
                if target.is_file():
                    (backup / path).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(target, backup / path)
                    shutil.copymode(target, source)
                else:
                    saved.parent.mkdir(parents=True, exist_ok=True)
                    target.rename(saved)
            changed.append(path)
            source.replace(target)
    except (OSError, ValueError, KeyboardInterrupt):
        for path in reversed(changed):
            if not (staging / path).exists():
                (home / path).rename(staging / path)
            if (previous / path).exists():
                (previous / path).rename(home / path)
            elif (backup / path).is_file():
                shutil.copy2(backup / path, home / path)
        raise


def has_migrated_plane(home):
    profile = home / "athena.config.toml"
    if not profile.is_file():
        return False
    previous = tomllib.loads(profile.read_text(encoding="utf-8"))
    plugin = previous.get("plugins", {}).get("athena@olympus", {})
    bundled = plugin.get("mcp_servers", {}).get("athena_plane", {})
    # Legacy Athena profiles disabled the global server with a profile override.
    legacy = previous.get("mcp_servers", {}).get("plane", {}).get("enabled") is False
    return bundled.get("enabled", legacy)


def prepare_demeter_runtime(home):
    """Install pinned blog dependencies outside the replaceable plugin cache."""
    runtime = home / "olympus" / "demeter" / "venv"
    python = runtime / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    requirements = ROOT / "demeter" / "requirements.txt"
    stamp = runtime / "demeter-requirements.txt"
    pins = requirements.read_text(encoding="utf-8")
    if not python.is_file():
        venv.EnvBuilder(with_pip=True).create(runtime)
    elif stamp.is_file() and stamp.read_text(encoding="utf-8") == pins:
        return
    subprocess.run([str(python), "-m", "pip", "install", "--disable-pip-version-check",
                    "-r", str(requirements)], check=True)
    stamp.write_text(pins, encoding="utf-8")


def install(name, home, plugins, migrate_plane, refresh_profiles):
    home.mkdir(parents=True, exist_ok=True)
    backup = home / "backups" / f"{name}-{datetime.now():%Y%m%d-%H%M%S-%f}"
    config = home / "config.toml"
    with TemporaryDirectory(prefix=".olympus-install-", dir=home) as directory:
        staging = Path(directory)
        original = config.read_bytes() if config.exists() else None
        settings = tomllib.loads((original or b"").decode("utf-8"))
        global_servers = settings.get("mcp_servers", {})
        plane = global_servers.get("plane", {})
        if original is not None:
            shutil.copy2(config, staging / "config.toml")
        if migrate_plane and plane.get("command"):
            local = staging / "config.toml"
            desired = disable_section(local.read_text(encoding="utf-8"), "mcp_servers.plane")
            local.write_text(desired, encoding="utf-8")
        packages, skills = stage_plugins(name, plugins, home, staging)
        if "demeter" in plugins:
            prepare_demeter_runtime(home)

        use_bundled_plane = False
        if "athena" in plugins:
            # Existing Athena setups keep the stdio command in a disabled global server.
            migrated = not plane.get("enabled", True) and has_migrated_plane(home)
            use_bundled_plane = bool(plane.get("command")) and (migrate_plane or migrated)
        files = {}
        for role in plugins:
            path = home / f"{role}.config.toml"
            # Subagents use olympus/roles/*.toml. Standalone executor profiles
            # are opt-in, including when refreshing a previously installed team.
            existing = path.exists()
            if (role in ("athena", name) or (role in ENTRIES and not existing)
                    or (refresh_profiles and existing)):
                files.update(profile_files(home, role, skills, global_servers, use_bundled_plane))
        for relative, content in files.items():
            tomllib.loads(content)
            target = staging / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")

        current = config.read_bytes() if config.exists() else None
        if original != current:
            raise ValueError("Codex config changed during installation. Retry to use the new settings.")
        publish(home, staging, [*packages, *files, "config.toml"], backup)

    if backup.exists():
        print(f"Backup: {backup}")
    if name == "olympus":
        print("Start any role directly, for example:")
        for entry in ("hephaestus", "hera", "athena", "hestia"):
            print(f"  codex --profile {entry}")
    elif name == "demeter":
        print("From the blog directory, run codex --profile demeter start")
    else:
        print(f"Start with: codex --profile {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", metavar="PROFILE",
                        help="Choose " + ", ".join(ENTRIES) + f". Use olympus to install all {len(ENTRIES)}.")
    parser.add_argument("--build-only", action="store_true")
    parser.add_argument("--refresh-profiles", action="store_true",
                        help="Back up and regenerate existing member profiles as well.")
    parser.add_argument("--migrate-plane", action="store_true",
                        help="Move a configured global Plane connection into Athena.")
    parser.add_argument("--codex-home", type=Path)
    options = parser.parse_args()
    home = options.codex_home or Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    name = options.profile
    if name != "olympus" and name not in PROFILES:
        parser.error(f"Unknown profile {name!r}. See --help for available profiles.")
    if options.migrate_plane and name != "athena":
        parser.error("--migrate-plane requires the athena profile")
    try:
        plugins = members(name)
        for role in plugins:
            build(ROOT / role)
        if options.build_only:
            print(f"Built {len(plugins)} skill packages for {name}.")
        else:
            install(name, home.resolve(), plugins, options.migrate_plane, options.refresh_profiles)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
