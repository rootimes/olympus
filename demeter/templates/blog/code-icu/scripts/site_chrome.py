"""Code ICU theme components and assets; layouts own the document structure."""

from html import escape
import json
from pathlib import Path
import shutil
from string import Template


ROOT = Path(__file__).resolve().parents[1]
WORDS = {
    "zh": dict(about_label="Code ICU 本站資訊", language_label="語言切換", close_label="關閉本站資訊",
               continue_label="繼續閱讀", assistant_name="得墨忒耳", collapse_label="收合得墨忒耳",
               tools_label="閱讀工具", page_label="目前頁面", home_label="回到首頁",
               toc_label="頁面目錄", font_label="調整字級", top_label="頁首", bottom_label="頁尾",
               about_text="關於軟體開發、系統設計與持續學習的筆記。",
               about_detail="整理實作經驗，也記錄每一次思考與練習。", fallback_label="首頁",
               no_sections="這個頁面沒有章節目錄。", font_size="內文字級", default_size="標準", large_size="大", larger_size="更大",
               at_top="已回到頁面頂端", at_bottom="已跳到頁面底部", position_saved="已記住助手位置", drag_label="拖曳移動",
               topics_label="探索標籤", search_label="搜尋文章", search_close_label="關閉搜尋", search_placeholder="搜尋文章、關鍵字或標籤…",
               search_loading="搜尋中…", search_empty="沒有找到符合的文章。", search_error="搜尋暫時無法載入，請稍後再試。",
               topics_empty="目前沒有可用標籤。", search_count="篇符合的文章",
               article_toc_label="文章目錄", trends_label="趨勢圖", records_label="紀錄表"),
    "en": dict(about_label="About Code ICU", language_label="Language", close_label="Close site information",
               continue_label="Continue reading", assistant_name="Demeter", collapse_label="Collapse Demeter",
               tools_label="Reading tools", page_label="This page", home_label="Home",
               toc_label="Page contents", font_label="Text size", top_label="Top", bottom_label="Bottom",
               about_text="Notes on software development, system design, and continuous learning.",
               about_detail="Practical experience, reflections, and everyday practice.", fallback_label="Home",
               no_sections="This page has no section headings.", font_size="Text size", default_size="Default", large_size="Large", larger_size="Larger",
               at_top="Back at the top", at_bottom="Reached the bottom", position_saved="Assistant position saved", drag_label="Drag to move",
               topics_label="Explore tags", search_label="Search articles", search_close_label="Close search", search_placeholder="Search articles, keywords or tags…",
               search_loading="Searching…", search_empty="No matching articles.", search_error="Search is unavailable. Please try again later.",
               topics_empty="No tags available yet.", search_count="matching articles",
               article_toc_label="Article contents", trends_label="Trends", records_label="Records"),
}

TOOLS_BY_LAYOUT = {
    "home": ("topics", "top", "bottom"),
    "article": ("toc", "font", "home", "top", "bottom"),
    "type": ("trends", "records", "home"),
}
TOOLS = {
    "topics": ("#", "topics_label"), "toc": ("☰", "article_toc_label"),
    "font": ("Aa", "font_label"), "home": ("⌂", "home_label"),
    "top": ("↑", "top_label"), "bottom": ("↓", "bottom_label"),
    "trends": ("∿", "trends_label"), "records": ("▤", "records_label"),
}


def settings(site=None):
    """Return theme defaults with project settings applied, without mutating either."""
    defaults = json.loads((ROOT / "theme.json").read_text(encoding="utf-8"))["defaults"]
    defaults.update(site or {})
    return defaults


def localized(value, lang, fallback=""):
    """Settings may be plain text or a mapping of language codes to text."""
    if value is None:
        return fallback
    if isinstance(value, dict):
        return str(value.get(lang, value.get(lang.split("-")[0], fallback)))
    return str(value)


def source_file(directory, name, project_root=None):
    if project_root is not None:
        override = Path(project_root) / directory / name
        if override.is_file():
            return override
    return ROOT / directory / name


def copy_assets(destination, *, favicon=None, project_root=None, site=None):
    """Copy theme assets, then project assets; project files override by relative path."""
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    roots = [ROOT / "assets"]
    if project_root is not None:
        roots.append(Path(project_root) / "assets")
    for assets in roots:
        if not assets.is_dir():
            continue
        for source in sorted(assets.rglob("*")):
            relative = source.relative_to(assets)
            if not source.is_file() or source.is_symlink() or any(part.startswith(".") for part in relative.parts):
                continue
            target = destination / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            if source.resolve() != target.resolve():
                shutil.copy2(source, target)
    if favicon and Path(favicon).is_file():
        shutil.copy2(favicon, destination / "favicon.ico")


def context(destination, lang, title, homepages, translations, asset_root, relative_url, *, search_root=None, is_home=False, layout="article", discovery_root=None, project_root=None, site=None):
    site_settings = settings(site)
    words = WORDS.get(lang.split("-")[0].lower(), WORDS["en"]).copy()
    site_title = str(site_settings["title"])
    copyright_name = str(site_settings.get("copyright_name", site_settings["copyright"]))
    words["assistant_name"] = localized(site_settings.get("assistant_name"), lang, words["assistant_name"])
    chinese = lang.lower().startswith("zh")
    words["collapse_label"] = ("收合" if chinese else "Collapse ") + words["assistant_name"]
    words["about_label"] = site_title + " 本站資訊" if chinese else "About " + site_title
    words["about_text"] = localized(site_settings.get("description"), lang, words["about_text"])
    words["about_detail"] = localized(site_settings.get("about_detail"), lang, words["about_detail"])
    values = {key: escape(value, quote=True) for key, value in words.items()}
    values.update(site_title=escape(site_title, quote=True), copyright_name=escape(copyright_name, quote=True))
    actions = TOOLS_BY_LAYOUT.get(layout, TOOLS_BY_LAYOUT["article"])
    values["tool_buttons"] = "".join('<button type="button" data-demeter-action="' + action + '"><span aria-hidden="true">'
                                   + TOOLS[action][0] + '</span>' + values[TOOLS[action][1]] + '</button>'
                                   for action in actions if action not in ("top", "bottom"))
    scroll_icons = {"top": "M5 4h14M12 20V8m-5 5 5-5 5 5", "bottom": "M5 20h14M12 4v12m-5-5 5 5 5-5"}
    scroll_buttons = ''.join('<button type="button" data-demeter-action="' + action + '">'
                             '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'
                             + scroll_icons[action] + '"/></svg><span>' + values[TOOLS[action][1]] + '</span></button>'
                             for action in actions if action in scroll_icons)
    values["scroll_buttons"] = '<div class="demeter-scroll">' + scroll_buttons + '</div>' if scroll_buttons else ''
    options = []
    for code, (label, home) in homepages.items():
        target = translations.get(code, home)
        suffix = "" if code in translations else " · " + words["fallback_label"]
        selected = ' aria-current="page"' if code == lang else ""
        options.append('<li><a class="site-language-option" href="' + escape(relative_url(target, destination), quote=True)
                       + '" hreflang="' + escape(code, quote=True) + '"' + selected + '>' + escape(label + suffix) + '</a></li>')
    config = {"home": relative_url(homepages[lang][1], destination), "words": words,
              "search": relative_url((search_root or asset_root) / f"search.{lang}.json", destination)}
    logo_src = escape(relative_url(asset_root / "code-icu-logo.svg", destination), quote=True)
    values.update(language_options="".join(options), page_title=escape(str(title)), logo_src=logo_src,
                  home_href=escape(config["home"], quote=True),
                  avatar_src=escape(relative_url(asset_root / "demeter-avatar.png", destination), quote=True),
                  config_json=json.dumps(config, ensure_ascii=False).replace("<", "\\u003c"))
    values["logo_tag"] = "a"
    values["logo_attributes"] = 'href="' + escape(config["home"], quote=True) + '" aria-label="' + values["site_title"] + ' · ' + values["home_label"] + '"'
    fragments = {}
    for name in ("site-header", "site-info", "site-search", "site-footer", "demeter"):
        fragments[name] = Template(source_file("components", name + ".html", project_root).read_text(encoding="utf-8")).substitute(values)
    css = escape(relative_url(asset_root / "site.css", destination), quote=True)
    js = escape(relative_url(asset_root / "site.js", destination), quote=True)
    assets = f'<link rel="stylesheet" href="{css}"><script defer src="{js}"></script>'
    assets += '<link rel="icon" type="image/svg+xml" href="' + logo_src + '">'
    if discovery_root is not None:
        feed_href = escape(relative_url(discovery_root / lang / "rss.xml", destination), quote=True)
        sitemap_href = escape(relative_url(discovery_root / "sitemap.xml", destination), quote=True)
        assets += '<link rel="alternate" type="application/rss+xml" title="' + values["site_title"] + ' RSS · ' + escape(lang, quote=True) + '" href="' + feed_href + '">'
        assets += '<link rel="sitemap" type="application/xml" href="' + sitemap_href + '">'
    return {"navigation": fragments["site-header"], "site_assets": assets, "site_footer": fragments["site-footer"],
            "site_ui": fragments["site-info"] + fragments["site-search"] + fragments["demeter"]}
