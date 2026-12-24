from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import importlib.util
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET


spec = importlib.util.spec_from_file_location('site_discovery', Path(__file__).resolve().parents[1] / 'skills/actions/build-blog/scripts/site_discovery.py')
discovery = importlib.util.module_from_spec(spec)
spec.loader.exec_module(discovery)

BASE = 'https://example.com/blog/'
NS = {'sm': discovery.SITEMAP, 'xhtml': discovery.XHTML, 'atom': discovery.ATOM}


def eligible(page, language):
    return (page['lang'] == language and page['key'].startswith(('posts/', 'type/'))
            and not page['metadata'].get('draft') and not page['metadata'].get('hugo_section'))


def page(language, key, **metadata):
    return dict(lang=language, key=key, route=Path(language) / key / 'index.html', metadata=metadata, body='Body')


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.stage = Path(self.directory.name)
        self.homes = {'zh-TW': [self.stage / 'zh-TW/index.html', self.stage / 'zh-TW/page/2/index.html'],
                      'en-US': [self.stage / 'en-US/index.html']}
        self.pages = [
            page('zh-TW', 'posts/example', title='中文 < & >', description='A < B & "C"',
                 date='2026-01-01 00:00:00+08:00', translation_key='example',
                 tags=['spring', 'A & B'], lastmod=date(2026, 1, 3)),
            page('en-US', 'posts/example', title='English', description='English summary',
                 date=datetime(2025, 12, 31, 18, tzinfo=timezone.utc), translation_key='example'),
            page('zh-TW', 'type/type2026', title='Type', date='2026-01-01T01:00:00+08:00'),
            page('zh-TW', 'posts/draft', title='Draft', date='invalid draft date', draft=True),
            page('zh-TW', 'posts', title='Section', hugo_section=True),
            page('zh-TW', 'about', title='About'),
        ]

    def build(self, pages=None, base=BASE, description='Notes < & >'):
        return discovery.write_discovery(self.stage, base_url=base, title='Example Blog & Notes',
                                         description=description, default_language='zh-TW',
                                         pages=self.pages if pages is None else pages,
                                         home_routes=self.homes, is_listing_entry=eligible)

    def test_base_url_normalizes_host_subpath_and_unicode(self):
        self.assertEqual(discovery.normalize_base_url('https://EXAMPLE.com/blog'), BASE)
        self.assertEqual(discovery.normalize_base_url('http://localhost:8877'), 'http://localhost:8877/')
        self.assertEqual(discovery.normalize_base_url('https://example.com/部落格/'), 'https://example.com/%E9%83%A8%E8%90%BD%E6%A0%BC/')
        self.assertEqual(discovery.normalize_base_url('https://example.com/my%20blog/'), 'https://example.com/my%20blog/')

    def test_base_url_rejects_nonpublic_url_shapes_and_ambiguous_paths(self):
        for value in ['', '/blog/', 'example.com', 'ftp://example.com/',
                      'https://user:pass@example.com/', 'https://example.com/?q=1',
                      'https://example.com/#part', 'https://example.com/?',
                      'https://example.com/../escape', 'https://example.com/%2e%2e/escape',
                      'https://example.com:bad/', ' https://example.com/',
                      'https://example.com/a b', 'https://example.com/a\\b',
                      'https://%zz.com/', 'https://-bad.com/', 'https://.example.com/']:
            with self.subTest(value=value), self.assertRaises(ValueError):
                discovery.normalize_base_url(value)

    def test_absolute_urls_keep_deployment_prefix_and_encode_filenames(self):
        self.assertEqual(discovery.absolute_url(BASE, Path('zh-TW/文章 #1/index.html')),
                         BASE + 'zh-TW/%E6%96%87%E7%AB%A0%20%231/index.html')
        for route in ('/zh-TW/index.html', '../escape', 'https://other.example/file', 'C:\\file'):
            with self.subTest(route=route), self.assertRaises(ValueError):
                discovery.absolute_url(BASE, route)

    def test_feed_has_localized_items_valid_rss_dates_and_escaped_xml(self):
        report = self.build()
        feed = ET.parse(self.stage / 'zh-TW/rss.xml').getroot()
        self.assertEqual(feed.tag, 'rss')
        self.assertEqual(feed.attrib['version'], '2.0')
        channel = feed.find('channel')
        self.assertEqual(channel.findtext('title'), 'Example Blog & Notes')
        self.assertEqual(channel.findtext('language'), 'zh-TW')
        self.assertEqual(channel.find('atom:link', NS).attrib['href'], BASE + 'zh-TW/rss.xml')
        items = channel.findall('item')
        self.assertEqual([item.findtext('title') for item in items], ['Type', '中文 < & >'])
        self.assertEqual(items[1].findtext('description'), 'A < B & "C"')
        self.assertEqual([item.text for item in items[1].findall('category')], ['spring', 'A & B'])
        self.assertEqual(items[1].find('guid').attrib['isPermaLink'], 'true')
        self.assertEqual(items[1].findtext('guid'), BASE + 'zh-TW/posts/example/index.html')
        self.assertEqual(parsedate_to_datetime(items[1].findtext('pubDate')).utcoffset(), timedelta(hours=8))
        self.assertEqual(report['feeds']['zh-TW']['items'], 2)
        self.assertEqual(report['feeds']['en-US']['items'], 1)

    def test_default_feed_alias_has_its_own_self_link_and_same_items(self):
        self.build()
        default = ET.parse(self.stage / 'rss.xml').getroot().find('channel')
        localized = ET.parse(self.stage / 'zh-TW/rss.xml').getroot().find('channel')
        self.assertEqual(default.find('atom:link', NS).attrib['href'], BASE + 'rss.xml')
        self.assertEqual([node.findtext('guid') for node in default.findall('item')],
                         [node.findtext('guid') for node in localized.findall('item')])
        english = ET.parse(self.stage / 'en-US/rss.xml').getroot().find('channel')
        self.assertEqual(english.findtext('language'), 'en-US')
        self.assertEqual(english.find('item/title').text, 'English')

    def test_feed_description_can_be_localized_without_serializing_the_mapping(self):
        self.build(description={'zh-TW': '中文描述 < & >', 'en-US': 'English description'})
        chinese = ET.parse(self.stage / 'zh-TW/rss.xml').getroot().find('channel')
        english = ET.parse(self.stage / 'en-US/rss.xml').getroot().find('channel')
        default = ET.parse(self.stage / 'rss.xml').getroot().find('channel')
        self.assertEqual(chinese.findtext('description'), '中文描述 < & >')
        self.assertEqual(default.findtext('description'), '中文描述 < & >')
        self.assertEqual(english.findtext('description'), 'English description')

    def test_missing_language_description_falls_back_to_default_or_empty(self):
        self.build(description={'zh-TW': 'Default description'})
        english = ET.parse(self.stage / 'en-US/rss.xml').getroot().find('channel')
        self.assertEqual(english.findtext('description'), 'Default description')
        self.build(description={})
        english = ET.parse(self.stage / 'en-US/rss.xml').getroot().find('channel')
        self.assertEqual(english.findtext('description'), '')

    def test_feed_sorts_actual_instants_across_timezones_and_accepts_date_types(self):
        entries = [page('zh-TW', 'posts/earlier', title='Earlier', date='2026-01-01T00:30:00+08:00'),
                   page('zh-TW', 'posts/later', title='Later', date='2025-12-31T17:00:00Z'),
                   page('zh-TW', 'posts/date', title='Date', date=date(2025, 1, 1)),
                   page('zh-TW', 'posts/naive', title='Naive', date=datetime(2025, 2, 1)),
                   page('zh-TW', 'posts/undated', title='Undated')]
        self.build(entries)
        items = ET.parse(self.stage / 'zh-TW/rss.xml').getroot().findall('channel/item')
        self.assertEqual([item.findtext('title') for item in items], ['Later', 'Earlier', 'Naive', 'Date', 'Undated'])
        self.assertEqual(parsedate_to_datetime(items[2].findtext('pubDate')).utcoffset(), timedelta(hours=8))
        self.assertIsNone(items[-1].find('pubDate'))

    def test_sitemap_covers_public_pages_pagination_and_translation_links(self):
        report = self.build()
        root = ET.parse(self.stage / 'sitemap.xml').getroot()
        self.assertEqual(root.tag, f'{{{discovery.SITEMAP}}}urlset')
        nodes = root.findall('sm:url', NS)
        urls = {node.findtext('sm:loc', namespaces=NS): node for node in nodes}
        self.assertEqual(len(urls), 8)
        self.assertEqual(report['sitemap']['urls'], 8)
        self.assertIn(BASE + 'zh-TW/page/2/index.html', urls)
        self.assertNotIn(BASE + 'index.html', urls)
        self.assertNotIn(BASE + 'zh-TW/posts/draft/index.html', urls)
        node = urls[BASE + 'zh-TW/posts/example/index.html']
        self.assertEqual(node.findtext('sm:lastmod', namespaces=NS), '2026-01-03')
        alternatives = {link.attrib['hreflang']: link.attrib['href'] for link in node.findall('xhtml:link', NS)}
        self.assertEqual(alternatives, {'zh-TW': BASE + 'zh-TW/posts/example/index.html', 'en-US': BASE + 'en-US/posts/example/index.html'})
        home = urls[BASE + 'zh-TW/index.html']
        self.assertEqual(len(home.findall('xhtml:link', NS)), 2)
        self.assertIsNone(urls[BASE + 'zh-TW/type/type2026/index.html'].find('sm:lastmod', NS))

    def test_explicit_updated_timestamp_is_used_without_invented_build_time(self):
        self.pages[2]['metadata']['updated'] = '2026-02-03T04:05:06+08:00'
        self.build()
        nodes = ET.parse(self.stage / 'sitemap.xml').getroot().findall('sm:url', NS)
        matches = [node for node in nodes if node.findtext('sm:loc', namespaces=NS).endswith('/type/type2026/index.html')]
        self.assertEqual(matches[0].findtext('sm:lastmod', namespaces=NS), '2026-02-03T04:05:06+08:00')

    def test_invalid_dates_have_page_context(self):
        self.pages[0]['metadata']['date'] = 'yesterday'
        with self.assertRaisesRegex(ValueError, 'posts.example.index.html'):
            self.build()

    def test_home_routes_cannot_escape_staged_site(self):
        self.homes['zh-TW'] = [self.stage.parent / 'outside/index.html']
        with self.assertRaisesRegex(ValueError, 'outside the staged site'):
            self.build()


if __name__ == '__main__':
    unittest.main()
