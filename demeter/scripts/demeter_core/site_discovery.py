"""Generate RSS 2.0 feeds and a multilingual sitemap from published site data.

Dates without a time zone use UTC+08:00 for compatibility with existing content.
All URLs are rooted at the configured deployment URL, including its subpath.
"""

from datetime import date, datetime, time, timedelta, timezone
from email.utils import format_datetime
from pathlib import Path
import re
from urllib.parse import quote, unquote, urlsplit, urlunsplit
import xml.etree.ElementTree as ET


ATOM = "http://www.w3.org/2005/Atom"
SITEMAP = "http://www.sitemaps.org/schemas/sitemap/0.9"
XHTML = "http://www.w3.org/1999/xhtml"
TAIPEI = timezone(timedelta(hours=8))
ET.register_namespace("atom", ATOM)
ET.register_namespace("", SITEMAP)
ET.register_namespace("xhtml", XHTML)


def normalize_base_url(value):
    """Validate an HTTP(S) deployment URL and preserve its directory prefix."""
    if not isinstance(value, str) or not value or value != value.strip():
        raise ValueError("Site base URL must be a nonempty absolute HTTP(S) URL.")
    if any(ord(character) < 33 for character in value) or "\\" in value:
        raise ValueError("Site base URL cannot contain whitespace, controls or backslashes.")
    try:
        parsed = urlsplit(value)
        port = parsed.port
    except ValueError as error:
        raise ValueError("Invalid site base URL.") from error
    if (parsed.scheme not in ("http", "https") or not parsed.hostname
            or parsed.username is not None or parsed.password is not None
            or parsed.query or parsed.fragment or "?" in value or "#" in value):
        raise ValueError("Site base URL must be absolute HTTP(S), without credentials, query or fragment.")
    path = unquote(parsed.path)
    if any(part in (".", "..") for part in path.split("/")):
        raise ValueError("Site base URL cannot contain dot path segments.")
    try:
        hostname = parsed.hostname.encode("idna").decode("ascii")
    except UnicodeError as error:
        raise ValueError("Invalid site base URL hostname.") from error
    if ":" not in hostname:
        labels = hostname.rstrip(".").split(".")
        if (len(hostname.rstrip(".")) > 253
                or any(not re.fullmatch(r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?", label) for label in labels)):
            raise ValueError("Invalid site base URL hostname.")
    host = f"[{hostname}]" if ":" in hostname else hostname
    if port is not None:
        host += f":{port}"
    path = quote(path.rstrip("/") + "/", safe="/-._~")
    return urlunsplit((parsed.scheme, host, path, "", ""))


def absolute_url(base_url, route):
    """Turn a site-root-relative filesystem route into an encoded absolute URL."""
    route = route.as_posix() if isinstance(route, Path) else str(route)
    if (not route or route.startswith("/") or "\\" in route or ":" in route
            or any(part in (".", "..") for part in route.split("/"))):
        raise ValueError(f"Expected a relative site route: {route!r}")
    return normalize_base_url(base_url) + quote(route, safe="/-._~")


def _datetime(value, context):
    if value is None or value == "":
        return None
    try:
        if isinstance(value, datetime):
            parsed = value
        elif isinstance(value, date):
            parsed = datetime.combine(value, time())
        elif isinstance(value, str):
            parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        else:
            raise ValueError("Expected an ISO date or datetime.")
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=TAIPEI)
        return parsed
    except (ValueError, TypeError) as error:
        raise ValueError(f"Invalid date for {context}: {value!r}") from error


def _route(stage, destination):
    destination = Path(destination)
    if destination.is_absolute():
        try:
            return destination.resolve().relative_to(stage.resolve()).as_posix()
        except ValueError as error:
            raise ValueError(f"Discovery route is outside the staged site: {destination}") from error
    return destination.as_posix()


def _write_xml(destination, root):
    destination.parent.mkdir(parents=True, exist_ok=True)
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(destination, encoding="utf-8", xml_declaration=True)


def _text(parent, tag, value):
    child = ET.SubElement(parent, tag)
    child.text = str(value)
    return child


def _write_feed(destination, *, route, language, entries, base_url, title, description, home_route):
    rss = ET.Element("rss", {"version": "2.0"})
    channel = ET.SubElement(rss, "channel")
    _text(channel, "title", title)
    _text(channel, "link", absolute_url(base_url, home_route))
    _text(channel, "description", description)
    _text(channel, "language", language)
    ET.SubElement(channel, f"{{{ATOM}}}link", {"href": absolute_url(base_url, route),
                  "rel": "self", "type": "application/rss+xml"})
    dates = []
    prepared = []
    for page in entries:
        metadata = page["metadata"]
        published = _datetime(metadata.get("date"), page["route"])
        changed = _datetime(metadata.get("lastmod") or metadata.get("updated"), page["route"])
        dates.extend(value for value in (published, changed) if value is not None)
        prepared.append((page, published))
    if dates:
        _text(channel, "lastBuildDate", format_datetime(max(dates)))
    prepared.sort(key=lambda item: (item[1] or datetime.min.replace(tzinfo=timezone.utc), str(item[0]["route"])), reverse=True)
    for page, published in prepared:
        metadata = page["metadata"]
        item = ET.SubElement(channel, "item")
        _text(item, "title", metadata.get("title", page["key"]))
        url = absolute_url(base_url, page["route"])
        _text(item, "link", url)
        guid = _text(item, "guid", url)
        guid.set("isPermaLink", "true")
        _text(item, "description", metadata.get("description") or "")
        if published is not None:
            _text(item, "pubDate", format_datetime(published))
        tags = metadata.get("tags") or []
        if isinstance(tags, str):
            tags = [tags]
        for tag in tags:
            _text(item, "category", tag)
    _write_xml(destination, rss)


def write_discovery(stage, *, base_url, title, description, default_language, pages, home_routes, is_listing_entry):
    """Write language RSS feeds, the default feed alias, and sitemap.xml.

    ``pages`` uses the build's route/lang/key/metadata/body dictionaries.
    ``home_routes`` maps a language to its staged homepage/pagination paths.
    ``is_listing_entry(page, language)`` shares homepage/search eligibility.
    ``description`` is a string or language-to-string mapping; missing languages
    fall back to the default language's description, or an empty description.
    Returns a JSON-ready report containing feed counts and sitemap URL count.
    """
    stage = Path(stage)
    base_url = normalize_base_url(base_url)
    if default_language not in home_routes or not home_routes[default_language]:
        raise ValueError("The default language must have a homepage for RSS.")
    published = [page for page in pages if not page["metadata"].get("draft", False)]
    feeds = {}
    language_homes = {language: _route(stage, routes[0]) for language, routes in home_routes.items() if routes}
    for language, home in sorted(language_homes.items()):
        entries = [page for page in published if is_listing_entry(page, language)]
        route = f"{language}/rss.xml"
        localized_description = (description.get(language, description.get(default_language, ""))
                                 if isinstance(description, dict) else description)
        _write_feed(stage / route, route=route, language=language, entries=entries, base_url=base_url,
                    title=title, description=localized_description, home_route=home)
        feeds[language] = {"path": route, "items": len(entries)}
        if language == default_language:
            _write_feed(stage / "rss.xml", route="rss.xml", language=language, entries=entries, base_url=base_url,
                        title=title, description=localized_description, home_route=home)

    urls = {}
    groups = {}
    for page in published:
        route = _route(stage, page["route"])
        if route == "index.html":
            continue  # Root homepage duplicates the default-language homepage.
        absolute_url(base_url, route)  # Validate every route before writing a sitemap.
        urls[route] = {"metadata": page["metadata"], "alternates": {}}
        identity = page["metadata"].get("translation_key", page["key"])
        groups.setdefault(identity, {})[page["lang"]] = route
    for translations in groups.values():
        if len(translations) > 1:
            for route in translations.values():
                urls[route]["alternates"] = translations
    for language, routes in sorted(home_routes.items()):
        for number, destination in enumerate(routes):
            route = _route(stage, destination)
            if route == "index.html":
                continue
            absolute_url(base_url, route)
            urls[route] = {"metadata": {}, "alternates": language_homes if number == 0 and len(language_homes) > 1 else {}}
    sitemap = ET.Element(f"{{{SITEMAP}}}urlset")
    for route, data in sorted(urls.items()):
        node = ET.SubElement(sitemap, f"{{{SITEMAP}}}url")
        _text(node, f"{{{SITEMAP}}}loc", absolute_url(base_url, route))
        lastmod = data["metadata"].get("lastmod") or data["metadata"].get("updated")
        if lastmod:
            parsed = _datetime(lastmod, route)
            date_only = ((isinstance(lastmod, date) and not isinstance(lastmod, datetime))
                         or (isinstance(lastmod, str) and len(lastmod.strip()) == 10))
            value = parsed.date().isoformat() if date_only else parsed.isoformat()
            _text(node, f"{{{SITEMAP}}}lastmod", value)
        for language, alternate in sorted(data["alternates"].items()):
            ET.SubElement(node, f"{{{XHTML}}}link", {"rel": "alternate", "hreflang": language,
                          "href": absolute_url(base_url, alternate)})
    _write_xml(stage / "sitemap.xml", sitemap)
    return {"feeds": feeds, "default_feed": "rss.xml", "sitemap": {"path": "sitemap.xml", "urls": len(urls)}}
