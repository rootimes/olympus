"""Shared operations for standalone articles and complete blogs."""

from importlib import import_module
import os
from pathlib import Path
import subprocess
import sys


def require_runtime(*modules):
    """Re-enter the requested command once in the installed Demeter environment."""
    try:
        for name in modules:
            import_module(name)
    except ImportError:
        # A discoverable package can still lack a dependency or native extension.
        pass
    else:
        return
    home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    runtime = home / "olympus/demeter/venv"
    python = runtime / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if python.is_file() and runtime.resolve() != Path(sys.prefix).resolve():
        raise SystemExit(subprocess.call([str(python), *sys.argv]))
    raise SystemExit("Install Demeter with scripts/install-profile.py demeter to prepare its Python runtime.")
