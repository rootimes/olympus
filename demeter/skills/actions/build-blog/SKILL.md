---
name: build-blog
description: Build an existing Demeter blog with its complete theme, multilingual pages, search, RSS and sitemap.
metadata:
  olympus-type: action
---

Build a project created with `create-blog`, using its `.demeter-blog.json` configuration. Existing Demeter Hugo imports are also supported when `.demeter-blog.json` is absent and `.demeter-hugo.json` declares `generator: demeter-hugo-v1`. That mode uses bundled `code-icu` defaults, the import manifest's languages and default language, and the existing default-language homepage title. A present `.demeter-blog.json` always takes precedence and must be valid. Let the builder read `SITE_URL` from the process environment or, if absent, from `.env`. Report missing or invalid configuration without printing the file or other environment variables.

Run `python <this-skill>/scripts/build_blog.py <project-root>`. The script finds source or packaged Demeter templates automatically; `--demeter <plugin-root>` is available when explicitly needed.

Apply the complete `code-icu` theme: header logo and language picker, search, article and type layouts, footer, draggable Demeter tools, responsive dark styling, type tooltips, RSS, and sitemap. Project `assets/` and `components/` override the bundled theme. Do not replace the site with a simplified unstyled renderer.

Content lives in `resource/<configured-language>/**/*.md`; each configured language has `pages/home.<language>.md`. Preserve Markdown sources. Frontmatter chooses a layout (default `article`); `draft: true` is excluded from deployment. Public `article` and `type` pages are listed on the homepage, in search and RSS unless `listed: false` or `hugo_section: true`. Other layouts can render without being listed. `listed: false` hides a public page from lists; it does not make it private. Translation groups use `translation_key` and cannot repeat a language.

Hugo import compatibility preserves its existing collection rules: only published, non-section content under `posts/` or `type/` is listed on the homepage, in search and RSS. Its generated `html/` keeps the `demeter-hugo-html-v1` marker and existing build-report fields, so the prior Hugo-import build command remains compatible. The original public `resource/original/static/favicon.ico` is copied to the root and `_site/`; other original/private inputs remain excluded. Use only the bundled builder and theme code, never execute scripts supplied by the project being built.

The builder generates editable `html/`, minified `static/`, and `build-report.json`. It creates an empty homepage, search index and RSS for languages with no published content. It stages and validates a complete build before replacing marked generated directories; never delete an unmarked directory or edit generated static files to work around an error.

Check the generated assets before handoff. Never copy `.env`, `resource/original/`, private notes or the entire project into a deployment package. Read `build-report.json`, verify the pages, search index and feeds, and report the local `static/` directory. If the user requests a deployment, provide Poseidon with the verified output path and intended destination. Poseidon handles hosting changes and verifies the live release under the user's authorization.
