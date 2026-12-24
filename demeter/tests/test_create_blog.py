import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('create_blog', ROOT / 'skills/actions/create-blog/scripts/create_blog.py')
creator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(creator)


class CreateBlogTests(unittest.TestCase):
    def test_independent_project_has_custom_settings_and_only_example_content(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / 'new-blog'
            creator.create_blog(project, title='New & Notes', copyright='New Author',
                                default_language='en-US', site_url='https://example.com/new-blog/')
            config = json.loads((project / creator.MARKER).read_text(encoding='utf-8'))
            self.assertEqual(config['title'], 'New & Notes')
            self.assertEqual(config['copyright'], 'New Author')
            self.assertEqual(config['default_language'], 'en-US')
            self.assertEqual(len(list((project / 'resource').rglob('*.md'))), 3)
            self.assertTrue((project / 'resource/en-US/type/practice.md').is_file())
            self.assertTrue((project / 'assets/demeter-avatar.png').is_file())
            self.assertTrue((project / 'components/site-search.html').is_file())
            self.assertIn('https://example.com/new-blog/', (project / '.env').read_text(encoding='utf-8'))
            example = (project / '.env.example').read_text(encoding='utf-8')
            self.assertIn('SITE_URL=https://example.com/\n', example)
            self.assertNotIn('new-blog', example)
            self.assertFalse((project / 'resource/original').exists())

    def test_empty_project_still_has_both_homepages(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / 'empty-blog'
            creator.create_blog(project, empty=True)
            config = json.loads((project / creator.MARKER).read_text(encoding='utf-8'))
            self.assertEqual(config['copyright'], 'Code ICU')
            self.assertEqual(list((project / 'resource').rglob('*.md')), [])
            self.assertEqual(len(list((project / 'pages').glob('home.*.md'))), 2)

    def test_existing_project_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            sentinel = project / 'article.md'
            sentinel.write_text('Keep this content', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'already exists'):
                creator.create_blog(project)
            self.assertEqual(list(project.iterdir()), [sentinel])
            self.assertEqual(sentinel.read_text(encoding='utf-8'), 'Keep this content')

    def test_invalid_url_theme_or_language_does_not_create_project(self):
        with tempfile.TemporaryDirectory() as directory:
            for settings in [dict(site_url='not-a-url'), dict(theme='../escape'), dict(theme='missing-theme'),
                             dict(default_language='unknown')]:
                project = Path(directory) / 'new-blog'
                with self.subTest(settings=settings), self.assertRaises(ValueError):
                    creator.create_blog(project, **settings)
                self.assertFalse(project.exists())
