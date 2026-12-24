"""Verify Athena CLI profile selection without making a model or Plane request."""

import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import tomllib


def main():
    codex = shutil.which("codex")
    if not codex:
        raise SystemExit("Codex CLI must be on PATH.")
    # Repository-local links from legacy setups can expose skills without a profile.
    with TemporaryDirectory() as workspace:
        verify_selection(codex, workspace)


def verify_selection(codex, workspace):
    home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    with (home / "athena.config.toml").open("rb") as source:
        plugin = tomllib.load(source)["plugins"]["athena@olympus"]
    bundled = plugin.get("mcp_servers", {}).get("athena_plane", {}).get("enabled", True)
    skills = Path(__file__).resolve().parents[1] / "skills"
    names = sorted(path.parent.name for path in skills.rglob("SKILL.md"))
    if not names:
        raise SystemExit("Athena skills not found.")
    for selected in (False, True):
        command = [codex] + (["--profile", "athena"] if selected else [])
        prompt = subprocess.run(
            [*command, "debug", "prompt-input"], cwd=workspace,
            capture_output=True, encoding="utf-8", check=True, timeout=60,
        ).stdout
        for name in names:
            if (f"athena:{name}: (file:" in prompt) != selected:
                raise SystemExit(f"Unexpected skill visibility: {name}; profile={selected}")
        output = subprocess.run(
            [*command, "mcp", "list", "--json"], cwd=workspace,
            capture_output=True, encoding="utf-8", check=True, timeout=30,
        ).stdout
        servers = {server["name"]: server for server in json.loads(output)}
        if bool(servers.get("athena_plane", {}).get("enabled")) != (selected and bundled):
            raise SystemExit(f"Unexpected Athena MCP visibility; profile={selected}")
        if selected and bundled and servers.get("plane", {}).get("enabled"):
            raise SystemExit("Duplicate Plane connection in the Athena profile.")
        print(f"profile={'athena' if selected else 'none'}: skill and MCP selection verified")


if __name__ == "__main__":
    main()
