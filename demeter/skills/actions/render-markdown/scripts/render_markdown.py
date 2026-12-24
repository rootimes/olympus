"""Render Markdown to editable html/index.html with a standard reading layout."""

import argparse
import hashlib
import importlib.util
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tomllib
from urllib.parse import quote, unquote, urlsplit, urlunsplit


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def prepare_markdown(markdown, lang, metadata=None):
    return markdown, {}


SCRIPTS = Path(__file__).resolve().parent
COMPILER = SCRIPTS.parents[1] / "compile-article/scripts/compile_article.py"
compiler = load_module("demeter_compiler", COMPILER)
typing_statistics = load_module("demeter_type_statistics", SCRIPTS / "type_statistics.py")
article_metadata = load_module("demeter_article_metadata", SCRIPTS / "article_metadata.py")
home_collection = load_module("demeter_home_collection", SCRIPTS / "home_collection.py")
LAYOUT_PROCESSORS = {
    "article": article_metadata.prepare,
    "type": typing_statistics.prepare,
    "home": home_collection.prepare,
}
LAYOUTS = Path(__file__).resolve().parents[3] / "templates/layouts"
# Source skills are grouped by category; installed skills are flattened.
if not LAYOUTS.is_dir():
    LAYOUTS = Path(__file__).resolve().parents[4] / "templates/layouts"


def parse_frontmatter(content):
    lines = content.splitlines(keepends=True)
    if not lines or lines[0].strip() not in ("---", "+++"):
        return {}, content
    delimiter = lines[0].strip()
    closing = next((i for i in range(1, len(lines)) if lines[i].strip() == delimiter), None)
    if closing is None:
        raise ValueError("Frontmatter must have a closing delimiter.")
    header = "".join(lines[1:closing])
    import yaml
    try:
        metadata = {"+++": tomllib.loads, "---": yaml.safe_load}[delimiter](header)
    except (tomllib.TOMLDecodeError, yaml.YAMLError) as error:
        raise ValueError(f"Invalid frontmatter: {error}") from error
    if metadata is None:
        metadata = {}
    if not isinstance(metadata, dict):
        raise ValueError("Frontmatter must be a mapping of field names to values.")
    for field in ("title", "layout", "lang"):
        if field in metadata and (not isinstance(metadata[field], str) or not metadata[field].strip()):
            raise ValueError(f"Frontmatter {field} must be a nonempty string.")
    return metadata, "".join(lines[closing + 1:])


def render_markdown(source, output, *, title=None, lang=None, layout=None, layouts_dir=None, force=False, collection=None, page_context=None):
    source, output = Path(source).resolve(), Path(output).resolve()
    if source.suffix.lower() not in (".md", ".markdown") or not source.is_file():
        raise ValueError("Expected an existing Markdown file.")
    if output == source or output in source.parents or source in output.parents:
        raise ValueError("Keep Markdown sources outside the HTML output directory.")
    destination = output / "index.html"
    if destination.exists() and not force:
        raise ValueError("index.html already exists; use --force to regenerate it.")
    metadata, content = parse_frontmatter(source.read_text(encoding="utf-8-sig"))
    metadata = {**metadata, "collection": collection or metadata.get("collection", {})}
    title = title if title is not None else metadata.get("title")
    lang = lang if lang is not None else metadata.get("lang", "zh-Hant")
    layout = layout if layout is not None else metadata.get("layout", "article")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", layout):
        raise ValueError("Layout must be a lowercase name, e.g. article.")
    layout_file = Path(layouts_dir or LAYOUTS) / f"{layout}.html"
    if not layout_file.is_file():
        raise ValueError(f"Unknown layout: {layout} ({layout_file})")
    layout_template = layout_file.read_text(encoding="utf-8-sig")
    if "${body}" not in layout_template:
        raise ValueError("Layout must include ${body} for the article content.")
    prepare = LAYOUT_PROCESSORS.get(layout, prepare_markdown)
    content, layout_context = prepare(content, lang, metadata)
    layout_context = {**layout_context, **(page_context or {})}
    assets, warnings = {}, []

    def resolve_asset(url):
        parsed = urlsplit(url)
        if parsed.scheme or parsed.netloc or not parsed.path or parsed.path.startswith("/"):
            return url
        path = (source.parent / unquote(parsed.path)).resolve()
        # Page navigation is retained, rather than silently converting another article.
        if path.suffix.lower() in (".md", ".markdown", ".html", ".htm"):
            warnings.append(f"Page link retained; render/link its target separately: {url}")
            return url
        if not path.is_file():
            raise ValueError(f"Local asset does not exist: {url}")
        if path == source or output == path or output in path.parents:
            raise ValueError(f"Assets must come from outside the HTML output directory: {url}")
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        relative = f"assets/{digest}{path.suffix.lower()}"
        assets[relative] = data
        return urlunsplit(("", "", quote(relative), parsed.query, parsed.fragment))

    try:
        document, _ = compiler.compile_document(content, title=title, lang=lang,
                                               minify=False, resolve_asset=resolve_asset,
                                               layout_template=layout_template, layout_context=layout_context)
    except KeyError as error:
        raise ValueError(f"Unknown layout placeholder: {error}") from error
    # Resolve every input before touching the existing working HTML.
    for relative, data in assets.items():
        target = output / relative
        if target.exists() and target.read_bytes() != data:
            raise ValueError(f"Refusing to overwrite an unrelated asset: {target}")
    output.mkdir(parents=True, exist_ok=True)
    for relative, data in assets.items():
        target = output / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    with destination.open("w" if force else "x", encoding="utf-8", newline="\n") as handle:
        handle.write(document)
    return {"source": str(source), "output": str(destination), "layout": layout, "asset_count": len(assets),
            "html_bytes": len(document.encode("utf-8")), "warnings": sorted(set(warnings))}


def main():
    # Re-enter this entrypoint, rather than the imported compiler, in the plugin runtime.
    try:
        import markdown_it
        import minify_html
        import yaml
    except ImportError:
        home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
        runtime = home / "olympus/demeter/venv"
        python = runtime / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        if python.is_file() and runtime.resolve() != Path(sys.prefix).resolve():
            raise SystemExit(subprocess.call([str(python), str(Path(__file__).resolve()), *sys.argv[1:]]))
        raise SystemExit("Install Demeter to prepare its Markdown runtime.")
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
