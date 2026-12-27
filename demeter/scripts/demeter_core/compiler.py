"""Minify authored HTML and package a static article directory."""

import json
from pathlib import Path

from .staging import staging_directory


def compile_document(markdown, *, title=None, lang="zh-Hant", minify=True, resolve_asset=None,
                     layout_template=None, layout_context=None):
    """Preserve the original single-file API for callers of compile_article.py."""
    from .renderer import render_document
    document = render_document(markdown, title=title, lang=lang, resolve_asset=resolve_asset,
                               layout_template=layout_template, layout_context=layout_context)
    return minify_document(document, minify=minify), len(document.encode("utf-8"))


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
