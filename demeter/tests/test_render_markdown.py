import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "skills/actions/render-markdown/scripts/render_markdown.py"
spec = importlib.util.spec_from_file_location("demeter_renderer", SCRIPT)
renderer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(renderer)


class RenderMarkdownTests(unittest.TestCase):
    def test_incomplete_dependency_retries_in_installed_runtime(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict("os.environ", {"CODEX_HOME": directory}):
            runtime = Path(directory) / "olympus/demeter/venv"
            python = runtime / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
            python.parent.mkdir(parents=True)
            python.touch()
            with patch("demeter_core.import_module", side_effect=ImportError("missing mdurl")), \
                    patch("demeter_core.subprocess.call", return_value=0) as retry, \
                    self.assertRaises(SystemExit) as result:
                renderer.require_runtime("markdown_it")
            retry.assert_called_once_with([str(python), *sys.argv])
            self.assertEqual(result.exception.code, 0)

    def test_duplicate_summary_does_not_repeat_or_remove_original_opening(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.md"
            source.write_text('---\ntitle: Article\ndescription: "This is important."\n---\n## Intro\n\nThis is **important**.\n\nKeep the rest.\n', encoding="utf-8")
            renderer.render_markdown(source, root / "html")
            html = (root / "html/index.html").read_text(encoding="utf-8")
            self.assertNotIn('<p class="article-description">', html)
            self.assertIn('This is <strong>important</strong>.', html)
            self.assertIn('Keep the rest.', html)

    def test_article_metadata_is_visible_and_escaped(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.md"
            source.write_text('---\ntitle: Article\nlayout: article\ndate: 2026-12-09\nauthor: Example Author\ncategories: [Engineering]\ntags: [Python, "<script>", Python]\ndescription: "A & B"\n---\n# Article\n\nBody.\n', encoding="utf-8")
            renderer.render_markdown(source, root / "html")
            html = (root / "html/index.html").read_text(encoding="utf-8")
            self.assertEqual(html.count('<h1>Article</h1>'), 1)
            self.assertIn('datetime="2026-12-09"', html)
            self.assertIn('Engineering', html)
            self.assertIn('Example Author', html)
            self.assertIn('A &amp; B', html)
            self.assertIn('&lt;script&gt;', html)
            self.assertEqual(html.count(' Python</button>'), 1)

    def test_article_rejects_structured_tags(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.md"
            source.write_text('---\ntags: {bad: data}\n---\n# Article\n', encoding="utf-8")
            with self.assertRaises(ValueError):
                renderer.render_markdown(source, root / "html")
            self.assertFalse((root / "html/index.html").exists())

    def test_registered_layout_supplies_its_own_template_context(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            layouts = root / "layouts"
            layouts.mkdir()
            (layouts / "custom.html").write_text(
                '<title>${title}</title><aside>${summary}</aside>${body}', encoding="utf-8")
            source = root / "source.md"
            source.write_text('---\nlayout: custom\n---\n# Original\n', encoding="utf-8")

            def prepare(markdown, lang, metadata):
                return markdown + '\nProcessed content.\n', {"summary": "Computed summary", "title": "Override"}

            with patch.dict(renderer.LAYOUT_PROCESSORS, {"custom": prepare}):
                renderer.render_markdown(source, root / "html", layouts_dir=layouts)
            html = (root / "html/index.html").read_text(encoding="utf-8")
            self.assertIn('<aside>Computed summary</aside>', html)
            self.assertIn('Processed content.', html)
            self.assertIn('<title>Original</title>', html)

    def test_frontmatter_selects_custom_layout_without_leaking_into_body(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            layouts = root / "layouts"
            layouts.mkdir()
            (layouts / "journal.html").write_text(
                '<html lang="${lang}"><title>${title}</title><section class="journal">${body}</section></html>',
                encoding="utf-8")
            source = root / "source.md"
            original = '\ufeff---\ntitle: "A & B <C>"\nlayout: journal\nlang: en\n---\n\n# 正文\n\n${title}\n'
            source.write_text(original, encoding="utf-8")
            result = renderer.render_markdown(source, root / "html", layouts_dir=layouts)
            html = (root / "html/index.html").read_text(encoding="utf-8")
            self.assertEqual(result["layout"], "journal")
            self.assertIn('class="journal"', html)
            self.assertIn('<title>A &amp; B &lt;C&gt;</title>', html)
            self.assertIn('<html lang="en">', html)
            self.assertNotIn("layout: journal", html)
            self.assertIn("${title}", html)
            self.assertEqual(source.read_text(encoding="utf-8"), original)

    def test_cli_fields_override_frontmatter(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.md"
            source.write_text('---\ntitle: From metadata\nlayout: unknown\nlang: fr\n---\n# Body\n', encoding="utf-8")
            command = [sys.executable, str(SCRIPT), str(source), "--output", str(root / "html"),
                       "--title", "Override", "--lang", "en", "--layout", "article"]
            result = subprocess.run(command, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            html = (root / "html/index.html").read_text(encoding="utf-8")
            self.assertIn('<title>Override</title>', html)
            self.assertIn('<html lang="en">', html)

    def test_invalid_frontmatter_or_layout_preserves_previous_page(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = root / "html"
            output.mkdir()
            destination = output / "index.html"
            destination.write_text("previous", encoding="utf-8")
            source = root / "source.md"
            for content in ('---\ntitle: Missing end', '---\ntitle: [invalid\n---\n',
                            '---\n- list\n---\n', '---\nlayout: 12\n---\n',
                            '---\nlayout: ../article\n---\n', '---\nlayout: unknown\n---\n'):
                with self.subTest(content=content):
                    source.write_text(content, encoding="utf-8")
                    with self.assertRaises(ValueError):
                        renderer.render_markdown(source, output, force=True)
                    self.assertEqual(destination.read_text(), "previous")

    def test_toml_frontmatter_and_static_packaging(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.md"
            source.write_text('+++\ntitle = "TOML title"\nlayout = "article"\n+++\n# Body\n\nContent.\n', encoding="utf-8")
            renderer.render_markdown(source, root / "html")
            result = renderer.compiler.build_static(root / "html", root / "static")
            html = (root / "static/index.html").read_text(encoding="utf-8")
            self.assertIn("TOML title", html)
            self.assertNotIn('layout =', html)
            self.assertGreater(result["saved_bytes"], 0)

    def test_article_and_relative_assets_are_portable(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            resource = root / "resource"
            resource.mkdir()
            image = b"image fixture"
            (resource / "image.png").write_bytes(image)
            (resource / "report.pdf").write_bytes(b"pdf fixture")
            source = resource / "source.md"
            original = '# 完整文章\n\n第一段。\n\n![圖片](image.png)\n\n[附件](report.pdf#page=2)\n\n[遠端](https://example.com/)\n\n最後一段。\n'
            source.write_text(original, encoding="utf-8")
            output = root / "html"
            result = renderer.render_markdown(source, output)
            html = (output / "index.html").read_text(encoding="utf-8")
            self.assertIn('<title>完整文章</title>', html)
            self.assertLess(html.index("第一段。"), html.index("最後一段。"))
            self.assertIn("#page=2", html)
            self.assertIn("https://example.com/", html)
            self.assertEqual(result["asset_count"], 2)
            self.assertEqual(next((output / "assets").glob("*.png")).read_bytes(), image)
            self.assertEqual(source.read_text(encoding="utf-8"), original)
            self.assertNotIn('src="image.png"', html)
            self.assertFalse((root / "static").exists())

    def test_missing_asset_does_not_replace_existing_article(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.md"
            output = root / "html"
            output.mkdir()
            destination = output / "index.html"
            destination.write_text("previous", encoding="utf-8")
            source.write_text("![missing](missing.png)", encoding="utf-8")
            with self.assertRaises(ValueError):
                renderer.render_markdown(source, output, force=True)
            self.assertEqual(destination.read_text(), "previous")

    def test_cli_overwrite_and_page_link_warnings(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.md"
            source.write_text("# Title\n\n[next](next.md)\n", encoding="utf-8")
            output = root / "html"
            command = [sys.executable, str(SCRIPT), str(source), "--output", str(output),
                       "--title", "Custom", "--lang", "en"]
            result = subprocess.run(command, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(b"next.md", result.stdout)
            html = (output / "index.html").read_text(encoding="utf-8")
            self.assertIn('<html lang="en">', html)
            self.assertIn('<title>Custom</title>', html)
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
            self.assertEqual(subprocess.run(command + ["--force"], capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
