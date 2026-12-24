"""Build compact static files from designed HTML; also accept single HTML/MD files."""

import argparse
from html import escape
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
from string import Template


_staging_spec = importlib.util.spec_from_file_location('demeter_staging', Path(__file__).with_name('staging.py'))
_staging = importlib.util.module_from_spec(_staging_spec)
_staging_spec.loader.exec_module(_staging)
staging_directory = _staging.staging_directory


def load_dependencies():
    try:
        from markdown_it import MarkdownIt
        import minify_html
        return MarkdownIt, minify_html
    except ImportError:
        home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
        runtime = home / "olympus" / "demeter" / "venv"
        python = runtime / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        if python.exists() and runtime.resolve() != Path(sys.prefix).resolve():
            raise SystemExit(subprocess.call([str(python), str(Path(__file__).resolve()), *sys.argv[1:]]))
        raise SystemExit("Install Demeter with demeter/install-plugin.ps1 (or install-plugin.zsh) to prepare its compiler runtime.")


STYLE = """
:root { color-scheme: dark; font-family: Inter, "Segoe UI", "Noto Sans TC", system-ui, sans-serif; line-height: 1.85; background: #1c1c1c; color: #e5e5e5; --surface: #242424; --border: #3b3831; --muted: #b3aea4; --accent: #d4a017; }
* { box-sizing: border-box; }
body { max-width: 76rem; margin: auto; padding: 2rem 2.5rem 5rem; overflow-wrap: anywhere; }
::selection { background: #66501d; color: #fff7e0; }
.site-header > nav { display: flex; flex-wrap: wrap; gap: .6rem; align-items: center; min-height: 3rem; margin-bottom: 2.5rem; padding-bottom: 1rem; border-bottom: 1px solid var(--border); color: var(--muted); font-size: .85rem; }
.site-header > nav a { color: var(--muted); text-decoration: none; padding: .25rem .65rem; border: 1px solid transparent; border-radius: .4rem; }
.site-header > nav a:hover { color: var(--accent); border-color: var(--border); background: var(--surface); }
.site-header > nav:empty { display: none; }
.site-footer { margin-top: 3rem; padding-top: 1.2rem; border-top: 1px solid var(--border); color: var(--muted); font-size: .7rem; letter-spacing: .1em; }
main { min-width: 0; }
h1, h2, h3, h4 { color: #f1eee7; font-weight: 650; line-height: 1.45; letter-spacing: -.025em; }
h1 { font-size: clamp(2rem, 4vw, 3.1rem); margin: 0 0 1.2rem; }
h2 { font-size: 1.55rem; margin: 2.7rem 0 1rem; }
h3 { font-size: 1.15rem; margin: 2rem 0 .8rem; }
p, ul, ol { margin: 1.2rem 0; }
li { margin: .45rem 0; padding-left: .2rem; }
li::marker { color: #a49a85; }
strong { color: #f1eee7; font-weight: 650; }
a { color: var(--accent); text-underline-offset: .25em; text-decoration-color: #80651f; }
a:hover { color: #ffbf00; text-decoration-color: currentColor; }
pre, code { font-family: "Cascadia Code", "SFMono-Regular", Consolas, monospace; font-size: .88em; }
code { color: #e2bd62; background: #302b20; padding: .16em .4em; border-radius: .3rem; }
pre { overflow-x: auto; padding: 1.4rem; background: #222222; border: 1px solid var(--border); border-radius: .75rem; line-height: 1.75; }
pre code { white-space: pre; background: none; padding: 0; color: #e5e5e5; }
img { max-width: 100%; height: auto; border-radius: .65rem; }
table { border-collapse: collapse; display: block; overflow-x: auto; font-size: .9rem; }
th, td { border: 0; border-bottom: 1px solid var(--border); padding: .8rem 1rem; text-align: left; }
th { background: #2a2823; color: #bdb6a7; font-size: .8rem; font-weight: 600; }
tbody tr:nth-child(even) { background: #ffffff02; }
tbody tr:hover { background: #d4a01708; }
blockquote { margin: 1.8rem 0; padding: .25rem 1.4rem; border-left: 3px solid #d4a017; background: #d4a01705; color: #c6c0b4; }
hr { border: 0; border-top: 1px solid var(--border); margin: 2.5rem 0; }
:focus-visible { outline: 2px solid var(--accent); outline-offset: 4px; border-radius: .2rem; }
@media (max-width: 600px) { body { padding: 1.25rem 1.1rem 3rem; } .site-header > nav { margin-bottom: 1.75rem; } h2 { font-size: 1.3rem; } }
"""


def compile_document(markdown, *, title=None, lang="zh-Hant", minify=True, resolve_asset=None,
                     layout_template=None, layout_context=None):
    MarkdownIt, minifier = load_dependencies()
    parser = MarkdownIt("commonmark", {"html": False}).enable("table")
    tokens = parser.parse(markdown)
    if resolve_asset is not None:
        for token in tokens:
            for child in token.children or []:
                attribute = "src" if child.type == "image" else "href" if child.type == "link_open" else None
                if attribute and child.attrGet(attribute):
                    child.attrSet(attribute, resolve_asset(child.attrGet(attribute)))
    if title is None:
        title = "Article"
        for index, token in enumerate(tokens[:-1]):
            if token.type == "heading_open" and token.tag == "h1":
                inline = tokens[index + 1]
                title = "".join(t.content for t in (inline.children or []) if t.type in ("text", "code_inline")) or inline.content
                break
    body_tokens = tokens
    if layout_template and "${heading}" in layout_template and tokens and tokens[0].type == "heading_open" and tokens[0].tag == "h1":
        inline = tokens[1]
        heading_text = "".join(t.content for t in (inline.children or []) if t.type in ("text", "code_inline")) or inline.content
        if heading_text == title:
            body_tokens = tokens[3:]
    body = parser.renderer.render(body_tokens, parser.options, {})
    document = f"""<!doctype html>
<html lang="{escape(lang, quote=True)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<style>{STYLE}</style>
</head>
<body><main><article>
{body}</article></main></body>
</html>
"""
    if layout_template is not None:
        context = {"navigation": "", "alternate_links": "", "section_links": "", "site_assets": "", "site_ui": "", "site_footer": "", **(layout_context or {})}
        context.update(title=escape(title), lang=escape(lang, quote=True), body=body, style=STYLE,
                       heading=f"<h1>{escape(title)}</h1>")
        document = Template(layout_template).substitute(context)
    result = minifier.minify(document, minify_css=True, keep_closing_tags=True) if minify else document
    return result, len(document.encode("utf-8"))


MANIFEST = ".demeter-static.json"


def minify_document(html, *, minify=True):
    if not minify:
        return html
    _, minifier = load_dependencies()
    return minifier.minify(html, minify_css=True, keep_closing_tags=True)


def build_static(source, output, *, minify=True, force=False):
    source, output = Path(source).resolve(), Path(output).resolve()
    if source == output or source in output.parents or output in source.parents:
        raise ValueError("Source and output directories must not overlap.")
    if not source.is_dir():
        raise ValueError("The HTML source directory does not exist.")
    files = sorted(path for path in source.rglob("*") if path.is_file())
    if not any(path.suffix.lower() in (".html", ".htm") for path in files):
        raise ValueError("The source directory must contain an HTML article.")
    for path in source.rglob("*"):
        if path.is_symlink() or (hasattr(path, "is_junction") and path.is_junction()):
            raise ValueError("Source assets must be regular files/directories, not links.")
    if (source / MANIFEST).exists():
        raise ValueError("The source looks like a generated static directory; edit html/ instead.")
    if output.exists():
        if not force:
            raise ValueError("Output already exists; use --force to rebuild it.")
        marker = output / MANIFEST
        try:
            previous = json.loads(marker.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            raise ValueError("Refusing to replace a directory without a Demeter static build marker.") from None
        if previous.get("generator") != "demeter-static-v1":
            raise ValueError("The output is not a Demeter static build.")
    if minify:
        # Resolve the runtime before staging; re-entry must not strand a build.
        load_dependencies()
    output.parent.mkdir(parents=True, exist_ok=True)
    # Stage a complete build before replacing the prior generated output.
    with staging_directory(prefix=".demeter-build-", dir=output.parent) as temporary:
        stage = Path(temporary) / "static"
        stage.mkdir()
        input_bytes = output_bytes = 0
        for path in files:
            relative = path.relative_to(source)
            destination = stage / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            data = path.read_bytes()
            input_bytes += len(data)
            if path.suffix.lower() in (".html", ".htm"):
                data = minify_document(data.decode("utf-8-sig"), minify=minify).encode("utf-8")
            destination.write_bytes(data)
            output_bytes += len(data)
        manifest = {"generator": "demeter-static-v1", "minified": minify,
                    "files": [str(path.relative_to(source)).replace("\\", "/") for path in files],
                    "source_bytes": input_bytes, "content_bytes": output_bytes}
        marker_data = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        (stage / MANIFEST).write_bytes(marker_data)
        previous_output = Path(temporary) / "previous"
        if output.exists():
            output.replace(previous_output)
        try:
            stage.replace(output)
        except OSError:
            if previous_output.exists():
                previous_output.replace(output)
            raise
    total_bytes = output_bytes + len(marker_data)
    return {"source": str(source), "output": str(output), "minified": minify,
            "file_count": len(files), "source_bytes": input_bytes, "content_bytes": output_bytes,
            "manifest_bytes": len(marker_data), "total_bytes": total_bytes,
            "saved_bytes": input_bytes - output_bytes,
            "total_saved_bytes": input_bytes - total_bytes}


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
    if source.is_dir():
        output = (args.output or source.parent / "static").resolve()
        try:
            result = build_static(source, output, minify=not args.no_minify, force=args.force)
        except (OSError, ValueError, UnicodeError) as error:
            parser.exit(1, f"Cannot build static files: {error}\n")
        print(json.dumps(result, ensure_ascii=False))
        return
    if source.suffix.lower() not in (".md", ".markdown", ".html", ".htm"):
        parser.error("Expected an HTML working directory, an HTML file, or a Markdown file; read PDF resources before authoring HTML.")
    if source.suffix.lower() in (".html", ".htm") and args.output is None:
        parser.error("Specify --output to keep the editable HTML source separate.")
    output = (args.output or source.with_suffix(".html")).resolve()
    if source == output:
        parser.error("HTML output must differ from the Markdown source.")
    if output.exists() and not args.force:
        parser.error("Output already exists; use --force to regenerate it.")
    try:
        content = source.read_text(encoding="utf-8-sig")
        if source.suffix.lower() in (".html", ".htm"):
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
