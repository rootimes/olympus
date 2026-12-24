"""Launch the existing local Plane MCP without packaging its credentials.

Requires Python 3.11+. The user's mcp_servers.plane config is retained as the
machine-specific connection source, even when that global server is disabled.
"""

import os
from pathlib import Path
import subprocess
import sys
import tomllib


def main():
    home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    try:
        with (home / "config.toml").open("rb") as source:
            server = tomllib.load(source)["mcp_servers"]["plane"]
        command = server["command"]
        args = server.get("args", ["stdio"])
        environment = os.environ.copy()
        plane_base_url = environment.pop("PLANE_BASE_URL", None)
        environment.update(server.get("env", {}))
        if plane_base_url:
            environment["PLANE_BASE_URL"] = plane_base_url
        # Inherit stdio directly: stdout must contain only MCP protocol messages.
        return subprocess.call(
            [command, *args], env=environment, cwd=server.get("cwd")
        )
    except (OSError, KeyError, tomllib.TOMLDecodeError):
        print(
            "Athena: configure a local stdio mcp_servers.plane entry in "
            "$CODEX_HOME/config.toml; credentials stay in that local file.",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    sys.exit(main())
