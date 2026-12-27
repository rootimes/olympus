"""Set up or rebuild the current blog, then open the interactive Demeter profile."""

import argparse
from pathlib import Path
import shutil
import subprocess

from demeter_core import require_runtime
from demeter_core.blog import MARKER, build_site, initialize_project, is_link, new_config, plugin_root
from demeter_core.site_discovery import normalize_base_url


def ask_settings(project):
    config = new_config(plugin_root(), in_place_directory=project)
    print(f'在 {project} 建立 {MARKER}。按 Enter 採用預設值，輸入「全部用預設」略過剩下的問題，或輸入 /cancel 取消。')
    defaults = False

    def ask(question, default):
        nonlocal defaults
        if defaults:
            return default
        answer = input(f'{question} [{default}] ').strip()
        if answer in ('/cancel', '取消'):
            raise EOFError
        if answer == '全部用預設':
            defaults = True
            return default
        return answer or default

    config['title'] = ask('1/4 部落格叫什麼名字？', config['title'])
    config['copyright'] = ask('2/4 頁尾要用什麼署名？', config['title'])
    languages = config['languages']
    choices = '、'.join(f'{label} ({code})' for code, label in languages.items())
    while True:
        answer = ask(f'3/4 主要語言要用哪一種？{choices}', config['default_language'])
        selected = next((code for code, label in languages.items()
                         if answer.casefold() in (code.casefold(), label.casefold())), None)
        if selected:
            config['default_language'] = selected
            break
        print('請輸入上列語言代碼。')
    while True:
        answer = ask('4/4 網站網址是什麼？尚未上線可使用本機網址。', config['site_url'])
        try:
            config['site_url'] = normalize_base_url(answer)
            return config
        except ValueError:
            print('請輸入完整的 HTTP 或 HTTPS 網址，不含帳密、查詢參數或片段。')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build-only', action='store_true', help='Do not launch Codex after the local build')
    args = parser.parse_args()
    require_runtime('markdown_it', 'minify_html', 'yaml')
    project = Path.cwd()
    marker = project / MARKER
    try:
        if not marker.exists() and not is_link(marker):
            try:
                config = ask_settings(project)
            except (EOFError, KeyboardInterrupt):
                parser.exit(1, '\n已取消，未寫入設定。\n')
            initialize_project(project, config)
            print(f'已建立 {marker}')
        report = build_site(project)
        print(f"已在本機建置 {report['pages']} 篇，排除 {len(report['drafts_excluded'])} 篇草稿。")
        print(project / 'static/index.html', flush=True)
        for warning in report['warnings']:
            print(warning)
    except (ValueError, OSError, KeyError, TypeError) as error:
        parser.exit(1, f'建置失敗，請檢查 {MARKER} 和網站原稿。{error}\n')
    if not args.build_only:
        codex = shutil.which('codex')
        if not codex:
            parser.exit(1, '本機建置已完成，但找不到 Codex CLI。\n')
        return subprocess.call([codex, '--profile', 'demeter'])
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
