import importlib.util
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "skills/actions/compile-article/scripts/compile_article.py"
spec = importlib.util.spec_from_file_location("demeter_compiler", SCRIPT)
compiler = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compiler)


class ArticleParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.links = []
        self.code = ""
        self.in_pre = False
        self.title = ""
        self.in_title = False

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        if tag == "pre":
            self.in_pre = True
        if tag == "title":
            self.in_title = True
        if tag == "a":
            self.links.append(dict(attrs).get("href"))

    def handle_endtag(self, tag):
        if tag == "pre":
            self.in_pre = False
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_pre:
            self.code += data
        if self.in_title:
            self.title += data


class CompilerTests(unittest.TestCase):
    def test_only_legacy_markdown_input_uses_the_shared_renderer(self):
        from demeter_core import renderer

        with patch.object(renderer, "render_document", wraps=renderer.render_document) as render:
            plain, _ = compiler.compile_document("# Title", minify=False)
            render.assert_called_once()
            render.reset_mock()
            with tempfile.TemporaryDirectory() as directory:
                source = Path(directory) / "html"
                source.mkdir()
                (source / "index.html").write_text(plain, encoding="utf-8")
                compiler.build_static(source, Path(directory) / "static")
                render.assert_not_called()

    def test_static_build_keeps_authored_layout_and_copies_assets(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, output = root / "html", root / "static"
            (source / "assets").mkdir(parents=True)
            (root / "resource").mkdir()
            original_resource = root / "resource" / "source.md"
            original_resource.write_text("# 原始資料\n", encoding="utf-8")
            document = '''<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<style>.layout { display: grid; gap: 20px; } .hero { color: #123456; }</style>
</head><body><main class="layout"><aside>導讀</aside>
<article class="hero"><h1>AI 整理後的文章</h1><img src="assets/image.png" alt="示意">
<pre><code>if ready:\n    print("hello")\n</code></pre></article>
</main></body></html>'''
            (source / "index.html").write_text(document, encoding="utf-8")
            image = b"binary-image-fixture"
            (source / "assets/image.png").write_bytes(image)
            result = compiler.build_static(source, output)
            rendered = (output / "index.html").read_text(encoding="utf-8")
            self.assertIn('class=layout', rendered)
            self.assertIn('class=hero', rendered)
            self.assertIn('display:grid', rendered)
            parsed = ArticleParser()
            parsed.feed(rendered)
            self.assertIn('aside', parsed.tags)
            self.assertEqual(parsed.code, 'if ready:\n    print("hello")\n')
            self.assertEqual((output / "assets/image.png").read_bytes(), image)
            self.assertEqual((source / "index.html").read_text(encoding="utf-8"), document)
            self.assertEqual(original_resource.read_text(encoding="utf-8"), "# 原始資料\n")
            self.assertFalse((output / "resource").exists())
            self.assertEqual(result['file_count'], 2)
            self.assertGreater(result['saved_bytes'], 0)
            (source / "assets/image.png").unlink()
            compiler.build_static(source, output, force=True)
            self.assertFalse((output / "assets/image.png").exists())

    def test_static_build_rejects_overlap_and_unmanaged_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / 'html'
            source.mkdir()
            (source / 'index.html').write_text('<h1>Article</h1>', encoding='utf-8')
            for destination in (source, source / 'static', root):
                with self.assertRaises(ValueError):
                    compiler.build_static(source, destination, force=True)
            output = root / 'static'
            output.mkdir()
            (output / 'keep.txt').write_text('keep', encoding='utf-8')
            with self.assertRaises(ValueError):
                compiler.build_static(source, output, force=True)
            self.assertEqual((output / 'keep.txt').read_text(), 'keep')

    def test_failed_rebuild_preserves_previous_static_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, output = root / 'html', root / 'static'
            source.mkdir()
            (source / 'index.html').write_text('<h1>Article</h1>', encoding='utf-8')
            compiler.build_static(source, output)
            previous = (output / 'index.html').read_bytes()
            (source / 'invalid.html').write_bytes(b'\xff')
            with self.assertRaises(UnicodeError):
                compiler.build_static(source, output, force=True)
            self.assertEqual((output / 'index.html').read_bytes(), previous)

    def test_minification_preserves_article_structure_links_and_code(self):
        source = """# 測試 **文章**

這是含有 [來源](https://example.com/source?a=1&b=2) 的文章。

| 欄位 | 值 |
| --- | --- |
| 名稱 | Demeter |

```python
if ready:
    print("<hello>  world")
```

<script>alert('raw HTML')</script>
"""
        plain, plain_bytes = compiler.compile_document(source, minify=False)
        compact, original_bytes = compiler.compile_document(source)
        self.assertEqual(plain_bytes, original_bytes)
        self.assertLess(len(compact.encode("utf-8")), original_bytes)
        parsed = ArticleParser()
        parsed.feed(compact)
        self.assertEqual(parsed.title, "測試 文章")
        self.assertIn("table", parsed.tags)
        self.assertIn("article", parsed.tags)
        self.assertIn("https://example.com/source?a=1&b=2", parsed.links)
        self.assertEqual(parsed.code, 'if ready:\n    print("<hello>  world")\n')
        self.assertNotIn("script", parsed.tags)
        self.assertNotIn("link", parsed.tags)

    def test_cli_preserves_markdown_and_requires_explicit_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "article.md"
            original = "# 文章\n\n內容。\n"
            source.write_text(original, encoding="utf-8")
            command = [sys.executable, str(SCRIPT), str(source)]
            first = subprocess.run(command, capture_output=True)
            self.assertEqual(first.returncode, 0, first.stderr)
            html = source.with_suffix(".html").read_bytes()
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
            self.assertEqual(source.with_suffix(".html").read_bytes(), html)
            self.assertNotEqual(subprocess.run(command + ["--output", str(source), "--force"], capture_output=True).returncode, 0)
            self.assertEqual(source.read_text(encoding="utf-8"), original)
            self.assertEqual(subprocess.run(command + ["--force"], capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
