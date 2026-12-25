import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'skills/actions/build-blog/scripts/build_blog.py'
spec = importlib.util.spec_from_file_location('test_demeter_build_blog', SCRIPT)
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class BlogBuildTests(unittest.TestCase):
    def make_project(self, root, languages=None):
        languages = languages or {'zh-TW': '繁體中文', 'en-US': 'English'}
        config = dict(generator='demeter-blog-v1', theme='code-icu', title='Test blog', copyright='Test owner',
                      default_language=next(iter(languages)), languages=languages,
                      description={lang: 'Description ' + lang for lang in languages})
        (root / '.demeter-blog.json').write_text(json.dumps(config), encoding='utf-8')
        (root / '.env').write_text('SITE_URL=https://example.com/blog/\nSECRET=do-not-publish\n', encoding='utf-8')
        (root / 'pages').mkdir()
        for lang in languages:
            (root / 'pages' / f'home.{lang}.md').write_text('---\nlayout: home\nlang: ' + lang + '\n---\nWelcome.\n', encoding='utf-8')
        return config

    def write_page(self, root, key='posts/example', lang='zh-TW', header='', body='Body.'):
        source = root / 'resource' / lang / (key + '.md')
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_text('---\ntitle: ' + key + '\nlang: ' + lang + '\n' + header + '\n---\n' + body + '\n', encoding='utf-8')
        return source

    def build(self, root):
        with patch.dict('os.environ', {}, clear=True):
            return builder.build_site(root, demeter=ROOT)

    def test_render_markdown_entry_point_can_still_be_passed_as_renderer(self):
        script = ROOT / 'skills/actions/render-markdown/scripts/render_markdown.py'
        spec = importlib.util.spec_from_file_location('legacy_renderer', script)
        renderer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(renderer)
        with tempfile.TemporaryDirectory() as directory, patch.dict('os.environ', {}, clear=True):
            root = Path(directory)
            self.make_project(root, {'en-US': 'English'})
            self.write_page(root, lang='en-US', header='tags: [example]')
            report = builder.build_site(root, renderer=renderer, demeter=ROOT)
            self.assertEqual(report['pages'], 1)
            self.assertTrue((root / 'static/en-US/posts/example/index.html').is_file())

    def test_empty_languages_still_have_complete_home_search_rss(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_project(root)
            report = self.build(root)
            self.assertEqual(report['pages'], 0)
            self.assertEqual(report['languages'], ['zh-TW', 'en-US'])
            self.assertEqual(report['listing_pages'], 2)
            for lang in report['languages']:
                html = (root / 'static' / lang / 'index.html').read_text(encoding='utf-8')
                self.assertIn('Test blog', html)
                self.assertIn('site-language', html)
                self.assertIn('demeter-launch', html)
                self.assertIn('Test owner', html)
                self.assertEqual(json.loads((root / 'static/_site' / f'search.{lang}.json').read_text(encoding='utf-8')), [])
                feed = ET.parse(root / 'static' / lang / 'rss.xml')
                self.assertEqual(feed.findtext('channel/description'), 'Description ' + lang)
                self.assertEqual(feed.findall('channel/item'), [])
            self.assertTrue((root / 'static/index.html').is_file())
            self.assertTrue((root / 'static/sitemap.xml').is_file())
            self.assertTrue((root / 'static/_site/site.css').is_file())
            self.assertFalse((root / 'static/.env').exists())

    def test_layout_listing_translation_pagination_drafts_and_private_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_project(root)
            for number in range(11):
                self.write_page(root, f'notes/{number}', header=f'date: 2026-01-{number + 1:02d}\ntags: [test]')
            self.write_page(root, 'practice/2026', header='layout: type\ndate: 2026-02-01',
                            body='| Date | WPM | acc |\n| --- | --- | --- |\n| 2026-01-01 | 62 | 97 |')
            self.write_page(root, 'notes/0', lang='en-US', header='translation_key: notes/0')
            self.write_page(root, 'about', header='listed: false')
            self.write_page(root, 'sections', header='hugo_section: true')
            self.write_page(root, 'draft', header='draft: true', body='Private draft text')
            private = root / 'resource/original/source.md'
            private.parent.mkdir(parents=True)
            private.write_text('Private original text', encoding='utf-8')
            assets = root / 'resource/assets'
            assets.mkdir()
            (assets / 'notes.md').write_text('Private unused asset notes', encoding='utf-8')
            report = self.build(root)
            self.assertEqual(report['pages'], 15)
            self.assertEqual(report['translation_groups'], 1)
            self.assertEqual(report['listing_pages'], 3)
            self.assertEqual(len(report['drafts_excluded']), 1)
            from html.parser import HTMLParser
            class Cards(HTMLParser):
                def __init__(self):
                    super().__init__(); self.count = 0
                def handle_starttag(self, tag, attrs):
                    if dict(attrs).get('class') == 'home-card': self.count += 1
            counts = []
            for relative in ('zh-TW/index.html', 'zh-TW/page/2/index.html'):
                parser = Cards(); parser.feed((root / 'static' / relative).read_text(encoding='utf-8')); counts.append(parser.count)
            self.assertEqual(counts, [10, 2])
            index = json.loads((root / 'static/_site/search.zh-TW.json').read_text(encoding='utf-8'))
            self.assertEqual(len(index), 12)
            self.assertTrue(any('practice/2026' in entry['href'] for entry in index))
            self.assertEqual(len(ET.parse(root / 'static/zh-TW/rss.xml').findall('channel/item')), 12)
            self.assertTrue((root / 'static/zh-TW/about/index.html').is_file())
            self.assertFalse((root / 'static/zh-TW/draft').exists())
            inner = (root / 'static/zh-TW/notes/0/index.html').read_text(encoding='utf-8')
            self.assertIn('../../../en-US/notes/0/index.html', inner)
            content = ''.join(path.read_text(encoding='utf-8') for path in (root / 'static').rglob('*') if path.suffix in ('.html', '.json', '.xml'))
            self.assertNotIn('do-not-publish', content)
            self.assertNotIn('Private original text', content)
            self.assertNotIn('Private draft text', content)

    def test_rebuild_removes_stale_routes_and_invalid_build_preserves_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_project(root, {'zh-TW': '繁體中文'})
            source = self.write_page(root)
            self.build(root)
            source.unlink()
            self.build(root)
            self.assertFalse((root / 'static/zh-TW/posts/example').exists())
            before = {name: (root / name).read_bytes() for name in ('static/zh-TW/index.html', 'html/zh-TW/index.html', 'build-report.json')}
            self.write_page(root, 'broken', header='layout: missing')
            with self.assertRaises(ValueError):
                self.build(root)
            for name, data in before.items():
                self.assertEqual((root / name).read_bytes(), data)

    def test_rejects_unknown_language_duplicate_translation_and_bad_config(self):
        for problem in ('unknown_language', 'duplicate', 'default', 'bad_date'):
            with self.subTest(problem=problem), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                config = self.make_project(root)
                if problem == 'unknown_language': self.write_page(root, lang='fr')
                if problem == 'duplicate':
                    self.write_page(root, 'first', header='translation_key: same')
                    self.write_page(root, 'second', header='translation_key: same')
                if problem == 'default':
                    config['default_language'] = 'fr'
                    (root / '.demeter-blog.json').write_text(json.dumps(config), encoding='utf-8')
                if problem == 'bad_date': self.write_page(root, header='date: not-a-date')
                with self.assertRaises(ValueError): self.build(root)
                self.assertFalse((root / 'static').exists())

    def test_refuses_unmanaged_output_and_private_asset_reference(self):
        for target in ('html', 'static', 'private_asset'):
            with self.subTest(target=target), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.make_project(root)
                if target == 'private_asset':
                    self.write_page(root, body='[secret](../../../.env)')
                else:
                    (root / target).mkdir()
                    (root / target / 'keep.txt').write_text('keep', encoding='utf-8')
                with self.assertRaises(ValueError): self.build(root)
                if target != 'private_asset': self.assertEqual((root / target / 'keep.txt').read_text(), 'keep')


if __name__ == '__main__':
    unittest.main()
