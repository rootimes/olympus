"""Create a new independent Demeter blog from an installed site template."""

import argparse
from datetime import datetime, timedelta, timezone
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys


MARKER = '.demeter-blog.json'


def find_demeter(root=None):
    candidates = [Path(root).expanduser().resolve()] if root is not None else Path(__file__).resolve().parents
    for candidate in candidates:
        if (candidate / 'templates/blog').is_dir() and (candidate / 'skills').is_dir():
            return candidate
    raise ValueError('Cannot find Demeter. Use --demeter with its source or installed plugin directory.')


def load_build_module(root):
    source = root / 'skills/actions/build-blog/scripts/build_blog.py'
    if not source.is_file():
        source = root / 'skills/build-blog/scripts/build_blog.py'
    spec = importlib.util.spec_from_file_location('demeter_create_blog_builder', source)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write_markdown(path, metadata, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    # JSON scalar values are also valid YAML; no third-party parser is needed to scaffold.
    header = '\n'.join(key + ': ' + json.dumps(value, ensure_ascii=False) for key, value in metadata.items())
    path.write_text('---\n' + header + '\n---\n\n' + body.rstrip() + '\n', encoding='utf-8')


def create_blog(destination, *, demeter=None, theme='code-icu', title=None, copyright=None,
                default_language=None, site_url='http://localhost:8877/', empty=False):
    root = find_demeter(demeter)
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', theme):
        raise ValueError('Theme name must use lowercase letters, digits and hyphens.')
    template = root / 'templates/blog' / theme
    metadata_path = template / 'theme.json'
    if not metadata_path.is_file():
        raise ValueError(f'Blog theme does not exist: {theme}')
    config = json.loads(metadata_path.read_text(encoding='utf-8'))['defaults']
    config.update(generator='demeter-blog-v1', theme=theme)
    for key, value in [('title', title), ('copyright', copyright), ('default_language', default_language)]:
        if value is not None:
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f'{key} must be a nonempty string.')
            config[key] = value.strip()
    if config['default_language'] not in config['languages']:
        raise ValueError('Default language must be one of the template languages.')
    # Use the same URL validator as build-blog before creating any destination files.
    builder_source = root / 'skills/actions/build-blog/scripts/site_discovery.py'
    if not builder_source.is_file():
        builder_source = root / 'skills/build-blog/scripts/site_discovery.py'
    spec = importlib.util.spec_from_file_location('demeter_create_blog_discovery', builder_source)
    discovery = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(discovery)
    public_url = discovery.normalize_base_url(site_url)
    staging_source = root / 'skills/actions/compile-article/scripts/staging.py'
    if not staging_source.is_file():
        staging_source = root / 'skills/compile-article/scripts/staging.py'
    staging_spec = importlib.util.spec_from_file_location('demeter_create_blog_staging', staging_source)
    staging = importlib.util.module_from_spec(staging_spec)
    staging_spec.loader.exec_module(staging)
    requested = Path(destination).expanduser()
    if requested.is_symlink():
        raise ValueError('Blog destination cannot be a symbolic link.')
    destination = requested.resolve()
    if destination.exists():
        raise ValueError('Blog destination already exists. Choose a new directory; existing projects are never overwritten.')
    destination.parent.mkdir(parents=True, exist_ok=True)
    with staging.staging_directory(prefix='.demeter-create-blog-', dir=destination.parent) as temporary:
        stage = Path(temporary) / 'blog'
        stage.mkdir()
        for name in ('assets', 'components', 'pages'):
            shutil.copytree(template / name, stage / name, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        for language in config['languages']:
            (stage / 'resource' / language).mkdir(parents=True)
            home = stage / 'pages' / f'home.{language}.md'
            if not home.is_file():
                raise ValueError(f'Theme is missing its {language} homepage.')
            document = home.read_text(encoding='utf-8')
            home.write_text(re.sub(r'(?m)^title:.*$', lambda match: 'title: ' + json.dumps(config['title'], ensure_ascii=False), document, count=1), encoding='utf-8')
        (stage / MARKER).write_text(json.dumps(config, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        (stage / '.env').write_text('SITE_URL=' + public_url + '\n', encoding='utf-8')
        (stage / '.env.example').write_text('# Public deployment URL, including its subpath.\nSITE_URL=https://example.com/\n', encoding='utf-8')
        (stage / '.gitignore').write_text('html/\nstatic/\nbuild-report.json\n__pycache__/\n*.pyc\n.env\n.env.*\n!.env.example\n', encoding='utf-8')
        if not empty:
            stamp = datetime.now(timezone(timedelta(hours=8))).date().isoformat()
            for language in config['languages']:
                chinese = language.lower().startswith('zh')
                write_markdown(stage / 'resource' / language / 'posts/welcome.md',
                               dict(title='開始寫作' if chinese else 'Welcome', date=stamp, layout='article',
                                    lang=language, translation_key='posts/welcome', draft=False,
                                    description='從 Markdown 開始，建立你的文章與筆記。' if chinese else 'Start writing articles and notes in Markdown.',
                                    tags=['notes']),
                               '## 開始寫作\n\n編輯 `resource/` 裡的 Markdown，再使用 Demeter 建置網站。\n\n## 選擇版型\n\n在 frontmatter 指定 `layout: article` 或 `layout: type`。'
                               if chinese else '## Start writing\n\nEdit Markdown in `resource/`, then build the site with Demeter.\n\n## Choose a layout\n\nSet `layout: article` or `layout: type` in frontmatter.')
            language = config['default_language']
            chinese = language.lower().startswith('zh')
            year = int(stamp[:4])
            write_markdown(stage / 'resource' / language / 'type/practice.md',
                           dict(title='打字練習範例' if chinese else 'Typing practice example', date=stamp,
                                layout='type', lang=language, translation_key='type/practice', draft=False,
                                description='示範資料，請替換為自己的紀錄。' if chinese else 'Example data; replace it with your own records.'),
                           f'| Date | WPM | acc |\n| --- | --- | --- |\n| {year}-01-01 | 60 | 97 |\n| {year}-01-02 | 65 | 98 |\n| {year}-01-03 | 62 | 99 |')
        (stage / 'README.md').write_text(
            '# ' + config['title'] + '\n\n'
            '這是獨立的 Demeter blog，已套用 `' + theme + '` 完整網站模板。\n\n'
            '編輯 `resource/<語言>/` 的 Markdown、`pages/home.<語言>.md` 首頁，以及 `.demeter-blog.json` 的網站設定。'
            '`assets/`、`components/` 可直接修改；`html/` 與 `static/` 是產物。範例文章與打字資料可刪除或替換。\n\n'
            '建置（`<Demeter>` 替換為來源或安裝後的 plugin 路徑；安裝版 skill 路徑省略 `actions/`）：\n\n'
            '```sh\npython <Demeter>/skills/actions/build-blog/scripts/build_blog.py .\n'
            'python -m http.server 8877 --bind 127.0.0.1 --directory static\n```\n\n'
            '使用已安裝 Demeter 依賴的 Python。瀏覽 `http://localhost:8877/`。'
            '正式部署前修改 `.env` 的 `SITE_URL` 再重建；CI 的同名環境變數優先。`.env` 不加入 Git，也不會部署。\n\n'
            '公開的 article/type 內容會列入首頁、搜尋和 RSS；`draft: true` 不發布，`listed: false` 保留公開頁但不列入列表。'
            '互譯版本使用相同 `translation_key`。各語言即使沒有文章也會有首頁與訂閱。\n\n'
            '建置自動產生分頁、語言搜尋索引、各語言 `rss.xml`、根目錄預設語言 `rss.xml` 與 `sitemap.xml`。'
            '頁面包含可拖曳的得墨忒耳閱讀工具、標籤搜尋與 type 圖表數值提示，不含 AI 問答。\n', encoding='utf-8')
        if destination.exists() or destination.is_symlink():
            raise ValueError('Blog destination was created by another process; nothing was replaced.')
        stage.rename(destination)
    return {'project': str(destination), 'theme': theme, 'languages': list(config['languages']),
            'default_language': config['default_language'], 'examples': not empty}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--demeter', type=Path)
    parser.add_argument('--theme', default='code-icu')
    parser.add_argument('--title')
    parser.add_argument('--copyright')
    parser.add_argument('--default-language')
    parser.add_argument('--site-url', default='http://localhost:8877/')
    parser.add_argument('--empty', action='store_true', help='Create homepages without example articles or records')
    parser.add_argument('--build', action='store_true', help='Also build html/ and static/ after creating the blog')
    args = parser.parse_args()
    if args.build:
        try:
            import markdown_it
            import minify_html
            import yaml
        except ImportError:
            home = Path(os.environ.get('CODEX_HOME', Path.home() / '.codex'))
            runtime = home / 'olympus/demeter/venv'
            python = runtime / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
            if python.is_file() and runtime.resolve() != Path(sys.prefix).resolve():
                raise SystemExit(subprocess.call([str(python), str(Path(__file__).resolve()), *sys.argv[1:]]))
            parser.exit(1, 'Install Demeter to prepare its blog build runtime.\n')
    try:
        root = find_demeter(args.demeter)
        result = create_blog(args.destination, demeter=root, theme=args.theme, title=args.title,
                             copyright=args.copyright, default_language=args.default_language,
                             site_url=args.site_url, empty=args.empty)
        if args.build:
            result['build'] = load_build_module(root).build_site(Path(result['project']), demeter=root)
        print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    except (ValueError, OSError) as error:
        parser.exit(1, str(error) + '\n')


if __name__ == '__main__':
    main()
