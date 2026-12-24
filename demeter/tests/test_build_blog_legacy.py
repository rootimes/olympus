import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('test_legacy_blog_builder', ROOT / 'skills/actions/build-blog/scripts/build_blog.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class LegacyBlogBuildTests(unittest.TestCase):
    def make_project(self, root):
        manifest = dict(generator='demeter-hugo-v1', default_language='zh-TW',
                        languages={'zh-TW': '繁體中文', 'en-US': 'English'}, source_count=5)
        (root / '.demeter-hugo.json').write_text(json.dumps(manifest), encoding='utf-8')
        (root / '.env').write_text('SITE_URL=https://example.com/legacy/\n', encoding='utf-8')
        (root / 'pages').mkdir()
        for lang in manifest['languages']:
            (root / 'pages' / f'home.{lang}.md').write_text(
                f'---\ntitle: Existing Blog\nlayout: home\nlang: {lang}\n---\nExisting introduction.\n', encoding='utf-8')
        for key, header in [('posts/example', 'listed: false'), ('type/2026', ''),
                            ('notes/unlisted', ''), ('posts/section', 'hugo_section: true'),
                            ('type/draft', 'draft: true')]:
            source = root / 'resource/zh-TW' / (key + '.md')
            source.parent.mkdir(parents=True, exist_ok=True)
            source.write_text(f'---\ntitle: {key}\nlayout: article\nlang: zh-TW\ndate: 2026-01-01\n{header}\n---\nBody.\n', encoding='utf-8')
        for folder, marker, generator in [('html', '.demeter-html.json', 'demeter-hugo-html-v1'),
                                           ('static', '.demeter-static.json', 'demeter-static-v1')]:
            (root / folder).mkdir()
            (root / folder / marker).write_text(json.dumps({'generator': generator}), encoding='utf-8')
            (root / folder / 'stale.html').write_text('Old output', encoding='utf-8')
        return manifest

    def build(self, root):
        with patch.dict('os.environ', {}, clear=True):
            return builder.build_site(root, demeter=ROOT)

    def test_hugo_import_keeps_collections_marker_overrides_favicon_and_report(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_project(root)
            favicon = root / 'resource/original/static/favicon.ico'
            favicon.parent.mkdir(parents=True)
            favicon.write_bytes(b'legacy favicon')
            components = root / 'components'
            components.mkdir()
            (components / 'site-footer.html').write_text('<footer>Legacy override <a href="${home_href}">Home</a></footer>', encoding='utf-8')
            scripts = root / 'scripts'
            scripts.mkdir()
            (scripts / 'site_chrome.py').write_text('raise RuntimeError("Project scripts must not be loaded")', encoding='utf-8')
            report = self.build(root)
            self.assertEqual(report['pages'], 4)
            self.assertEqual(report['languages'], ['zh-TW', 'en-US'])
            self.assertEqual(report['home_pages'], 2)
            self.assertEqual(report['listing_pages'], 2)
            self.assertEqual(report['translation_groups'], 0)
            self.assertEqual(report['drafts_excluded'], ['resource/zh-TW/type/draft.md'])
            self.assertIn('warnings', report)
            self.assertIn('source', report['build'])
            self.assertEqual(json.loads((root / 'html/.demeter-html.json').read_text())['generator'], 'demeter-hugo-html-v1')
            self.assertFalse((root / '.demeter-blog.json').exists())
            self.assertFalse((root / 'static/stale.html').exists())
            for path in ('static/favicon.ico', 'static/_site/favicon.ico'):
                self.assertEqual((root / path).read_bytes(), b'legacy favicon')
            home = (root / 'static/zh-TW/index.html').read_text(encoding='utf-8')
            self.assertIn('Existing Blog', home)
            self.assertIn('Legacy override', home)
            self.assertIn('site-search', home)
            index = json.loads((root / 'static/_site/search.zh-TW.json').read_text(encoding='utf-8'))
            self.assertEqual({entry['title'] for entry in index}, {'posts/example', 'type/2026'})
            self.assertEqual(len(ET.parse(root / 'static/zh-TW/rss.xml').findall('channel/item')), 2)
            self.assertEqual(self.build(root)['pages'], 4)

    def test_legacy_marker_is_validated_and_failed_rebuild_keeps_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_project(root)
            self.build(root)
            before = (root / 'static/zh-TW/index.html').read_bytes()
            (root / 'html/.demeter-html.json').write_text('{"generator":"demeter-blog-html-v1"}', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'unmanaged html'):
                self.build(root)
            self.assertEqual((root / 'static/zh-TW/index.html').read_bytes(), before)

    def test_invalid_hugo_manifest_and_present_new_config_never_fall_back(self):
        for target in ('hugo', 'new'):
            with self.subTest(target=target), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.make_project(root)
                path = root / ('.demeter-hugo.json' if target == 'hugo' else '.demeter-blog.json')
                path.write_text('{"generator":"wrong"}', encoding='utf-8')
                with self.assertRaises(ValueError):
                    self.build(root)
                self.assertEqual((root / 'static/stale.html').read_text(), 'Old output')


if __name__ == '__main__':
    unittest.main()
