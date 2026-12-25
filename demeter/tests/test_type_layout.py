import importlib.util
from pathlib import Path
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / "skills/actions/render-markdown/scripts"
spec = importlib.util.spec_from_file_location("type_stats", Path(__file__).resolve().parents[1] / "scripts/demeter_core/type_statistics.py")
statistics = importlib.util.module_from_spec(spec)
spec.loader.exec_module(statistics)
spec = importlib.util.spec_from_file_location("renderer", SCRIPTS / "render_markdown.py")
renderer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(renderer)


class TypingLayoutTests(unittest.TestCase):
    def test_axis_range_focuses_on_observed_values(self):
        for values, ceiling in (([45, 60, 71], None), ([95, 97, 100], 100), ([60], None), ([0], None), ([100], 100)):
            with self.subTest(values=values):
                lower, upper = statistics.axis_range(values, ceiling=ceiling)
                self.assertLess(upper - lower, 50)
                self.assertLessEqual(lower, min(values))
                self.assertGreaterEqual(upper, max(values))
                self.assertGreater(upper, lower)
                self.assertGreaterEqual(lower, 0)
                if ceiling is not None:
                    self.assertLessEqual(upper, ceiling)

    def test_missing_days_are_not_zero_and_do_not_connect_trend_lines(self):
        source = '| 日期 | WPM | acc |\n| --- | --- | --- |\n| 2026-01-01 | 060 | 090 |\n| 2026-01-02 | - | - |\n| 2026-01-03 | 080 | 100 |\n'
        _, context = statistics.prepare(source, "zh-TW")
        dashboard = context["statistics"]
        self.assertIn('<strong>2</strong>', dashboard)
        self.assertIn('<strong>70.0</strong>', dashboard)
        self.assertIn('<strong>95.0%</strong>', dashboard)
        self.assertNotIn('class="trend"', dashboard)
        self.assertEqual(dashboard.count('<svg '), 2)

    def test_malformed_hugo_separator_is_normalized_and_notes_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "typing.md"
            source.write_text('---\ntitle: Typing\nlayout: type\nlang: en-US\n---\n| Date | WPM | acc |\n| --- | --- | --- | --- |\n| 2026-01-01 | 060 | 090 | quote practice |\n', encoding="utf-8")
            renderer.render_markdown(source, root / "html")
            html = (root / "html/index.html").read_text(encoding="utf-8")
            self.assertIn('<table>', html)
            self.assertIn('quote practice', html)
            self.assertIn('Average accuracy', html)
            result = renderer.compiler.build_static(root / "html", root / "static")
            self.assertGreater(result["saved_bytes"], 0)

    def test_empty_template_and_invalid_populated_records(self):
        _, context = statistics.prepare('| 日期 | WPM | acc |\n| --- | --- | --- |\n| 202x-01-01 | - | - |\n', 'zh-TW')
        dashboard = context["statistics"]
        self.assertIn('尚無有效的練習紀錄', dashboard)
        self.assertNotIn('<svg ', dashboard)
        for row in ('2026-01-01 | 60 | 101', '202x-01-01 | 60 | 90', '2026-01-01 | -1 | 90'):
            with self.subTest(row=row), self.assertRaises(ValueError):
                statistics.prepare('| 日期 | WPM | acc |\n| --- | --- | --- |\n| ' + row + ' |', 'en')


if __name__ == '__main__':
    unittest.main()
