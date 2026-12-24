"""Present a published article collection on a homepage."""

from collections import Counter
from html import escape
from urllib.parse import urlsplit

PAGE_SIZE = 10


def prepare(markdown, lang, metadata=None):
    metadata = metadata or {}
    collection = metadata.get("collection") or {}
    entries = collection.get("entries", [])
    words = {
        "zh": {"eyebrow": "開發筆記 / ENGINEERING NOTES", "latest": "文章與筆記", "topics": "探索主題",
               "articles": "篇文章", "topic_count": "個標籤", "empty": "目前還沒有公開文章。", "read": "閱讀文章"},
        "en": {"eyebrow": "ENGINEERING NOTES / FIELD JOURNAL", "latest": "Articles & notes", "topics": "Explore topics",
               "articles": "articles", "topic_count": "tags", "empty": "No published articles yet.", "read": "Read article"},
    }.get(lang.split("-")[0].lower()) or {
        "eyebrow": "ENGINEERING NOTES", "latest": "Articles", "topics": "Topics", "articles": "articles",
        "topic_count": "tags", "empty": "No published articles yet.", "read": "Read article"}
    entries = sorted((entry for entry in entries if not entry.get("draft")),
                     key=lambda entry: str(entry.get("date") or ""), reverse=True)
    page_count = max(1, (len(entries) + PAGE_SIZE - 1) // PAGE_SIZE)
    page = collection.get("page", 1)
    if not isinstance(page, int) or isinstance(page, bool) or not 1 <= page <= page_count:
        raise ValueError("Invalid homepage page number.")
    visible_entries = entries[(page - 1) * PAGE_SIZE:page * PAGE_SIZE]
    topics = Counter(tag for entry in entries for tag in set(entry.get("tags") or []))
    cards = []
    for entry in visible_entries:
        href = str(entry["href"])
        if urlsplit(href).scheme or urlsplit(href).netloc:
            raise ValueError("Homepage article links must be relative site paths.")
        title = escape(str(entry.get("title") or "Untitled"))
        stamp = str(entry.get("date") or "")[:10]
        summary = escape(str(entry.get("description") or ""))
        badges = "".join('<button type="button" class="home-tag" data-site-tag="' + escape(tag, quote=True)
                         + '"># ' + escape(tag) + '</button>' for tag in entry.get("tags") or [])
        cards.append('<article class="home-card"><a class="home-card-link" href="' + escape(href, quote=True)
                     + '" aria-label="' + title + '"><div class="home-card-top"><time datetime="' + escape(stamp, quote=True)
                     + '">' + escape(stamp) + '</time></div><div class="home-card-main"><h3>' + title
                     + '</h3><p>' + summary + '</p></div></a><div class="home-card-tags">' + badges
                     + '</div></article>')
    page_links = collection.get("page_links", [])
    pagination = ""
    if page_count > 1 and page_links:
        if len(page_links) != page_count:
            raise ValueError("Homepage pagination links must match the page count.")
        for href in page_links:
            if urlsplit(href).scheme or urlsplit(href).netloc:
                raise ValueError("Homepage pagination links must be relative site paths.")
        previous_label, next_label, pagination_label = ("上一頁", "下一頁", "文章分頁") if lang.lower().startswith("zh") else ("Previous", "Next", "Article pages")
        items = ['<a rel="prev" aria-label="' + previous_label + '" href="' + escape(page_links[page - 2], quote=True) + '">&lt;</a>'] if page > 1 else ['<span class="is-disabled" aria-disabled="true" aria-label="' + previous_label + '">&lt;</span>']
        for number, href in enumerate(page_links, 1):
            items.append('<span aria-current="page">' + str(number) + '</span>' if number == page else '<a href="' + escape(href, quote=True) + '">' + str(number) + '</a>')
        items.append('<a rel="next" aria-label="' + next_label + '" href="' + escape(page_links[page], quote=True) + '">&gt;</a>' if page < page_count else '<span class="is-disabled" aria-disabled="true" aria-label="' + next_label + '">&gt;</span>')
        pagination = '<nav class="home-pagination" aria-label="' + pagination_label + '">' + ''.join(items) + '</nav>'
    return markdown, {
        "home_eyebrow": words["eyebrow"], "home_latest": words["latest"], "home_topics_label": words["topics"],
        "home_article_count": str(len(entries)), "home_topic_count": str(len(topics)),
        "home_articles_label": words["articles"], "home_topic_count_label": words["topic_count"],
        "home_topics": "".join('<span class="home-topic">' + escape(tag) + '<small>' + str(count)
                                + '</small></span>' for tag, count in topics.most_common()),
        "home_cards": "".join(cards) or '<p class="home-empty">' + words["empty"] + '</p>',
        "home_pagination": pagination,
    }
