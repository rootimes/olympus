import importlib.util
from pathlib import Path
import tempfile
import unittest


spec = importlib.util.spec_from_file_location('site_environment', Path(__file__).resolve().parents[1] / 'scripts/demeter_core/site_environment.py')
environment = importlib.util.module_from_spec(spec)
spec.loader.exec_module(environment)


class SiteEnvironmentTests(unittest.TestCase):
    def test_project_url_is_used_only_when_no_override_is_set(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            url = 'https://example.com/blog/'
            self.assertEqual(environment.load_site_url(root, {}, fallback=url), url)
            (root / '.env').write_text('OTHER=1\n', encoding='utf-8')
            self.assertEqual(environment.load_site_url(root, {}, fallback=url), url)
            (root / '.env').write_text('SITE_URL=https://custom.example/\n', encoding='utf-8')
            self.assertEqual(environment.load_site_url(root, {}, fallback=url), 'https://custom.example/')
            with self.assertRaisesRegex(ValueError, 'SITE_URL'):
                environment.load_site_url(root, {'SITE_URL': ''}, fallback=url)

    def test_env_file_quotes_comments_and_process_precedence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / '.env').write_text('# Build configuration\nexport SITE_URL="https://example.com/blog/" # public URL\n', encoding='utf-8')
            self.assertEqual(environment.load_site_url(root, {}), 'https://example.com/blog/')
            self.assertEqual(environment.load_site_url(root, {'SITE_URL': 'https://ci.example/'}), 'https://ci.example/')
            (root / '.env').write_text('SITE_URL=https://example.com/blog/ # public URL\n', encoding='utf-8')
            self.assertEqual(environment.load_site_url(root, {}), 'https://example.com/blog/')

    def test_missing_empty_or_malformed_settings_fail_clearly(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for contents in ('', 'SITE_URL=', 'SITE_URL="unclosed'):
                with self.subTest(contents=contents):
                    (root / '.env').write_text(contents, encoding='utf-8')
                    with self.assertRaisesRegex(ValueError, 'SITE_URL'):
                        environment.load_site_url(root, {})
            (root / '.env').write_text('SITE_URL=https://example.com/', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'SITE_URL'):
                environment.load_site_url(root, {'SITE_URL': ''})

    def test_url_fragment_is_not_treated_as_comment(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / '.env').write_text('SITE_URL=https://example.com/#fragment', encoding='utf-8')
            self.assertEqual(environment.load_site_url(root, {}), 'https://example.com/#fragment')
