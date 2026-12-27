"""Package an HTML directory or minify one HTML file."""

import argparse
import json
from pathlib import Path
import sys

# Installed plugins flatten skills/actions/<name> to skills/<name>.
PLUGIN = next(p for p in Path(__file__).resolve().parents if p.name == "skills").parent
sys.path.insert(0, str(PLUGIN / "scripts"))
from demeter_core import require_runtime
from demeter_core.compiler import build_static, compile_document, minify_document


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--title")
    parser.add_argument("--lang", default="zh-Hant")
    parser.add_argument("--no-minify", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    source = args.source.resolve()
    # Existing single-file Markdown commands delegate to the renderer.
    markdown = source.is_file() and source.suffix.lower() in (".md", ".markdown")
    if markdown:
        require_runtime("markdown_it")
    if not args.no_minify:
        require_runtime("minify_html")
    if source.is_dir():
        output = (args.output or source.parent / "static").resolve()
        try:
            result = build_static(source, output, minify=not args.no_minify, force=args.force)
        except (OSError, ValueError, UnicodeError) as error:
            parser.exit(1, f"Cannot build static files: {error}\n")
        print(json.dumps(result, ensure_ascii=False))
        return
    if not markdown and source.suffix.lower() not in (".html", ".htm"):
        parser.error("Expected an HTML working directory or file. Use render-markdown for Markdown articles.")
    if not markdown and args.output is None:
        parser.error("Specify --output to keep the editable HTML source separate.")
    output = (args.output or source.with_suffix(".html")).resolve()
    if source == output:
        parser.error("Output must differ from the source.")
    if output.exists() and not args.force:
        parser.error("Output already exists; use --force to regenerate it.")
    try:
        content = source.read_text(encoding="utf-8-sig")
        if not markdown:
            html = minify_document(content, minify=not args.no_minify)
            original_bytes = len(content.encode("utf-8"))
        else:
            html, original_bytes = compile_document(content, title=args.title, lang=args.lang, minify=not args.no_minify)
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("w" if args.force else "x", encoding="utf-8", newline="\n") as destination:
            destination.write(html)
    except (OSError, UnicodeError) as error:
        parser.exit(1, f"Cannot compile article: {error}\n")
    size = len(html.encode("utf-8"))
    print(json.dumps({"source": str(source), "output": str(output), "minified": not args.no_minify,
                      "html_bytes": size, "unminified_bytes": original_bytes,
                      "saved_bytes": original_bytes - size}, ensure_ascii=False))


if __name__ == "__main__":
    main()
