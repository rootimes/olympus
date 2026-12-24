"""Present article frontmatter as escaped metadata and badges."""

from datetime import date, datetime
from html import escape
import re


def repeats_opening(description, markdown):
    from markdown_it import MarkdownIt
    tokens = MarkdownIt("commonmark").parse(markdown)
    opening = next((tokens[index + 1] for index, token in enumerate(tokens[:-1]) if token.type == "paragraph_open"), None)
    if opening is None:
        return False
    text = "".join(child.content for child in opening.children or [] if child.type in ("text", "code_inline"))
    normalize = lambda value: re.sub(r"\s+", "", value)
    return normalize(description) == normalize(text)


def labels(value, field):
    if value is None:
        return []
    values = [value] if isinstance(value, str) else value
    if not isinstance(values, list) or any(not isinstance(item, str) for item in values):
        raise ValueError(f"Article {field} must be a string or a list of strings.")
    return list(dict.fromkeys(item.strip() for item in values if item.strip()))


def prepare(markdown, lang, metadata=None):
    metadata = metadata or {}
    tags = labels(metadata.get("tags"), "tags")
    categories = labels(metadata.get("categories"), "categories")
    published = metadata.get("date")
    stamp = published.isoformat() if isinstance(published, (date, datetime)) else str(published or "")
    display_date = stamp[:10]
    meta = []
    if stamp:
        meta.append(f'<time datetime="{escape(stamp, quote=True)}">{escape(display_date)}</time>')
    author = metadata.get("author")
    if author:
        meta.append('<span>' + escape(str(author)) + '</span>')
    meta.extend('<span class="article-category">' + escape(category) + '</span>' for category in categories)
    description = str(metadata.get("description") or "")
    description = "" if description and repeats_opening(description, markdown) else description
    return markdown, {
        "article_label": "文章 / ARTICLE" if lang.lower().startswith("zh") else "ARTICLE / NOTES",
        "article_meta": '<div class="article-meta">' + "".join(meta) + '</div>' if meta else "",
        "article_description": '<p class="article-description">' + escape(description) + '</p>' if description else "",
        "article_tags": '<div class="article-tags" aria-label="Tags">' + ''.join(
            '<button type="button" class="article-tag" data-site-tag="' + escape(tag, quote=True) + '"><span aria-hidden="true">#</span> ' + escape(tag) + '</button>' for tag in tags) + '</div>' if tags else "",
    }
