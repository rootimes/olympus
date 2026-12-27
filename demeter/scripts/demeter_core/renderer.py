"""Render Markdown to editable html/index.html with a standard reading layout."""

import hashlib
from html import escape
from pathlib import Path
import re
from string import Template
import tomllib
from urllib.parse import quote, unquote, urlsplit, urlunsplit

from . import article_metadata, home_collection, type_statistics


ARTICLE = Path(__file__).resolve().parents[2] / "templates/article"
STYLE = (ARTICLE / "reading.css").read_text(encoding="utf-8")


def markdown_parser():
    """Use the same syntax for asset validation, listings and rendering."""
    from markdown_it import MarkdownIt
    return MarkdownIt("commonmark", {"html": False}).enable("table")


def first_heading(tokens):
    """Read the first Markdown H1 as plain text for both articles and site listings."""
    for index, token in enumerate(tokens):
        if token.type == "heading_open" and token.tag == "h1":
            inline = tokens[index + 1]
            return "".join(t.content for t in (inline.children or []) if t.type in ("text", "code_inline")) or inline.content
    return None


def render_document(markdown, *, title=None, lang="zh-Hant", resolve_asset=None,
                    layout_template=None, layout_context=None):
    parser = markdown_parser()
    tokens = parser.parse(markdown)
    if resolve_asset is not None:
        for token in tokens:
            for child in token.children or []:
                attribute = "src" if child.type == "image" else "href" if child.type == "link_open" else None
                if attribute and child.attrGet(attribute):
                    child.attrSet(attribute, resolve_asset(child.attrGet(attribute)))
    heading = first_heading(tokens)
    if title is None:
        title = heading or "Article"
    body_tokens = tokens
    if (layout_template and "${heading}" in layout_template and heading == title
            and tokens and tokens[0].type == "heading_open" and tokens[0].tag == "h1"):
        body_tokens = tokens[3:]
    body = parser.renderer.render(body_tokens, parser.options, {})
    if layout_template is None:
        layout_template = (ARTICLE / "standalone.html").read_text(encoding="utf-8")
    context = {"navigation": "", "alternate_links": "", "section_links": "",
               "site_assets": "", "site_ui": "", "site_footer": "", **(layout_context or {})}
    context.update(title=escape(title), lang=escape(lang, quote=True), body=body, style=STYLE,
                   heading=f"<h1>{escape(title)}</h1>")
    return Template(layout_template).substitute(context)


def prepare_markdown(markdown, lang, metadata=None):
    return markdown, {}


LAYOUT_PROCESSORS = {
    "article": article_metadata.prepare,
    "type": type_statistics.prepare,
    "home": home_collection.prepare,
}
LAYOUTS = Path(__file__).resolve().parents[2] / "templates/layouts"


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
        document = render_document(content, title=title, lang=lang, resolve_asset=resolve_asset,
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
