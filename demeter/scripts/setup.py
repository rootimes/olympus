"""Keep the original Demeter install commands on the shared Olympus installer."""

from pathlib import Path
import subprocess
import sys


if __name__ == "__main__":
    installer = Path(__file__).resolve().parents[2] / "scripts/install-profile.py"
    sys.exit(subprocess.call([sys.executable, str(installer), "demeter", *sys.argv[1:]]))
