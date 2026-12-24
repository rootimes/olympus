"""Keep the PowerShell and zsh installers on the shared Athena setup path."""

from pathlib import Path
import subprocess
import sys


if __name__ == "__main__":
    installer = Path(__file__).resolve().parents[2] / "scripts/install-profile.py"
    command = [sys.executable, str(installer), "athena", "--migrate-plane", *sys.argv[1:]]
    sys.exit(subprocess.call(command))
