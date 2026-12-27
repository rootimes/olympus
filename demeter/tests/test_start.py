import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET


SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/start.py'


def start(project, answers=''):
    env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
    env.pop('SITE_URL', None)
    return subprocess.run(
        [sys.executable, '-B', str(SCRIPT), '--build-only'],
        cwd=project, env=env, input=answers, encoding='utf-8', capture_output=True, timeout=30,
    )


class StartBlogTests(unittest.TestCase):
    def test_build_alone_never_initializes_and_create_alone_never_builds(self):
        actions = SCRIPT.parents[1] / 'skills/actions'
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            def run(action, *args):
                entry = actions / action / 'scripts' / (action.replace('-', '_') + '.py')
                return subprocess.run([sys.executable, '-B', str(entry), '.', *args], cwd=project,
                                      capture_output=True, stdin=subprocess.DEVNULL, timeout=30)

            result = run('build-blog')
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b'blog.json', result.stderr)
            self.assertEqual(list(project.iterdir()), [])
            result = run('create-blog', '--in-place')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual({p.name for p in project.iterdir()}, {'blog.json', 'resource'})
            previous = (project / 'blog.json').read_bytes()
            self.assertNotEqual(run('create-blog', '--in-place').returncode, 0)
            self.assertEqual((project / 'blog.json').read_bytes(), previous)
            self.assertEqual({p.name for p in project.iterdir()}, {'blog.json', 'resource'})

    def test_enter_and_accept_all_defaults_create_empty_blog_in_place(self):
        for answers in ('\n\n\n\n', '全部用預設\n'):
            with self.subTest(answers=answers), tempfile.TemporaryDirectory() as directory:
                project = Path(directory) / '小島 手記'
                project.mkdir()
                result = start(project, answers)
                self.assertEqual(result.returncode, 0, result.stderr)
                config = json.loads((project / 'blog.json').read_text(encoding='utf-8'))
                self.assertEqual(config['generator'], 'demeter-blog-v1')
                self.assertEqual(config['title'], project.name)
                self.assertEqual(config['copyright'], project.name)
                self.assertEqual(config['default_language'], 'zh-TW')
                self.assertEqual(config['site_url'], 'http://localhost:8877/')
                self.assertEqual(set(config['languages']), {'zh-TW', 'en-US'})
                self.assertEqual(list((project / 'resource').iterdir()), [])
                self.assertTrue((project / 'static/index.html').is_file())
                self.assertEqual(ET.parse(project / 'static/rss.xml').findall('channel/item'), [])

    def test_invalid_language_and_url_retry_only_that_answer_then_build_existing_markdown(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            (project / 'resource').mkdir()
            originals = {'resource/note.md': '# Travel notes\n\n第一天。\n'.encode(),
                         'README.md': b'Original readme', 'notes.txt': b'Keep this'}
            for name, data in originals.items():
                (project / name).write_bytes(data)
            result = start(project, '海島日誌\n小明\nunknown\nen-US\nnot-a-url\nhttps://example.org/blog/\n')
            self.assertEqual(result.returncode, 0, result.stderr)
            config = json.loads((project / 'blog.json').read_text(encoding='utf-8'))
            self.assertEqual(config['title'], '海島日誌')
            self.assertEqual(config['copyright'], '小明')
            self.assertEqual(config['default_language'], 'en-US')
            self.assertEqual(config['site_url'], 'https://example.org/blog/')
            for name, data in originals.items():
                self.assertEqual((project / name).read_bytes(), data)
            self.assertEqual(set(p.name for p in project.iterdir()),
                             {'resource', 'README.md', 'notes.txt', 'blog.json', 'html', 'static', 'build-report.json'})
            self.assertIn('第一天。', (project / 'static/en-US/note/index.html').read_text(encoding='utf-8'))
            feed = ET.parse(project / 'static/rss.xml')
            self.assertEqual(feed.findtext('channel/link'), 'https://example.org/blog/en-US/index.html')
            self.assertEqual([item.findtext('title') for item in feed.findall('channel/item')], ['Travel notes'])

    def test_existing_config_rebuilds_without_answers_or_config_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            result = start(project, '自訂名稱\n\n\n\n')
            self.assertEqual(result.returncode, 0, result.stderr)
            before = (project / 'blog.json').read_bytes()
            self.assertEqual(json.loads(before)['copyright'], '自訂名稱')
            (project / 'resource/new.md').write_text('# 新文章\n', encoding='utf-8')
            result = start(project)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((project / 'blog.json').read_bytes(), before)
            self.assertTrue((project / 'static/zh-TW/new/index.html').is_file())

    def test_cancel_or_eof_leaves_no_partial_setup(self):
        for answers in ('My blog\n/cancel\n', 'My blog\nWriter\nzh-TW\n'):
            with self.subTest(answers=answers), tempfile.TemporaryDirectory() as directory:
                project = Path(directory)
                result = start(project, answers)
                self.assertNotIn('Traceback', result.stderr)
                self.assertEqual(list(project.iterdir()), [])

    def test_invalid_config_fails_without_starting_setup_or_rewriting_it(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            path = project / 'blog.json'
            path.write_bytes(b'{broken')
            result = start(project, '全部用預設\n')
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('blog.json', result.stdout + result.stderr)
            self.assertEqual(path.read_bytes(), b'{broken')
            self.assertEqual(list(project.iterdir()), [path])


if __name__ == '__main__':
    unittest.main()
