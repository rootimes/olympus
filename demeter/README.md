# Demeter

Demeter 負責建立和維護部落格、整理文章，並在本機建置與驗證靜態網站。啟動 `codex --profile demeter` 後，可以直接交代建站或修訂內容的需求。需要部署時，將驗證過的 `static/` 交給 [Poseidon](../poseidon/README.md)，由他依使用者授權部署並核對線上版本。

## 依交付成果選擇技能

| 類型 | 需求 | 技能 | 驗收成果 |
| --- | --- | --- | --- |
| Flow | 從素材完成一篇獨立文章或部落格文章 | [generate-article](skills/flows/generate-article/SKILL.md) | 依素材決定是否查證、撰稿與套版，核對指定成品的內容、來源與版面 |
| Action | 查證筆記、PDF 或資料中的主張 | [research-topic](skills/actions/research-topic/SKILL.md) | 附來源與待確認事項的研究筆記 |
| Action | 依現有素材撰寫或修訂草稿 | [draft-article](skills/actions/draft-article/SKILL.md) | 可編輯的 Markdown 或自訂 HTML 草稿 |
| Action | 保留完稿原文，將 Markdown 套版 | [render-markdown](skills/actions/render-markdown/SKILL.md) | 單篇 `html/index.html` 和本機附件 |
| Action | 壓縮打包現有的單篇 HTML | [compile-article](skills/actions/compile-article/SKILL.md) | 保留既有版面的單篇 `static/` |
| Action | 建立新的部落格專案 | [create-blog](skills/actions/create-blog/SKILL.md) | 專案設定、各語系首頁、內容目錄與主題資源 |
| Action | 從現有部落格原稿重建整站 | [build-blog](skills/actions/build-blog/SKILL.md) | 整站 `html/`、`static/` 與建置報告，含搜尋與 RSS 檢查 |

只要求一項成果時，完成該項驗收就停止。整站建置和單篇轉檔、打包共用 [Python 程式](scripts/demeter_core/)，無須為每篇文章分別呼叫技能。

## 單篇文章的目錄

```text
resource/  原始 MD、PDF 與來源資料
    ↓ 標準 Markdown 渲染，或 AI 理解、重組內容與設計布局
html/      可編輯的 HTML 與本地資源
    ↓ 建置與壓縮
static/    可部署的靜態產物
```

| 目錄 | 責任 | 更新方式 |
| --- | --- | --- |
| resource | 保存原始資料，可能包含多份 Markdown 或 PDF | 保留原檔；研究筆記另存 |
| html | AI 加工後的內容與布局，包含 HTML、樣式、圖片等 | 內容和版面修訂都在這層進行 |
| static | 壓縮後的 HTML 與部署所需資源 | 從 html 重新建置 |

AI 產文包含資料理解、內容取捨、論點整理、章節設計與閱讀布局，不只是檔案格式轉換。
靜態建置不重新撰寫文章，也不套用固定文章模板，會保留工作 HTML 中的布局。

獨立文章預設位於目前工作目錄的 `articles/<英文主題-slug>/`。`static/` 在建置後才會出現。

```text
resource/
├── source.md
├── reference.pdf
└── research.md
html/
├── index.html
└── assets/
static/
├── index.html
├── assets/
└── .demeter-static.json
```

上圖是文章目錄規劃，不是必須預先建立的空檔案。只有實際使用的資源才加入。
PDF 文字可透過執行環境的 PDF 工具擷取，表格、圖像與掃描頁需視覺檢查或 OCR；
沒有工具時需明確回報限制。此 plugin 不內建 OCR 引擎。

## 建立與維護部落格

啟動 Demeter 後，可以直接說「幫我建一個叫『小島手記』的中英文 blog，把這段中文筆記放上去，在本機建好」。Demeter 會依素材選用技能，套用預設主題，建置後確認首頁、搜尋與 RSS 已收錄文章。

內建 [Code ICU 模板](templates/blog/code-icu/README.md) 採炭黑與芥末黃配色，附中英文首頁、文章與打字統計版型。建置時會產生每頁 10 筆的首頁列表、全文搜尋索引、RSS 與網站地圖。模板隨 plugin 打包，無須另外安裝 Hugo 或 VitePress。

從 repository 根目錄，以已安裝 requirements 的 Python 建立並直接建置新 blog：

```powershell
python demeter/skills/actions/create-blog/scripts/create_blog.py ../my-blog --title "My Blog" --copyright "My Name" --build
```

預設加入可替換的雙語文章及一份 type 示例，`--empty` 只建立首頁；`--default-language en-US` 可選英文根首頁。目的地必須尚不存在，建立程序不覆寫既有專案。預設 `.env` 的 `SITE_URL` 為 `http://localhost:8877/`；可在建立時用 `--site-url https://example.com/blog/` 或稍後修改 `.env`。CI 的 `SITE_URL` 環境變數優先。正式網址只在建置時讀取，不會將 `.env` 打包或加入 Git。

```text
my-blog/
├── .demeter-blog.json    主題、名稱、署名、語言與網站介紹
├── .env / .env.example  網址設定與公開範例
├── resource/<lang>/     一般文章、type 紀錄與其他 Markdown
├── pages/               各語言首頁 Markdown
├── components/          可修改的網站元件
├── assets/              可修改的樣式、JS、Logo 與角色圖片
├── html/                渲染產物
└── static/              壓縮部署產物，含 RSS／sitemap
```

內容以 frontmatter 的 `layout`／`lang`／`translation_key` 定義版型與互譯關係。公開的 `article`／`type` 預設列入首頁、搜尋與 RSS，不綁定資料夾名稱；`listed: false` 保留公開頁但不收錄，`draft: true` 不發布。已設定的語言即使沒有文章仍有首頁、搜尋索引與 RSS。

修改內容或網站元件後，以 `build-blog` 重建整站：

```powershell
python demeter/skills/actions/build-blog/scripts/build_blog.py ../my-blog
python -m http.server 8877 --bind 127.0.0.1 --directory ../my-blog/static
```

要讓 Demeter 持續維護既有站點，可在該 blog 目錄執行 `codex --profile demeter`，例如交代「在中文站新增一篇文章，重建後確認可以在首頁與 RSS 找到」。對使用 `.demeter-hugo.json` 的匯入站（例如 `demeter-blog`），一般文章放在 `resource/<語言>/posts/`，打字紀錄放在 `resource/<語言>/type/`。沿用現有語系、收錄與草稿規則，每次重建均包含原有內容。

瀏覽 `http://localhost:8877/`。重建採暫存產物替換，刪文或轉草稿不會留下舊公開頁；不覆寫未標記為 Demeter 產物的目錄。新 blog 的元件與資源可以自行修改，缺少的檔案會回退至內建主題。現有獨立 blog 不會因模板更新而被覆寫。

原始碼中的動作放在 `skills/actions/<skill-name>/`，打包後的位置為 `skills/<skill-name>/`。建站與重建指令會自動尋找 Demeter 模板及技能，也可用 `--demeter` 指定 plugin 根目錄。

## Skills

依 [Olympus 分類原則](../principle/README.md) 組織來源資料夾：

```text
skills/
├── flows/generate-article/SKILL.md
└── actions/
    ├── create-blog/            建立可獨立維護的完整 blog
    ├── build-blog/             重建多語言網站與 RSS／sitemap
    ├── research-topic/SKILL.md
    ├── render-markdown/
    │   ├── SKILL.md
    │   └── scripts/render_markdown.py
    ├── draft-article/SKILL.md
    └── compile-article/
        ├── SKILL.md
        └── scripts/compile_article.py
```

每個 Action 可單獨執行。舊有的命令列路徑維持不變，單篇文章和整站共用 [Python 建置程式](scripts/demeter_core/)。[內容與收錄規則](references/blog-content.md)說明語系、草稿及索引判準。[專案說明範本](skills/actions/create-blog/templates/project-readme.md)和[頁面版型](templates/layouts/README.md)分開維護。

安裝腳本把分類目錄打包為 `.build/skills/<skill-name>/` 的平面結構，供 Codex
探索。metadata 保留 flow/action 分類，`.build/` 不需提交到 Git。

## 安裝與啟動

使用 Python 3.11 以上版本與已登入的 Codex CLI。首次安裝需要連網下載 Python 套件。在 Olympus 根目錄執行下列指令。Windows 若使用 `python` 啟動 Python，請將 `python3` 換成 `python`。

```sh
python3 scripts/install-profile.py demeter
codex --profile demeter
```

原有入口仍可使用。Windows 執行 `.\demeter\install-plugin.ps1`，macOS 或 Linux 執行 `zsh demeter/install-plugin.zsh`。更新原始碼後，重新執行安裝指令並開啟新對話。

共用安裝程式會註冊 Olympus marketplace、安裝 `demeter@olympus`、建立 `$CODEX_HOME/demeter.config.toml`，並在 `$CODEX_HOME/olympus/demeter/venv` 建立獨立的 Python 環境，安裝 [建置相依套件](requirements.txt)。Demeter profile 只載入自己的 Olympus 技能。既有設定的備份會放在 `$CODEX_HOME/backups/`。未設定 `CODEX_HOME` 時預設使用 `~/.codex`。

此版本使用 Codex 現有搜尋、瀏覽與檔案工具，不額外註冊 MCP。安裝 plugin
不會自行取得未配置的搜尋、PDF 或 OCR 服務。

## Markdown 轉 HTML

從 repository 根目錄執行，`--output` 是 HTML 工作目錄：

```powershell
python demeter/skills/actions/render-markdown/scripts/render_markdown.py articles/example/resource/source.md --output articles/example/html
```

保留內容和順序，支援 CommonMark、表格、程式碼區塊、連結與圖片，產生包含
UTF-8、viewport 與內嵌響應式 CSS 的完整 HTML。預設取第一個 H1 作為頁面標題，
可用 `--title` 與 `--lang` 覆寫（預設語言 `zh-Hant`）。

相對路徑圖片與附件會以內容雜湊命名複製到 `html/assets/`，並改寫引用。
遠端 URL 與網站根路徑維持原樣；Markdown/HTML 頁面連結不轉換，會回報 warnings。
缺少本地附件時停止，不更新既有頁面。JSON 結果列出輸出、資源數量與 warnings。

已有 `index.html` 需用 `--force` 重轉；不刪除其他檔案或未使用的舊資源。
重轉會覆寫手動 HTML 修訂，內容修改宜回到 Markdown；若只編輯 HTML，之後直接
使用 HTML 作為工作來源。原始 HTML 會轉義顯示；Hugo 短碼與 Vue 元件需先由 AI 另存處理後的 Markdown，再渲染，原檔保留。

### 在文章開頭選版型

```markdown
---
title: 輸出的宣言
layout: article
lang: zh-Hant
---

# 輸出的宣言

文章內容……
```

frontmatter 不會出現在正文。優先順序為 CLI → frontmatter → 預設值，預設
`layout: article`、`lang: zh-Hant`，標題取第一個 H1。也相容 Hugo 的 `+++` TOML
frontmatter；其他 metadata 不影響渲染。不存在的版型或無效設定會停止轉換。

目前內建 `home` 首頁列表、`article` 一般文章與 `type` 打字統計版型，位於 `templates/layouts/`。新增
`templates/layouts/<layout>.html` 後即可在 Markdown 指定名稱。詳見
[版型規格](templates/layouts/README.md)。`--layout` 可覆寫版型，
`--layouts-dir` 可選擇專案自己的版型目錄，不需外部設定檔綁定文章。

## Raw 資料整理成 HTML

可要求 Demeter：「把這些筆記／PDF／JSON 整理成一篇 HTML 文章」。流程為：

1. 原料保存到 `resource/`，讀取資料並另存來源、主張與缺口至 `resource/research.md`。
2. AI 整理文章主軸、章節、引用與必要的表格，使用既有模板或自訂布局產生 `html/index.html`。
3. 需要標準閱讀版型時，改用整理後的 `resource/article.md` 搭配 `render-markdown`。
4. 檢查內容、引用與資源路徑，按工具可用情況預覽桌面及手機布局，再交付 HTML。

資料整理由 AI 執行，不是通用轉檔腳本；缺少 PDF/OCR 等讀取工具時須回報限制。

## 建置 static

AI 完成 html 工作目錄後，從 repository 執行：

```powershell
python demeter/skills/actions/compile-article/scripts/compile_article.py articles/example/html --output articles/example/static
```

- 預設壓縮 HTML 與內嵌 CSS，保留布局、內容、表格與程式碼空白。
- 複製 html 內其他資源及相對目錄結構；外部 CSS/JS 檔與圖片目前原樣複製。
- 不會自動下載遠端資源，也不會把 resource 目錄全部放進部署包。
- 本地資源應放在 html 內並使用有效的相對路徑；需公開提供的原始附件也要明確放進 html。
- 使用 `--force` 重建既有的 Demeter 產物，清除上一版不再需要的產物檔案。
- 使用 `--no-minify` 可輸出未壓縮的比較版本。
- 來源與目的地不可重疊。只接受覆寫有 Demeter 建置標記的目錄。
- 先在暫存目錄完成建置，再替換既有 static；建置失敗會保留上一版。

工具輸出 JSON，包含原始內容、壓縮內容、建置清單各自的大小，以及加總後的部署
目錄大小。清單檔可能使很小的部署包總大小增加；HTML 本身的節省量另列，不宣稱
固定壓縮比例。清單檔不會由文章頁面自動請求。

主要編輯來源是 html；請不要直接修訂 static，再期待重建時保留。交付 static
目錄代表可供部署，不代表已上傳或發布。gzip/Brotli 傳輸壓縮需在部署平台設定。

工具仍支援單檔 HTML 輸入（必須指定不同的 `--output`），以及 Markdown 直接轉
HTML 的舊有便利用法；完整 Markdown 轉 HTML 請優先使用 `render-markdown`，
它提供工作目錄與本地資源處理。兩者皆不會自動整理 raw 資料的論點。

建置使用 [minify-html](https://pypi.org/project/minify-html/)。Markdown 便利轉換
使用 [markdown-it-py](https://pypi.org/project/markdown-it-py/)。

## 驗證

Windows 安裝後可執行：

```powershell
& "$env:USERPROFILE\.codex\olympus\demeter\venv\Scripts\python.exe" -X utf8 -m unittest discover -s demeter/tests -v
```

若有自訂 CODEX_HOME，請改用該目錄。測試涵蓋布局、壓縮、中文、表格、程式碼
空白、資源複製、來源保留、輸出覆寫保護，以及失敗時保留舊部署包。
只驗證打包、暫不安裝可執行 `python3 scripts/install-profile.py demeter --build-only`。
