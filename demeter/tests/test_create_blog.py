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
            config = json.loads((project / 'blog.json').read_text(encoding='utf-8'))
            self.assertEqual(config['generator'], 'demeter-blog-v1')
            self.assertEqual(config['title'], 'New & Notes')
            self.assertEqual(config['copyright'], 'New Author')
            self.assertEqual(config['default_language'], 'en-US')
            self.assertEqual(len(list((project / 'resource').rglob('*.md'))), 3)
            self.assertTrue((project / 'resource/en-US/type/practice.md').is_file())
            self.assertTrue((project / 'assets/demeter-avatar.png').is_file())
            self.assertTrue((project / 'components/site-search.html').is_file())
            self.assertEqual(config['site_url'], 'https://example.com/new-blog/')
            self.assertFalse((project / '.env').exists())
            self.assertFalse((project / '.env.example').exists())
            self.assertFalse((project / 'resource/original').exists())

    def test_empty_project_still_has_both_homepages(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / 'empty-blog'
            creator.create_blog(project, empty=True)
            config = json.loads((project / 'blog.json').read_text(encoding='utf-8'))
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

    def test_in_place_initialization_preserves_files_and_cannot_be_repeated(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            (project / 'resource').mkdir()
            source = project / 'resource/note.md'
            source.write_text('# 文章', encoding='utf-8')
            result = creator.create_blog(project, in_place=True, title='筆記')
            self.assertFalse(result['examples'])
            self.assertEqual({p.name for p in project.iterdir()}, {'blog.json', 'resource'})
            original = (project / 'blog.json').read_bytes()
            self.assertEqual(json.loads(original)['copyright'], '筆記')
            with self.assertRaisesRegex(ValueError, 'blog.json'):
                creator.create_blog(project, in_place=True, title='Another blog')
            self.assertEqual((project / 'blog.json').read_bytes(), original)
            self.assertEqual(source.read_text(encoding='utf-8'), '# 文章')

    def test_in_place_rejects_output_conflicts_before_writing_settings(self):
        for name in ('html', 'static', 'build-report.json', 'resource', 'blog.json'):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                project = Path(directory)
                (project / name).write_bytes(b'keep')
                with self.assertRaises(ValueError):
                    creator.create_blog(project, in_place=True)
                self.assertEqual(list(project.iterdir()), [project / name])
                self.assertEqual((project / name).read_bytes(), b'keep')

    def test_invalid_url_theme_or_language_does_not_create_project(self):
        with tempfile.TemporaryDirectory() as directory:
            for settings in [dict(site_url='not-a-url'), dict(theme='../escape'), dict(theme='missing-theme'),
                             dict(default_language='unknown')]:
                project = Path(directory) / 'new-blog'
                with self.subTest(settings=settings), self.assertRaises(ValueError):
                    creator.create_blog(project, **settings)
                self.assertFalse(project.exists())
