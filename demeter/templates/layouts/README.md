# Code ICU HTML 版型

[首頁](home.html)、[文章](article.html) 和 [打字統計](type.html) 各自定義完整的 HTML 文件。可用 Python 的 `string.Template.substitute()` 替換 `${title}` 等佔位符。每個版型用到的欄位都要提供，沒有內容的片段可填空字串。模板中的字面美元符號寫成 `$$`。

## 共用欄位

[Code ICU 的 context()](../blog/code-icu/README.md#主題-api) 回傳四個 HTML 片段。呼叫時將 `layout` 設為對應的 `home`、`article` 或 `type`，讓閱讀工具與頁面相符。

| 欄位 | 插入內容 |
| --- | --- |
| `${site_assets}` | 樣式表、JavaScript、網站圖示及選用的 RSS 和 sitemap 連結 |
| `${navigation}` | 頁首導覽列內的標誌、搜尋欄與語言選單 |
| `${site_footer}` | 頁尾標誌與署名 |
| `${site_ui}` | 本站資訊、搜尋對話框與浮動閱讀工具 |

其餘共用欄位由呼叫端提供。模板會直接插入欄位值，請先對純文字做 HTML 跳脫，並只傳入可信任的 HTML 與 CSS。

| 欄位 | 插入內容 |
| --- | --- |
| `${lang}`、`${title}` | 語系代碼與頁面標題 |
| `${alternate_links}` | 放在 `<head>` 內的多語言 `<link rel="alternate" hreflang="…">` 標記 |
| `${style}` | 共用 CSS，直接放入 `<style>`，可在此定義 `--accent`、`--border`、`--muted` 與 `--surface` |
| `${body}` | 首頁簡介、文章正文或打字紀錄表的 HTML |

## 各版型的額外欄位

- **首頁**使用 `${heading}` 放置含 `<h1>` 的標題，`${home_latest}` 是文章區的 `aria-label` 文字。`${home_cards}` 與 `${home_pagination}` 分別放入已整理好的文章卡片和分頁連結。
- **文章**使用 `${heading}` 放置含 `<h1>` 的標題。`${article_meta}` 放入日期、作者和分類，`${article_tags}` 放入標籤，`${article_description}` 放入摘要。`${section_links}` 顯示在正文之後，可放入分類中的文章連結。目錄工具會讀取 `<main>` 內的 `<h2>` 和 `<h3>`。
- **打字統計**直接使用 `${title}` 作為主標題。`${statistics}` 放入預先計算的統計摘要與 SVG 趨勢圖，`${body}` 放入完整紀錄表。要啟用圖表提示，請在每個 `.type-chart` 中放入 SVG，讓可聚焦的資料點帶有 `data-type-value` 提示文字，並包含 `<circle class="type-point-dot">`。

首頁與文章都可放入帶有 `data-site-tag` 的標籤按鈕。屬性值需與[搜尋索引](../blog/code-icu/README.md#搜尋索引)中的標籤一致。
