"""Exercise Code ICU's standalone components and layouts with sample HTML."""

from collections import defaultdict
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import runpy
from string import Template
from tempfile import TemporaryDirectory
import unittest


TEMPLATES = Path(__file__).resolve().parents[1] / "demeter/templates"
THEME = TEMPLATES / "blog/code-icu"
CHROME = runpy.run_path(str(THEME / "scripts/site_chrome.py"))
SLOTS = {
    "home": ("home_cards", "home_pagination"),
    "article": ("article_meta", "article_tags", "article_description", "section_links"),
    "type": ("statistics",),
}


def relative_url(target, destination):
    return Path(os.path.relpath(target, destination.parent)).as_posix()


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.tags = defaultdict(list)
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags[tag].append(dict(attrs))

    def handle_data(self, data):
        if self.lasttag == "script" and data.strip() and self.tags["script"][-1].get("id") == "demeter-config":
            self.config = json.loads(data)


class CodeIcuTemplateTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.site = CHROME["settings"]()
        self.homes = {lang: (label, self.root / lang / "index.html")
                      for lang, label in self.site["languages"].items()}

    def test_bilingual_home_samples(self):
        self.assertEqual(set(self.homes), {"zh-TW", "en-US"})
        self.assertIn(self.site["default_language"], self.homes)
        for lang in self.homes:
            sample = (THEME / f"pages/home.{lang}.md").read_text(encoding="utf-8")
            prefix, metadata, body = sample.split("---", 2)
            self.assertEqual(prefix, "")
            self.assertIn(f"lang: {lang}", metadata.splitlines())
            self.assertIn("layout: home", metadata.splitlines())
            self.assertTrue(body.strip())

    def test_layouts_with_theme_components(self):
        assets = self.root / "static"
        CHROME["copy_assets"](assets)
        for layout, slots in SLOTS.items():
            template = Template((TEMPLATES / f"layouts/{layout}.html").read_text(encoding="utf-8"))
            samples = {name: f'<span data-slot="{name}"></span>' for name in ("body", *slots)}
            for lang, (_, home) in self.homes.items():
                with self.subTest(layout=layout, lang=lang):
                    destination = home if layout == "home" else home.parent / "notes" / f"{layout}.html"
                    fragments = CHROME["context"](destination, lang, "Sample", self.homes, {}, assets,
                                                  relative_url, layout=layout)
                    page = Page(template.substitute(fragments, lang=lang, title="Sample", style="",
                                                    alternate_links="", heading="<h1>Sample</h1>",
                                                    home_latest="Latest", **samples))
                    tags = page.tags
                    self.assertEqual(tags["html"][0]["lang"], lang)
                    self.assertEqual(tags["body"][0]["data-layout"], layout)
                    self.assertEqual(len(tags["h1"]), 1)
                    self.assertCountEqual([s["data-slot"] for s in tags["span"] if "data-slot" in s], samples)
                    actions = [b["data-demeter-action"] for b in tags["button"] if "data-demeter-action" in b]
                    self.assertCountEqual(actions, CHROME["TOOLS_BY_LAYOUT"][layout])
                    self.assertCountEqual([d["id"] for d in tags["dialog"]], ["site-info", "site-search-dialog"])
                    self.assertEqual(page.config["words"]["assistant_name"], self.site["assistant_name"][lang])
                    self.assertEqual(page.config["home"], relative_url(home, destination))
                    index = assets / f"search.{lang}.json"
                    self.assertEqual(page.config["search"], relative_url(index, destination))
                    logos = [a["href"] for a in tags["a"] if "hreflang" not in a]
                    self.assertEqual(logos, [page.config["home"]] * 2)
                    self.assert_assets(tags, destination, assets)

    def assert_assets(self, tags, destination, assets):
        styles = [a["href"] for a in tags["link"] if a["rel"] == "stylesheet"]
        icons = [a["href"] for a in tags["link"] if a["rel"] == "icon"]
        scripts = [a["src"] for a in tags["script"] if "src" in a]
        images = [a["src"] for a in tags["img"]]
        for urls in (styles, icons, scripts, images):
            self.assertTrue(urls)
            for url in urls:
                path = (destination.parent / url).resolve()
                self.assertTrue(path.is_relative_to(assets) and path.is_file(), path)
                self.assertGreater(path.stat().st_size, 0, path)

    def test_language_picker_prefers_translation_and_falls_back_to_home(self):
        destination = self.root / "zh-TW/notes/a.html"
        translation = self.root / "en-US/notes/b.html"
        for translations, target in [({"en-US": translation}, translation), ({}, self.homes["en-US"][1])]:
            with self.subTest(target=target):
                fragments = CHROME["context"](destination, "zh-TW", "Sample", self.homes,
                                              {"zh-TW": destination, **translations}, self.root, relative_url)
                links = Page(fragments["navigation"]).tags["a"]
                options = {a["hreflang"]: a for a in links if "hreflang" in a}
                self.assertEqual(options["zh-TW"]["aria-current"], "page")
                self.assertEqual(options["en-US"]["href"], relative_url(target, destination))


if __name__ == "__main__":
    unittest.main()
