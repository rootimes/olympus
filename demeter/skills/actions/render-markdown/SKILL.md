---
name: render-markdown
description: Convert a finished Markdown article into editable HTML using the layout selected by Markdown frontmatter, preserving content and copying local images and attachments. Use for faithful rendering rather than rewriting raw material.
metadata:
  olympus-type: action
---

# Markdown 標準轉 HTML

將已有的 Markdown 文章轉成完整、未壓縮的 `html/index.html`，保留正文、段落順序、標題、表格、程式碼與連結，不自行摘要或改寫。原始 Markdown 保留在 `resource/`；沿用使用者指定的目的地，預設 `articles/<英文主題-slug>/html/`。

```sh
python <本-skill-目錄>/scripts/render_markdown.py <文章目錄>/resource/source.md --output <文章目錄>/html
```

- 讀取開頭 YAML `---`（或 TOML `+++`）frontmatter 的 `title`、`layout`、`lang`，設定不出現在正文。優先順序為 CLI → frontmatter → 預設值：版型 `article`、語言 `zh-Hant`、標題取第一個 H1。
- 版型存放在 plugin 的 `templates/layouts/<layout>.html`。`--layouts-dir` 可指定專案版型目錄。新增版型前先讀[版型規格](../../../templates/layouts/README.md)。不存在的版型或無效設定會停止轉換。
- 轉換前核對本機圖片與附件的實際路徑。若連結指向 `.env`、憑證、私人筆記或未授權的檔案，請先停下來確認可用的替代資源。
- 相對路徑的本地圖片及附件會複製到 `html/assets/` 並改寫引用；缺少資源時停止。遠端與站點根路徑保持原樣，不下載。Markdown／HTML 頁面連結保持原樣並列入 warnings，需確認部署後目標存在。
- 支援 CommonMark 與表格；原始 HTML 會顯示為文字。短碼與 Hugo/Vue 語法不做特殊解析；遇到這些內容，先另存處理過的 Markdown，不修改原稿。其他 frontmatter 欄位保留在原稿，不影響渲染。
- 既有 `index.html` 需用 `--force` 才會覆寫。重轉會取代該頁的手動 HTML 修訂，不會清除其他檔案或舊資源。
- 讀取 JSON 結果、處理 warnings，檢查文章與資源。本 action 產生 `html/`；完整產文流程接著用 `demeter:compile-article` 壓縮打包，使用者明確只要工作 HTML 時可略過打包。

若使用者希望整理筆記、合併多份資料或重新撰文，使用 `demeter:research-topic` 與 `demeter:draft-article`；指定網站模板或特殊布局時由 `draft-article` 加工渲染後的 HTML。
