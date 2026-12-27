# 部落格內容與收錄規則

## 專案設定

專案根目錄的 `blog.json` 是唯一的網站設定檔，`generator` 為 `demeter-blog-v1`。檔案必須是可讀的普通檔案。無效設定與缺少設定是兩種情況，不可覆蓋原檔。

- 新站將網址存入 `site_url`。建置時依序採用環境變數 `SITE_URL`、既有 `.env` 中的 `SITE_URL`、`blog.json` 的 `site_url`、`http://localhost:8877/`。網址應包含部署子路徑。不要在報告中輸出完整環境設定。
- 可用 `pages/home.<語言>.md`、`components/`、`assets/` 自訂首頁、元件和資源。未提供時使用內建主題。每個已設定的語言即使沒有文章也會產生首頁、搜尋索引與 RSS。

## 首次設定

在啟動目錄就地初始化時，依下表順序採用已確認的答案。預設主題為 Code ICU，保留中英文兩種語言。

| 欄位 | 預設值 | 判準 |
| --- | --- | --- |
| 站名 `title` | 目前資料夾名稱，無名稱時用 My Blog | 非空文字 |
| 署名 `copyright` | 選定的站名 | 非空文字 |
| 主要語言 `default_language` | `zh-TW` | `zh-TW` 或 `en-US` |
| 網址 `site_url` | `http://localhost:8877/` | 完整 HTTP 或 HTTPS 網址，保留子路徑，排除帳密、查詢參數及片段 |

## Markdown 原稿

遞迴讀取 `resource/` 下的 `.md` 和 `.markdown`，略過 `resource/original/` 和 `resource/assets/`。原稿留在原處，無須為了建置搬檔或補寫 frontmatter。

- `resource/京都.md` 和 `resource/旅行/京都.md` 都可用 `lang` 指定已設定的語言，省略時使用 `default_language`。
- 第一層的兩個小寫英文字母（如 `fr/`）及語言與地區代碼（如 `fr-FR/`）保留給語系，須先在 `blog.json` 設定。主題資料夾可用 `AI/`、`Go/` 或完整名稱。
- `resource/zh-TW/旅行/京都.md` 使用目錄指定的語言。若填寫 `lang`，必須與語言目錄一致。
- 標題依序取 `title`、第一個 H1、檔名。版型預設為 `article`，打字紀錄可指定 `layout: type`。
- 文章頁可設定 `list_children: true`。例如 `zh-TW/about.md` 會在正文後列出 `zh-TW/about/` 下所有非草稿頁，包含 `listed: false` 的頁面。設為 `listed: false` 可讓目錄頁本身不出現在首頁、搜尋與 RSS。
- 將網站圖示放在 `assets/favicon.ico`，建置時會同時產生根目錄的 `favicon.ico`。
- 同一篇文章的譯本共用 `translation_key`，每種語言只能有一份。缺少譯本時保留其他語言的既有內容。

## 如何判讀產物

| 內容 | 可直接造訪 | 進入首頁列表、搜尋與 RSS |
| --- | --- | --- |
| `draft: true` | 否 | 否 |
| 非草稿且設有 `listed: false` | 是 | 否 |
| 非草稿的 `article` 或 `type`，且 `listed` 為 `true` 或省略 | 是 | 是 |

`listed: false` 仍會產生可造訪的頁面。需要保密的資料應留在作業範圍外。不要複製整個 `resource/original/` 到部署目錄。
