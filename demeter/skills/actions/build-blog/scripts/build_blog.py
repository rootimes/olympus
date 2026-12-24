"""Build a multilingual Demeter blog into editable html/ and compact static/."""

import argparse
from collections import defaultdict
from html import escape
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import quote, unquote, urlsplit


MARKER = '.demeter-blog.json'
HUGO_MARKER = '.demeter-hugo.json'
HTML_MARKER = '.demeter-html.json'


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def plugin_root(demeter=None):
    candidates = [Path(demeter).resolve()] if demeter else Path(__file__).resolve().parents
    for candidate in candidates:
        if (candidate / 'templates/layouts').is_dir() and (candidate / 'skills').is_dir():
            return candidate
    raise ValueError('Cannot find Demeter templates and skills; provide --demeter.')


def load_renderer(demeter):
    for relative in ('skills/actions/render-markdown/scripts/render_markdown.py',
                     'skills/render-markdown/scripts/render_markdown.py'):
        source = demeter / relative
        if source.is_file():
            return load_module('demeter_blog_renderer', source)
    raise ValueError('Demeter render-markdown action is missing.')


def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2, default=str) + '\n'


def relative_url(target, current):
    return quote(Path(os.path.relpath(target, current.parent)).as_posix(), safe='/')


def is_link(path):
    return path.is_symlink() or (hasattr(path, 'is_junction') and path.is_junction())


def check_regular_tree(path):
    if is_link(path) or any(is_link(child) for child in path.rglob('*')):
        raise ValueError(f'Blog inputs and outputs cannot contain symbolic links or junctions: {path}')


def load_config(project, *, demeter=None, renderer=None):
    path = project / MARKER
    if is_link(path):
        raise ValueError('The blog configuration must be a regular file.')
    if path.exists():
        config = json.loads(path.read_text(encoding='utf-8-sig'))
    else:
        legacy = project / HUGO_MARKER
        if is_link(legacy):
            raise ValueError('The Hugo import configuration must be a regular file.')
        if not legacy.is_file():
            raise ValueError('Expected a .demeter-blog.json project or a Demeter .demeter-hugo.json import.')
        manifest = json.loads(legacy.read_text(encoding='utf-8-sig'))
        if not isinstance(manifest, dict) or manifest.get('generator') != 'demeter-hugo-v1':
            raise ValueError('Expected a valid demeter-hugo-v1 import configuration.')
        root = plugin_root(demeter)
        config = json.loads((root / 'templates/blog/code-icu/theme.json').read_text(encoding='utf-8'))['defaults']
        config.update(generator='demeter-blog-v1', theme='code-icu',
                      languages=manifest.get('languages'), default_language=manifest.get('default_language'))
        # Validate the language before using it as part of a source path.
        default = config['default_language']
        if isinstance(default, str) and re.fullmatch(r'[A-Za-z]{2,8}(?:-[A-Za-z0-9]{1,8})*', default):
            check_regular_tree(project / 'pages')
            home = project / 'pages' / f'home.{default}.md'
            if home.is_file():
                parser = renderer or load_renderer(root)
                metadata, _ = parser.parse_frontmatter(home.read_text(encoding='utf-8-sig'))
                if 'title' in metadata:
                    config['title'] = metadata['title']
    if not isinstance(config, dict) or config.get('generator') != 'demeter-blog-v1':
        raise ValueError('Expected a demeter-blog-v1 project configuration.')
    if not isinstance(config.get('theme'), str) or not re.fullmatch(r'[a-z0-9][a-z0-9-]*', config['theme']):
        raise ValueError('Blog theme must use lowercase letters, digits and hyphens.')
    for field in ('title', 'copyright', 'default_language'):
        if not isinstance(config.get(field), str) or not config[field].strip():
            raise ValueError(f'Blog {field} must be a nonempty string.')
    languages = config.get('languages')
    if not isinstance(languages, dict) or not languages:
        raise ValueError('Blog languages must map language codes to display names.')
    for code, label in languages.items():
        if (not isinstance(code, str) or not re.fullmatch(r'[A-Za-z]{2,8}(?:-[A-Za-z0-9]{1,8})*', code)
                or code.casefold() in ('assets', 'original') or not isinstance(label, str) or not label.strip()):
            raise ValueError('Invalid blog language code or display name.')
    if len({code.casefold() for code in languages}) != len(languages):
        raise ValueError('Blog language codes must be unique ignoring case.')
    if config['default_language'] not in languages:
        raise ValueError('The default language must be in languages.')
    description = config.get('description', '')
    if not isinstance(description, (str, dict)) or (isinstance(description, dict)
            and any(key not in languages or not isinstance(value, str) for key, value in description.items())):
        raise ValueError('Blog description must be text or a mapping of configured languages to text.')
    return config


def is_listing_entry(page, language):
    metadata = page['metadata']
    return (page['lang'] == language and metadata.get('layout', 'article') in ('article', 'type')
            and not metadata.get('draft', False) and not metadata.get('hugo_section', False)
            and metadata.get('listed', True))


def is_hugo_listing_entry(page, language):
    """Keep existing Hugo imports' posts/type-only collection rules."""
    return (page['lang'] == language and page['key'].startswith(('posts/', 'type/'))
            and not page['metadata'].get('draft', False)
            and not page['metadata'].get('hugo_section', False))


def validate_metadata(metadata, source, lang):
    if metadata.get('lang', lang) != lang:
        raise ValueError(f'Frontmatter lang must match its source directory: {source}')
    for field in ('draft', 'listed', 'hugo_section'):
        if field in metadata and not isinstance(metadata[field], bool):
            raise ValueError(f'Frontmatter {field} must be a boolean: {source}')
    identity = metadata.get('translation_key')
    if identity is not None and (not isinstance(identity, str) or not identity.strip()):
        raise ValueError(f'Frontmatter translation_key must be a nonempty string: {source}')


def validate_assets(source, body, project):
    """Only referenced public resource/assets files can enter generated output."""
    from markdown_it import MarkdownIt
    for token in MarkdownIt('commonmark', {'html': False}).enable('table').parse(body):
        for child in token.children or []:
            attribute = {'image': 'src', 'link_open': 'href'}.get(child.type)
            url = child.attrGet(attribute) if attribute else None
            if not url:
                continue
            parsed = urlsplit(url)
            if parsed.scheme or parsed.netloc or not parsed.path or parsed.path.startswith('/'):
                continue
            path = (source.parent / unquote(parsed.path)).resolve()
            try:
                relative = path.relative_to(project)
            except ValueError as error:
                raise ValueError(f'Local asset must stay in the blog project: {url}') from error
            if (relative.parts[0] not in ('resource', 'assets') or 'original' in relative.parts
                    or any(part.startswith('.') for part in relative.parts)):
                raise ValueError(f'Local asset references private or unsupported source files: {url}')


def validate_output(project, name, marker, generator):
    path = project / name
    if is_link(path):
        raise ValueError(f'{name}/ cannot be a symbolic link or junction.')
    if not path.exists():
        return
    if not path.is_dir() or is_link(path):
        raise ValueError(f'{name}/ must be a regular generated directory.')
    check_regular_tree(path)
    try:
        value = json.loads((path / marker).read_text(encoding='utf-8'))
    except (OSError, ValueError) as error:
        raise ValueError(f'Refusing to replace an unmanaged {name}/ directory.') from error
    if not isinstance(value, dict) or value.get('generator') != generator:
        raise ValueError(f'Refusing to replace an unmanaged {name}/ directory.')


def build_site(project, renderer=None, demeter=None):
    original = Path(project).expanduser().absolute()
    if is_link(original):
        raise ValueError('The project root cannot be a symbolic link or junction.')
    project = original.resolve()
    if is_link(project / '.env') or is_link(project / 'build-report.json'):
        raise ValueError('Build configuration and report must be regular files.')
    if (project / 'build-report.json').exists() and not (project / 'build-report.json').is_file():
        raise ValueError('build-report.json must be a regular file.')
    root = plugin_root(demeter)
    renderer = renderer or load_renderer(root)
    legacy = not (project / MARKER).exists()
    config = load_config(project, demeter=root, renderer=renderer)
    listing_entry = is_hugo_listing_entry if legacy else is_listing_entry
    html_generator = 'demeter-hugo-html-v1' if legacy else 'demeter-blog-html-v1'
    theme = root / 'templates/blog' / config['theme']
    if not (theme / 'theme.json').is_file() or not (theme / 'scripts/site_chrome.py').is_file():
        raise ValueError(f'Blog theme is missing its metadata or renderer: {config["theme"]}')
    scripts = Path(__file__).resolve().parent
    discovery = load_module('demeter_blog_discovery', scripts / 'site_discovery.py')
    environment = load_module('demeter_blog_environment', scripts / 'site_environment.py')
    base_url = discovery.normalize_base_url(environment.load_site_url(project))
    chrome = load_module('demeter_blog_chrome', theme / 'scripts/site_chrome.py')
    for folder in ('resource', 'pages', 'assets', 'components'):
        check_regular_tree(project / folder)
    validate_output(project, 'html', HTML_MARKER, html_generator)
    validate_output(project, 'static', renderer.compiler.MANIFEST, 'demeter-static-v1')
    languages = list(config['languages'])
    home_sources = {}
    for lang in languages:
        source = project / 'pages' / f'home.{lang}.md'
        if not source.is_file():
            raise ValueError(f'Missing language homepage: {source}')
        metadata, body = renderer.parse_frontmatter(source.read_text(encoding='utf-8-sig'))
        validate_metadata(metadata, source, lang)
        validate_assets(source, body, project)
        home_sources[lang] = source
    pages, drafts, groups, identities = [], [], defaultdict(dict), set()
    resource = project / 'resource'
    for source in sorted(resource.rglob('*')):
        if not source.is_file() or source.suffix.lower() not in ('.md', '.markdown'):
            continue
        relative = source.relative_to(resource)
        if relative.parts[0] in ('original', 'assets'):
            continue
        if len(relative.parts) < 2 or relative.parts[0] not in languages:
            raise ValueError(f'Content language is not configured: {relative}')
        if any(part.startswith('.') or ':' in part or '\\' in part for part in relative.parts):
            raise ValueError(f'Invalid content route: {relative}')
        lang = relative.parts[0]
        key = Path(*relative.parts[1:]).with_suffix('').as_posix()
        route = Path(lang) / key / 'index.html'
        if key == 'rss.xml' or key == 'index.html' or key.split('/')[0] == 'page':
            raise ValueError(f'Content route is reserved for site navigation: {relative}')
        identity = route.as_posix().casefold()
        if identity in identities:
            raise ValueError(f'Duplicate content route: {relative}')
        identities.add(identity)
        metadata, body = renderer.parse_frontmatter(source.read_text(encoding='utf-8-sig'))
        validate_metadata(metadata, source, lang)
        if metadata.get('draft', False):
            drafts.append(source.relative_to(project).as_posix())
            continue
        validate_assets(source, body, project)
        metadata = {**metadata, 'lang': lang, 'layout': metadata.get('layout', 'article')}
        page = dict(source=source, metadata=metadata, body=body, route=route, lang=lang, key=key)
        translation = metadata.get('translation_key', key)
        if lang in groups[translation]:
            raise ValueError(f'Duplicate translation: {translation}/{lang}')
        groups[translation][lang] = page
        pages.append(page)
    with renderer.compiler.staging_directory(prefix='.demeter-site-', dir=project) as temporary:
        temporary = Path(temporary)
        stage = temporary / 'html'
        stage.mkdir()
        asset_root = stage / '_site'
        favicon = project / 'resource/original/static/favicon.ico' if legacy else None
        if favicon is not None and favicon.is_file():
            shutil.copy2(favicon, stage / 'favicon.ico')
        chrome.copy_assets(asset_root, favicon=favicon, project_root=project, site=config)
        homepages = {lang: (config['languages'][lang], stage / lang / 'index.html') for lang in languages}
        for lang in languages:
            search = []
            for page in pages:
                if not listing_entry(page, lang):
                    continue
                metadata = page['metadata']
                search.append(dict(title=metadata.get('title', page['key']), description=metadata.get('description', ''),
                                   date=str(metadata.get('date') or ''), tags=renderer.article_metadata.labels(metadata.get('tags'), 'tags'),
                                   text=re.sub(r'\s+', ' ', page['body']),
                                   href=relative_url(stage / page['route'], asset_root / f'search.{lang}.json')))
            (asset_root / f'search.{lang}.json').write_text(json_text(search), encoding='utf-8')
        warnings = []
        for page in pages:
            destination = stage / page['route']
            translations = groups[page['metadata'].get('translation_key', page['key'])]
            alternate = ''.join('<link rel="alternate" hreflang="' + escape(lang, quote=True) + '" href="'
                                + escape(relative_url(stage / other['route'], destination), quote=True) + '">'
                                for lang, other in translations.items())
            children = [other for other in pages if other['lang'] == page['lang'] and other['key'].startswith(page['key'] + '/')]
            listing = ('<ul>' + ''.join('<li><a href="' + escape(relative_url(stage / other['route'], destination), quote=True) + '">'
                                       + escape(str(other['metadata'].get('title', other['key']))) + '</a></li>' for other in children)
                       + '</ul>') if page['metadata'].get('hugo_section') else ''
            context = chrome.context(destination, page['lang'], page['metadata'].get('title', page['key']), homepages,
                                     {lang: stage / other['route'] for lang, other in translations.items()}, asset_root, relative_url,
                                     layout=page['metadata']['layout'], discovery_root=stage, project_root=project, site=config)
            result = renderer.render_markdown(page['source'], destination.parent, lang=page['lang'],
                                              page_context={**context, 'alternate_links': alternate, 'section_links': listing})
            warnings.extend(result['warnings'])
        home_routes = {}
        for lang in languages:
            count = sum(listing_entry(page, lang) for page in pages)
            page_count = max(1, (count + renderer.home_collection.PAGE_SIZE - 1) // renderer.home_collection.PAGE_SIZE)
            home_routes[lang] = [stage / lang / 'index.html'] + [stage / lang / 'page' / str(number) / 'index.html' for number in range(2, page_count + 1)]
        homes = [(destination, lang, number) for lang, routes in home_routes.items() for number, destination in enumerate(routes, 1)]
        homes.append((stage / 'index.html', config['default_language'], 1))
        for destination, lang, number in homes:
            entries = [dict(title=page['metadata'].get('title', page['key']), description=page['metadata'].get('description', ''),
                            date=str(page['metadata'].get('date') or ''), tags=renderer.article_metadata.labels(page['metadata'].get('tags'), 'tags'),
                            href=relative_url(stage / page['route'], destination)) for page in pages if listing_entry(page, lang)]
            alternate = ''.join('<link rel="alternate" hreflang="' + escape(code, quote=True) + '" href="'
                                + escape(relative_url(home, destination), quote=True) + '">' for code, (_, home) in homepages.items())
            context = chrome.context(destination, lang, config['title'], homepages,
                                     {code: home for code, (_, home) in homepages.items()}, asset_root, relative_url,
                                     is_home=number == 1, layout='home', discovery_root=stage, project_root=project, site=config)
            result = renderer.render_markdown(home_sources[lang], destination.parent, title=config['title'], lang=lang, layout='home',
                                              collection={'entries': entries, 'page': number,
                                                          'page_links': [relative_url(route, destination) + '#articles' for route in home_routes[lang]]},
                                              page_context={**context, 'alternate_links': alternate})
            warnings.extend(result['warnings'])
        discovery_report = discovery.write_discovery(stage, base_url=base_url, title=config['title'],
                                                     description=config.get('description', ''),
                                                     default_language=config['default_language'], pages=pages,
                                                     home_routes=home_routes, is_listing_entry=listing_entry)
        (stage / HTML_MARKER).write_text(json_text({'generator': html_generator}), encoding='utf-8')
        built = renderer.compiler.build_static(stage, temporary / 'static')
        built.update(source=str(project / 'html'), output=str(project / 'static'))
        report = dict(generator='demeter-hugo-v1' if legacy else 'demeter-blog-v1', pages=len(pages), drafts_excluded=drafts, home_pages=len(languages),
                      listing_pages=sum(map(len, home_routes.values())), languages=languages,
                      translation_groups=sum(len(group) > 1 for group in groups.values()), warnings=sorted(set(warnings)),
                      discovery=discovery_report, build=built)
        (temporary / 'build-report.json').write_text(json_text(report), encoding='utf-8')
        # All content and configuration have been checked before replacing any prior output.
        moved = []
        try:
            for name in ('html', 'static', 'build-report.json'):
                destination = project / name
                previous = temporary / ('previous-' + name)
                if destination.exists():
                    destination.replace(previous)
                moved.append((destination, previous))
                (temporary / name).replace(destination)
        except OSError:
            for destination, previous in reversed(moved):
                if destination.exists():
                    destination.replace(temporary / ('failed-' + destination.name))
                if previous.exists():
                    previous.replace(destination)
            raise
    return report


def main():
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
        raise SystemExit('Install Demeter to prepare its blog build runtime.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', type=Path)
    parser.add_argument('--demeter', type=Path, help='Override the Demeter plugin root')
    args = parser.parse_args()
    try:
        print(json_text(build_site(args.project, demeter=args.demeter)))
    except (OSError, ValueError, UnicodeError, TypeError, KeyError) as error:
        parser.exit(1, f'Cannot build blog: {error}\n')


if __name__ == '__main__':
    main()
