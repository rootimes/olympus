import importlib.util
from pathlib import Path
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/actions/render-markdown/scripts/render_markdown.py"
spec = importlib.util.spec_from_file_location("home_renderer", SCRIPT)
renderer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(renderer)


class HomeLayoutTests(unittest.TestCase):
    def test_pagination_limits_each_page_without_duplicates(self):
        entries = [{"title": f"Article {number}", "date": f"2026-01-{number:02d}", "href": f"article-{number}/index.html"} for number in range(1, 26)]
        pages = []
        for page, expected in ((1, 10), (2, 10), (3, 5)):
            _, context = renderer.home_collection.prepare("", "en-US", {"collection": {
                "entries": entries, "page": page, "page_links": ["index.html", "page/2/index.html", "page/3/index.html"]}})
            cards = context["home_cards"]
            self.assertEqual(cards.count('<article class="home-card">'), expected)
            self.assertIn(f'aria-current="page">{page}</span>', context["home_pagination"])
            import re
            pages.append(set(re.findall(r'href="(article-\d+/index.html)"', cards)))
        self.assertFalse(pages[0] & pages[1])
        self.assertFalse(pages[1] & pages[2])
        self.assertEqual(len(set.union(*pages)), 25)
        with self.assertRaises(ValueError):
            renderer.home_collection.prepare("", "en-US", {"collection": {"entries": entries, "page": 4}})

    def test_home_renders_collection_sorted_without_drafts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "home.md"
            source.write_text('---\ntitle: Site\nlayout: home\nlang: en-US\n---\nIntro.\n', encoding="utf-8")
            entries = [
                {"title": "Older", "date": "2025-01-01", "href": "older/index.html", "tags": ["Python"]},
                {"title": "Draft", "date": "2027-01-01", "href": "draft/index.html", "tags": ["Secret"], "draft": True},
                {"title": "New & <safe>", "date": "2026-01-01", "href": "new/index.html", "tags": ["Python"]},
            ]
            renderer.render_markdown(source, root / "html", collection={"entries": entries})
            html = (root / "html/index.html").read_text(encoding="utf-8")
            self.assertEqual(html.count('<article class="home-card">'), 2)
            self.assertNotIn('Draft', html)
            self.assertNotIn('Secret', html)
            self.assertIn('New &amp; &lt;safe&gt;', html)
            self.assertLess(html.index('New &amp;'), html.index('Older'))
            self.assertEqual(html.count('data-site-tag="Python"'), 2)
            self.assertIn('href="new/index.html"', html)

    def test_empty_home_and_invalid_collection_link(self):
        _, context = renderer.home_collection.prepare("Intro", "en-US")
        self.assertIn('No published articles yet.', context["home_cards"])
        with self.assertRaises(ValueError):
            renderer.home_collection.prepare("", "en-US", {"collection": {"entries": [
                {"href": "javascript:alert(1)", "title": "Unsafe"}]}})


if __name__ == '__main__':
    unittest.main()
