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
        (root / 'blog.json').write_text(json.dumps(config), encoding='utf-8')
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

    def test_markdown_paths_languages_and_titles_match_across_pages_and_indexes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = self.make_project(root)
            config['default_language'] = 'en-US'
            (root / 'blog.json').write_text(json.dumps(config), encoding='utf-8')
            sources = {
                'start.md': '# First **heading**\n\n# Second heading',
                'guide.markdown': '---\nlang: zh-TW\ntitle: 使用指南\n---\n# 內容',
                'notes/journal.md': '~~~\n# Not a heading\n~~~\n\n## Notes',
                'notes/week.md': '---\nlang: zh-TW\n---\n本週筆記\n========',
                'AI/models.md': '# Model notes',
                'Go/tools.md': '# Go tools',
                'zh-TW/posts/article.md': '# 指定語系',
                'later.md': '---\ndraft: true\n---\n# Private',
            }
            for name, text in sources.items():
                path = root / 'resource' / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(text.encode('utf-8'))
            report = self.build(root)
            self.assertEqual(report['pages'], 7)
            self.assertEqual(report['drafts_excluded'], ['resource/later.md'])
            self.assertFalse((root / 'static/en-US/later').exists())
            for name, text in sources.items():
                self.assertEqual((root / 'resource' / name).read_bytes(), text.encode('utf-8'))

            expected = {
                'en-US': {'start': 'First heading', 'notes/journal': 'journal',
                          'AI/models': 'Model notes', 'Go/tools': 'Go tools'},
                'zh-TW': {'guide': '使用指南', 'notes/week': '本週筆記', 'posts/article': '指定語系'},
            }
            for lang, titles in expected.items():
                home = (root / 'static' / lang / 'index.html').read_text(encoding='utf-8')
                index = json.loads((root / 'static/_site' / f'search.{lang}.json').read_text(encoding='utf-8'))
                items = ET.parse(root / 'static' / lang / 'rss.xml').findall('channel/item')
                self.assertCountEqual([item.findtext('title') for item in items], titles.values())
                self.assertEqual({entry['href']: entry['title'] for entry in index},
                                 {f'../{lang}/{key}/index.html': title for key, title in titles.items()})
                for key, title in titles.items():
                    article = (root / 'static' / lang / key / 'index.html').read_text(encoding='utf-8')
                    self.assertIn(f'<title>{title}</title>', article)
                    self.assertIn(f'<h3>{title}</h3>', home)

    def test_flat_sources_reject_unknown_locales_mismatches_and_route_conflicts(self):
        cases = [
            ('fr/example.md', '', 'not configured'),
            ('fr-FR/example.md', '', 'not configured'),
            ('notes/example.md', 'lang: fr', 'not configured'),
            ('en-US/example.md', 'lang: zh-TW', 'must match'),
            ('page/example.md', '', 'reserved'),
            ('rss.xml.md', '', 'reserved'),
            ('posts/example.markdown', '', 'Duplicate content route'),
        ]
        for name, header, message in cases:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.make_project(root)
                self.write_page(root)
                path = root / 'resource' / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(f'---\n{header}\n---\n# Example', encoding='utf-8')
                with self.assertRaisesRegex(ValueError, message):
                    self.build(root)
                self.assertFalse((root / 'static').exists())

    def test_build_accepts_markdown_renderer_entry_point(self):
        script = ROOT / 'skills/actions/render-markdown/scripts/render_markdown.py'
        spec = importlib.util.spec_from_file_location('markdown_renderer', script)
        renderer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(renderer)
        with tempfile.TemporaryDirectory() as directory, patch.dict('os.environ', {}, clear=True):
            root = Path(directory)
            self.make_project(root, {'en-US': 'English'})
            self.write_page(root, lang='en-US', header='tags: [example]')
            report = builder.build_site(root, renderer=renderer, demeter=ROOT)
            self.assertEqual(report['pages'], 1)
            self.assertTrue((root / 'static/en-US/posts/example/index.html').is_file())

    def test_directory_page_links_to_published_descendants_in_its_language(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_project(root)
            self.write_page(root, 'about', header='list_children: true\nlisted: false')
            self.write_page(root, 'about/people/a&b', header='listed: false')
            self.write_page(root, 'about/hidden', header='draft: true')
            self.write_page(root, 'about/english', lang='en-US')
            self.write_page(root, 'about-us/other')
            self.build(root)
            page = (root / 'html/zh-TW/about/index.html').read_text(encoding='utf-8')
            self.assertIn('href="people/a%26b/index.html">about/people/a&amp;b</a>', page)
            for excluded in ('hidden/index.html', 'english/index.html', 'other/index.html'):
                self.assertNotIn(excluded, page)
            self.assertNotIn('about/people', (root / 'static/zh-TW/rss.xml').read_text(encoding='utf-8'))

    def test_build_uses_project_components_and_assets_without_running_project_scripts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_project(root)
            source = self.write_page(root)
            original = source.read_bytes()
            for folder in ('components', 'assets', 'scripts'):
                (root / folder).mkdir()
            (root / 'components/site-footer.html').write_text(
                '<footer>Custom footer <a href="${home_href}">Home</a></footer>', encoding='utf-8')
            (root / 'assets/site.css').write_text('body { color: navy; }', encoding='utf-8')
            (root / 'assets/favicon.ico').write_bytes(b'icon')
            (root / 'scripts/site_chrome.py').write_text(
                'raise RuntimeError("Project scripts must not be loaded")', encoding='utf-8')

            report = self.build(root)
            self.assertEqual(report['generator'], 'demeter-blog-v1')
            self.assertEqual(report['home_pages'], 2)
            self.assertIn('warnings', report)
            self.assertIn('source', report['build'])
            self.assertEqual(source.read_bytes(), original)
            home = (root / 'static/zh-TW/index.html').read_text(encoding='utf-8')
            self.assertIn('Custom footer', home)
            self.assertIn('site-search', home)
            self.assertEqual((root / 'static/_site/site.css').read_bytes(), (root / 'assets/site.css').read_bytes())
            self.assertEqual((root / 'static/favicon.ico').read_bytes(), b'icon')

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
            self.write_page(root, 'draft', header='draft: true', body='Private draft text')
            private = root / 'resource/original/source.md'
            private.parent.mkdir(parents=True)
            private.write_text('Private original text', encoding='utf-8')
            assets = root / 'resource/assets'
            assets.mkdir()
            (assets / 'notes.md').write_text('Private unused asset notes', encoding='utf-8')
            report = self.build(root)
            self.assertEqual(report['pages'], 14)
            self.assertEqual(report['translation_groups'], 1)
            self.assertEqual(report['listing_pages'], 3)
            self.assertEqual(report['drafts_excluded'], ['resource/zh-TW/draft.md'])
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
            expected = [f'notes/{number}' for number in range(11)] + ['practice/2026']
            self.assertCountEqual([entry['title'] for entry in index], expected)
            self.assertCountEqual([entry['href'] for entry in index], [f'../zh-TW/{key}/index.html' for key in expected])
            items = ET.parse(root / 'static/zh-TW/rss.xml').findall('channel/item')
            self.assertCountEqual([item.findtext('title') for item in items], expected)
            self.assertTrue((root / 'static/zh-TW/about/index.html').is_file())
            self.assertFalse((root / 'static/zh-TW/draft').exists())
            inner = (root / 'static/zh-TW/notes/0/index.html').read_text(encoding='utf-8')
            self.assertIn('../../../en-US/notes/0/index.html', inner)
            content = ''.join(path.read_text(encoding='utf-8') for path in (root / 'static').rglob('*') if path.suffix in ('.html', '.json', '.xml'))
            self.assertNotIn('do-not-publish', content)
            self.assertNotIn('Private original text', content)
            self.assertNotIn('Private unused asset notes', content)
            self.assertEqual(private.read_text(encoding='utf-8'), 'Private original text')
            self.assertNotIn('Private draft text', content)

    def test_rebuild_removes_stale_routes_and_invalid_build_preserves_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_project(root, {'zh-TW': '繁體中文'})
            source = self.write_page(root)
            self.build(root)
            source.unlink()
            self.build(root)
            for folder in ('html', 'static'):
                self.assertFalse((root / folder / 'zh-TW/posts/example').exists())
            before = {name: (root / name).read_bytes() for name in ('static/zh-TW/index.html', 'html/zh-TW/index.html', 'build-report.json')}
            self.write_page(root, 'broken', header='layout: missing')
            with self.assertRaises(ValueError):
                self.build(root)
            for name, data in before.items():
                self.assertEqual((root / name).read_bytes(), data)

    def test_rebuild_keeps_existing_output_if_resource_is_a_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_project(root)
            self.write_page(root)
            self.build(root)
            (root / 'resource').rename(root / 'source-backup')
            (root / 'resource').write_text('not a directory', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'resource'):
                self.build(root)
            self.assertTrue((root / 'static/zh-TW/posts/example/index.html').is_file())

    def test_build_requires_blog_json_with_supported_generator(self):
        for problem in ('missing', 'wrong_generator'):
            with self.subTest(problem=problem), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                config = self.make_project(root)
                source = self.write_page(root)
                original = source.read_bytes()
                path = root / 'blog.json'
                if problem == 'missing':
                    path.rename(root / 'other.json')
                else:
                    config['generator'] = 'unknown'
                    path.write_text(json.dumps(config), encoding='utf-8')
                with self.assertRaises(ValueError):
                    self.build(root)
                self.assertEqual(source.read_bytes(), original)
                self.assertFalse((root / 'html').exists())
                self.assertFalse((root / 'static').exists())

    def test_rebuild_rejects_unknown_output_generators_without_replacing_pages(self):
        for folder, generator in [('html', 'demeter-blog-html-v1'), ('static', 'demeter-static-v1')]:
            with self.subTest(folder=folder), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.make_project(root)
                self.build(root)
                marker = root / folder / f'.demeter-{folder}.json'
                self.assertEqual(json.loads(marker.read_text(encoding='utf-8'))['generator'], generator)
                marker.write_text('{"generator":"unknown"}', encoding='utf-8')
                self.write_page(root)
                with self.assertRaisesRegex(ValueError, f'unmanaged {folder}'):
                    self.build(root)
                for output in ('html', 'static'):
                    self.assertTrue((root / output / 'zh-TW/index.html').is_file())
                    self.assertFalse((root / output / 'zh-TW/posts/example').exists())

    def test_rejects_duplicate_translation_and_bad_config(self):
        for problem in ('duplicate', 'default', 'bad_date'):
            with self.subTest(problem=problem), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                config = self.make_project(root)
                if problem == 'duplicate':
                    self.write_page(root, 'first', header='translation_key: same')
                    self.write_page(root, 'second', header='translation_key: same')
                if problem == 'default':
                    config['default_language'] = 'fr'
                    (root / 'blog.json').write_text(json.dumps(config), encoding='utf-8')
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
