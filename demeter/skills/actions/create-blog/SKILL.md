---
name: create-blog
description: Create a new independent multilingual Markdown blog with Demeter's complete site template, including its dark theme, search, reading assistant, statistics, RSS and sitemap. Use for starting a blog rather than rendering one article.
metadata:
  olympus-type: action
---

# 建立 Blog

使用 plugin 的[部落格模板](../../../templates/blog/README.md)建立獨立內容專案。預設使用 [Code ICU](../../../templates/blog/code-icu/README.md)。先讀選定模板的 README，沿用使用者指定的目錄、名稱與語言。

如果要求同時包含建站與首篇內容，先用 `--empty` 建立網站，把成稿寫入 `resource/<語言>/posts/<slug>.md`，再交給 `demeter:build-blog`。已有完整 Markdown 時保留原文；提供零散筆記時可用 `demeter:draft-article` 整理為 blog 用的 Markdown，需要查證來源才加入 `demeter:research-topic`。檢查建成的首頁、文章和訂閱是否包含使用者交付的內容。

```sh
python <本-skill-目錄>/scripts/create_blog.py <新目錄> --title "My Blog" --site-url https://example.com/ --build
```

- 使用已具備 Demeter requirements 的 Python。命令自動辨識來源版或打包後的 plugin 路徑，不依賴現有 demeter-blog 或 Hugo。
- 目的地必須尚不存在，不覆寫既有專案。預設加入可替換的雙語文章與 type 示例；`--empty` 只建立首頁。`--theme` 可指定模板，`--copyright` 與 `--default-language` 可覆寫預設設定。
- 建立 `.demeter-blog.json`、`.env`／`.env.example`、首頁、內容及可修改的元件與資源。未提供正式網址時使用本機預覽網址 `http://localhost:8877/`。部署前透過環境變數或 `.env` 指定正式的 `SITE_URL` 並重建。不要輸出或提交 `.env`。
- 新 blog 使用 Markdown frontmatter 選 `article`／`type`、`lang` 與 `translation_key`。`draft: true` 不發布；`listed: false` 保留公開頁但不收錄於首頁／搜尋／RSS。
- `--build` 透過 `demeter:build-blog` 產生 `html/` 與壓縮 `static/`；略過時只建立專案。檢查實際產物與建置結果，回報專案位置與預覽命令。建立檔案不代表發布或建立 Git commit。

後續全站重建使用 `demeter:build-blog`；單篇保真轉換使用 `demeter:render-markdown`。
