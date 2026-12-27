"""Build a multilingual Demeter blog into editable html/ and compact static/."""

from collections import defaultdict
from html import escape
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import sys
from urllib.parse import quote, unquote, urlsplit

from . import compiler, renderer as default_renderer, site_discovery as discovery, site_environment as environment
from .staging import staging_directory


MARKER = 'blog.json'
GENERATOR = 'demeter-blog-v1'
HTML_MARKER = '.demeter-html.json'
HTML_GENERATOR = 'demeter-blog-html-v1'


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def plugin_root(demeter=None):
    root = Path(demeter).expanduser().resolve() if demeter else Path(__file__).resolve().parents[2]
    if not (root / 'templates/layouts').is_dir() or not (root / 'skills').is_dir():
        raise ValueError('Cannot find Demeter templates and skills; provide --demeter.')
    return root


def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2, default=str) + '\n'


def relative_url(target, current):
    return quote(Path(os.path.relpath(target, current.parent)).as_posix(), safe='/')


def is_link(path):
    return path.is_symlink() or (hasattr(path, 'is_junction') and path.is_junction())


def check_regular_tree(path):
    if path.exists() and not path.is_dir():
        raise ValueError(f'Expected a directory: {path}')
    if is_link(path) or any(is_link(child) for child in path.rglob('*')):
        raise ValueError(f'Blog inputs and outputs cannot contain symbolic links or junctions: {path}')


def new_config(root, *, theme='code-icu', title=None, copyright=None, default_language=None,
               site_url=environment.DEFAULT_SITE_URL, in_place_directory=None):
    """Use the same defaults and checks for a new scaffold and an existing folder."""
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', theme):
        raise ValueError('Theme name must use lowercase letters, digits and hyphens.')
    metadata = root / 'templates/blog' / theme / 'theme.json'
    if not metadata.is_file():
        raise ValueError(f'Blog theme does not exist: {theme}')
    config = json.loads(metadata.read_text(encoding='utf-8'))['defaults']
    config.update(generator=GENERATOR, theme=theme, site_url=discovery.normalize_base_url(site_url))
    if in_place_directory is not None:
        if title is None:
            title = in_place_directory.name or 'My Blog'
        if copyright is None:
            copyright = title
    for key, value in [('title', title), ('copyright', copyright), ('default_language', default_language)]:
        if value is not None:
            config[key] = value.strip() if isinstance(value, str) else value
    return validate_config(config)


def initialize_project(project, config):
    """Add only the project marker and a missing source directory, without replacing files."""
    if is_link(project) or not project.is_dir():
        raise ValueError('In-place setup needs an existing regular directory.')
    path = project / MARKER
    if is_link(path) or path.exists():
        raise ValueError(f'{MARKER} already exists. Use build-blog to rebuild the site.')
    resource = project / 'resource'
    if is_link(resource) or (resource.exists() and not resource.is_dir()):
        raise ValueError('resource/ must be a regular directory.')
    validate_outputs(project)
    resource.mkdir(exist_ok=True)
    with path.open('x', encoding='utf-8') as target:
        target.write(json_text(config))


def load_config(project):
    path = project / MARKER
    if is_link(path) or not path.is_file():
        raise ValueError(f'Expected a regular {MARKER} file at the project root.')
    try:
        config = json.loads(path.read_text(encoding='utf-8-sig'))
    except ValueError as error:
        raise ValueError(f'Invalid {MARKER}: {error}') from error
    return validate_config(config)


def validate_config(config):
    if not isinstance(config, dict) or config.get('generator') != GENERATOR:
        raise ValueError(f'Expected a {GENERATOR} project configuration in {MARKER}.')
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
    if 'site_url' in config:
        discovery.normalize_base_url(config['site_url'])
    description = config.get('description', '')
    if not isinstance(description, (str, dict)) or (isinstance(description, dict)
            and any(key not in languages or not isinstance(value, str) for key, value in description.items())):
        raise ValueError('Blog description must be text or a mapping of configured languages to text.')
    return config


def is_listing_entry(page, language):
    metadata = page['metadata']
    return (page['lang'] == language and metadata.get('layout', 'article') in ('article', 'type')
            and not metadata.get('draft', False) and metadata.get('listed', True))


def child_links(page, published, stage):
    """Directory pages can link to public descendants independently of feed membership."""
    prefix = page['key'] + '/'
    links = []
    for child in published:
        if child['lang'] == page['lang'] and child['key'].startswith(prefix):
            href = relative_url(stage / child['route'], stage / page['route'])
            links.append(f'<li><a href="{escape(href, quote=True)}">{escape(child["metadata"]["title"])}</a></li>')
    return '<ul>' + ''.join(links) + '</ul>' if links else ''


def validate_metadata(metadata, source, lang):
    if metadata.get('lang', lang) != lang:
        raise ValueError(f'Frontmatter lang must match its source directory: {source}')
    for field in ('draft', 'listed', 'list_children'):
        if field in metadata and not isinstance(metadata[field], bool):
            raise ValueError(f'Frontmatter {field} must be a boolean: {source}')
    identity = metadata.get('translation_key')
    if identity is not None and (not isinstance(identity, str) or not identity.strip()):
        raise ValueError(f'Frontmatter translation_key must be a nonempty string: {source}')


def validate_assets(source, body, project):
    """Check local asset references and return the parsed Markdown tokens."""
    tokens = default_renderer.markdown_parser().parse(body)
    for token in tokens:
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
    return tokens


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


def validate_outputs(project):
    validate_output(project, 'html', HTML_MARKER, HTML_GENERATOR)
    validate_output(project, 'static', compiler.MANIFEST, 'demeter-static-v1')
    report = project / 'build-report.json'
    if is_link(report) or (report.exists() and not report.is_file()):
        raise ValueError('build-report.json must be a regular file.')
    if report.exists():
        try:
            previous = json.loads(report.read_text(encoding='utf-8'))
        except ValueError as error:
            raise ValueError('Refusing to replace an unmanaged build-report.json.') from error
        if not isinstance(previous, dict) or previous.get('generator') != GENERATOR:
            raise ValueError('Refusing to replace an unmanaged build-report.json.')


def build_site(project, renderer=None, demeter=None):
    original = Path(project).expanduser().absolute()
    if is_link(original):
        raise ValueError('The project root cannot be a symbolic link or junction.')
    project = original.resolve()
    if is_link(project / '.env'):
        raise ValueError('.env must be a regular file.')
    root = plugin_root(demeter)
    renderer = renderer or default_renderer
    config = load_config(project)
    theme = root / 'templates/blog' / config['theme']
    if not (theme / 'theme.json').is_file() or not (theme / 'scripts/site_chrome.py').is_file():
        raise ValueError(f'Blog theme is missing its metadata or renderer: {config["theme"]}')
    fallback = config.get('site_url', environment.DEFAULT_SITE_URL)
    base_url = discovery.normalize_base_url(environment.load_site_url(project, fallback=fallback))
    chrome = load_module('demeter_blog_chrome', theme / 'scripts/site_chrome.py')
    for folder in ('resource', 'pages', 'assets', 'components'):
        check_regular_tree(project / folder)
    validate_outputs(project)
    languages = list(config['languages'])
    home_sources = {}
    for lang in languages:
        source = project / 'pages' / f'home.{lang}.md'
        if not source.exists():
            source = theme / 'pages' / source.name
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
        folder = relative.parts[0] if len(relative.parts) > 1 else ''
        if folder.casefold() in ('original', 'assets'):
            continue
        if any(part.startswith('.') or ':' in part or '\\' in part for part in relative.parts):
            raise ValueError(f'Invalid content route: {relative}')
        metadata, body = renderer.parse_frontmatter(source.read_text(encoding='utf-8-sig'))
        if folder in languages:
            lang = folder
            article = relative.relative_to(folder)
        else:
            # Reserve language codes without treating topics like AI or Go as locales.
            lang = metadata.get('lang', config['default_language'])
            if lang not in languages or re.fullmatch(r'[a-z]{2}|[A-Za-z]{2}-[A-Za-z]{2}', folder):
                raise ValueError(f'Content language is not configured: {relative}')
            article = relative
        validate_metadata(metadata, source, lang)
        key = article.with_suffix('').as_posix()
        route = Path(lang) / key / 'index.html'
        if key.split('/')[0].casefold() in ('rss.xml', 'index.html', 'page'):
            raise ValueError(f'Content route is reserved for site navigation: {relative}')
        identity = route.as_posix().casefold()
        if identity in identities:
            raise ValueError(f'Duplicate content route: {relative}')
        identities.add(identity)
        if metadata.get('draft', False):
            drafts.append(source.relative_to(project).as_posix())
            continue
        tokens = validate_assets(source, body, project)
        title = metadata.get('title') or default_renderer.first_heading(tokens) or source.stem
        metadata = {**metadata, 'title': title, 'lang': lang, 'layout': metadata.get('layout', 'article')}
        page = dict(source=source, metadata=metadata, body=body, route=route, lang=lang, key=key)
        translation = metadata.get('translation_key', key)
        if lang in groups[translation]:
            raise ValueError(f'Duplicate translation: {translation}/{lang}')
        groups[translation][lang] = page
        pages.append(page)
    with staging_directory(prefix='.demeter-site-', dir=project) as temporary:
        temporary = Path(temporary)
        stage = temporary / 'html'
        stage.mkdir()
        asset_root = stage / '_site'
        chrome.copy_assets(asset_root, project_root=project, site=config)
        if (asset_root / 'favicon.ico').is_file():
            shutil.copy2(asset_root / 'favicon.ico', stage / 'favicon.ico')
        homepages = {lang: (config['languages'][lang], stage / lang / 'index.html') for lang in languages}
        for lang in languages:
            search = []
            for page in pages:
                if not is_listing_entry(page, lang):
                    continue
                metadata = page['metadata']
                search.append(dict(title=metadata['title'], description=metadata.get('description', ''),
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
            title = page['metadata']['title']
            context = chrome.context(destination, page['lang'], title, homepages,
                                     {lang: stage / other['route'] for lang, other in translations.items()}, asset_root, relative_url,
                                     layout=page['metadata']['layout'], discovery_root=stage, project_root=project, site=config)
            if page['metadata'].get('list_children'):
                context['section_links'] = child_links(page, pages, stage)
            result = renderer.render_markdown(page['source'], destination.parent, title=title, lang=page['lang'],
                                              layouts_dir=root / 'templates/layouts', page_context={**context, 'alternate_links': alternate})
            warnings.extend(result['warnings'])
        home_routes = {}
        for lang in languages:
            count = sum(is_listing_entry(page, lang) for page in pages)
            page_count = max(1, (count + renderer.home_collection.PAGE_SIZE - 1) // renderer.home_collection.PAGE_SIZE)
            home_routes[lang] = [stage / lang / 'index.html'] + [stage / lang / 'page' / str(number) / 'index.html' for number in range(2, page_count + 1)]
        homes = [(destination, lang, number) for lang, routes in home_routes.items() for number, destination in enumerate(routes, 1)]
        homes.append((stage / 'index.html', config['default_language'], 1))
        for destination, lang, number in homes:
            entries = [dict(title=page['metadata']['title'], description=page['metadata'].get('description', ''),
                            date=str(page['metadata'].get('date') or ''), tags=renderer.article_metadata.labels(page['metadata'].get('tags'), 'tags'),
                            href=relative_url(stage / page['route'], destination)) for page in pages if is_listing_entry(page, lang)]
            alternate = ''.join('<link rel="alternate" hreflang="' + escape(code, quote=True) + '" href="'
                                + escape(relative_url(home, destination), quote=True) + '">' for code, (_, home) in homepages.items())
            context = chrome.context(destination, lang, config['title'], homepages,
                                     {code: home for code, (_, home) in homepages.items()}, asset_root, relative_url,
                                     is_home=number == 1, layout='home', discovery_root=stage, project_root=project, site=config)
            result = renderer.render_markdown(home_sources[lang], destination.parent, title=config['title'], lang=lang, layout='home',
                                              collection={'entries': entries, 'page': number,
                                                          'page_links': [relative_url(route, destination) + '#articles' for route in home_routes[lang]]},
                                              layouts_dir=root / 'templates/layouts', page_context={**context, 'alternate_links': alternate})
            warnings.extend(result['warnings'])
        discovery_report = discovery.write_discovery(stage, base_url=base_url, title=config['title'],
                                                     description=config.get('description', ''),
                                                     default_language=config['default_language'], pages=pages,
                                                     home_routes=home_routes, is_listing_entry=is_listing_entry)
        (stage / HTML_MARKER).write_text(json_text({'generator': HTML_GENERATOR}), encoding='utf-8')
        built = compiler.build_static(stage, temporary / 'static')
        built.update(source=str(project / 'html'), output=str(project / 'static'))
        report = dict(generator=GENERATOR, pages=len(pages), drafts_excluded=drafts, home_pages=len(languages),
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
