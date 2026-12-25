"""Build compact static files from designed HTML; also accept single HTML/MD files."""

from html import escape
import json
from pathlib import Path
from string import Template

from .staging import staging_directory


ARTICLE = Path(__file__).resolve().parents[2] / "templates/article"
STYLE = (ARTICLE / "reading.css").read_text(encoding="utf-8")


def compile_document(markdown, *, title=None, lang="zh-Hant", minify=True, resolve_asset=None,
                     layout_template=None, layout_context=None):
    from markdown_it import MarkdownIt
    import minify_html as minifier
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
    if layout_template is None:
        layout_template = (ARTICLE / "standalone.html").read_text(encoding="utf-8")
    context = {"navigation": "", "alternate_links": "", "section_links": "",
               "site_assets": "", "site_ui": "", "site_footer": "", **(layout_context or {})}
    context.update(title=escape(title), lang=escape(lang, quote=True), body=body, style=STYLE,
                   heading=f"<h1>{escape(title)}</h1>")
    document = Template(layout_template).substitute(context)
    result = minifier.minify(document, minify_css=True, keep_closing_tags=True) if minify else document
    return result, len(document.encode("utf-8"))


MANIFEST = ".demeter-static.json"


def minify_document(html, *, minify=True):
    if not minify:
        return html
    import minify_html as minifier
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
