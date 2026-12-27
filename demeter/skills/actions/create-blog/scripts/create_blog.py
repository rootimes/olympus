"""Create a new independent Demeter blog from an installed site template."""

import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import shutil
from string import Template
import sys

# Installed plugins flatten skills/actions/<name> to skills/<name>.
PLUGIN = next(p for p in Path(__file__).resolve().parents if p.name == "skills").parent
sys.path.insert(0, str(PLUGIN / "scripts"))
from demeter_core import require_runtime, staging
from demeter_core.blog import MARKER, build_site, initialize_project, is_link, new_config, plugin_root
from demeter_core.site_environment import DEFAULT_SITE_URL


def write_markdown(path, metadata, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    # JSON scalar values are also valid YAML; no third-party parser is needed to scaffold.
    header = '\n'.join(key + ': ' + json.dumps(value, ensure_ascii=False) for key, value in metadata.items())
    path.write_text('---\n' + header + '\n---\n\n' + body.rstrip() + '\n', encoding='utf-8')


def create_blog(destination, *, demeter=None, theme='code-icu', title=None, copyright=None,
                default_language=None, site_url=DEFAULT_SITE_URL, empty=False, in_place=False):
    root = plugin_root(demeter)
    requested = Path(destination).expanduser()
    if is_link(requested):
        raise ValueError('Blog destination cannot be a symbolic link or junction.')
    destination = requested.resolve()
    config = new_config(root, theme=theme, title=title, copyright=copyright,
                        default_language=default_language, site_url=site_url,
                        in_place_directory=destination if in_place else None)
    result = {'project': str(destination), 'theme': theme, 'languages': list(config['languages']),
              'default_language': config['default_language'], 'examples': not (empty or in_place)}
    if in_place:
        initialize_project(destination, config)
        return result
    template = root / 'templates/blog' / theme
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
        readme = Path(__file__).resolve().parents[1] / 'templates/project-readme.md'
        guide = Template(readme.read_text(encoding='utf-8')).substitute(title=config['title'], theme=theme)
        (stage / 'README.md').write_text(guide, encoding='utf-8')
        if destination.exists() or destination.is_symlink():
            raise ValueError('Blog destination was created by another process; nothing was replaced.')
        stage.rename(destination)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--demeter', type=Path)
    parser.add_argument('--theme', default='code-icu')
    parser.add_argument('--title')
    parser.add_argument('--copyright')
    parser.add_argument('--default-language')
    parser.add_argument('--site-url', default=DEFAULT_SITE_URL)
    parser.add_argument('--in-place', action='store_true', help='Add blog.json to an existing directory without any examples')
    parser.add_argument('--empty', action='store_true', help='Create homepages without example articles or records')
    parser.add_argument('--build', action='store_true', help='Also build html/ and static/ after creating the blog')
    args = parser.parse_args()
    if args.build:
        require_runtime("markdown_it", "minify_html", "yaml")
    try:
        root = plugin_root(args.demeter)
        result = create_blog(args.destination, demeter=root, theme=args.theme, title=args.title,
                             copyright=args.copyright, default_language=args.default_language,
                             site_url=args.site_url, empty=args.empty, in_place=args.in_place)
        if args.build:
            result['build'] = build_site(Path(result['project']), demeter=root)
        print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    except (ValueError, OSError) as error:
        parser.exit(1, str(error) + '\n')


if __name__ == '__main__':
    main()
