"""Read build-time public configuration without executing .env contents."""

import os
from pathlib import Path
import re


DEFAULT_SITE_URL = "http://localhost:8877/"


def load_site_url(project, environ=None, *, fallback=None):
    environ = os.environ if environ is None else environ
    if "SITE_URL" in environ:
        value = environ["SITE_URL"].strip()
    else:
        value = fallback
        path = Path(project) / ".env"
        if path.is_file():
            for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
                match = re.match(r"\s*(?:export\s+)?SITE_URL\s*=\s*(.*)$", line)
                if not match:
                    continue
                raw = match[1].strip()
                if raw.startswith(('"', "'")):
                    quoted = re.fullmatch(r"([\"'])(.*?)\1\s*(?:#.*)?", raw)
                    if not quoted:
                        raise ValueError(f"Invalid SITE_URL quoting in .env line {number}.")
                    value = quoted[2]
                else:
                    value = re.split(r"\s+#", raw, maxsplit=1)[0].strip()
    if not value:
        raise ValueError("Set a valid site_url in blog.json or supply a nonempty SITE_URL override.")
    return value
