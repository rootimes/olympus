"""Build a multilingual Demeter blog into editable html/ and compact static/."""

import argparse
from pathlib import Path
import sys

# Installed plugins flatten skills/actions/<name> to skills/<name>.
PLUGIN = next(p for p in Path(__file__).resolve().parents if p.name == "skills").parent
sys.path.insert(0, str(PLUGIN / "scripts"))
from demeter_core import require_runtime
from demeter_core.blog import build_site, json_text, load_config


def main():
    require_runtime("markdown_it", "minify_html", "yaml")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', type=Path)
    parser.add_argument('--demeter', type=Path, help='Override the Demeter plugin root')
    args = parser.parse_args()
    try:
        print(json_text(build_site(args.project, demeter=args.demeter)))
    except (OSError, ValueError, UnicodeError, TypeError, KeyError) as error:
        parser.exit(1, f'Cannot build blog: {error}\n')


if __name__ == '__main__':
    main()
