"""Render Markdown to editable html/index.html with a standard reading layout."""

import argparse
import json
from pathlib import Path
import sys

# Installed plugins flatten skills/actions/<name> to skills/<name>.
PLUGIN = next(p for p in Path(__file__).resolve().parents if p.name == "skills").parent
sys.path.insert(0, str(PLUGIN / "scripts"))
from demeter_core import require_runtime
from demeter_core.renderer import (
    LAYOUT_PROCESSORS, article_metadata, compiler, home_collection, parse_frontmatter, render_markdown,
)


def main():
    require_runtime("markdown_it", "minify_html", "yaml")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, required=True, help="HTML working directory")
    parser.add_argument("--title")
    parser.add_argument("--lang")
    parser.add_argument("--layout")
    parser.add_argument("--layouts-dir", type=Path, help="Override the layout directory")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    try:
        result = render_markdown(args.source, args.output, title=args.title, lang=args.lang,
                                 layout=args.layout, layouts_dir=args.layouts_dir, force=args.force)
    except (OSError, ValueError, UnicodeError) as error:
        parser.exit(1, f"Cannot render Markdown: {error}\n")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
