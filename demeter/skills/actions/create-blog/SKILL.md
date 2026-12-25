---
name: create-blog
description: Initialize a new multilingual Demeter blog from a theme, with project settings, homepages and editable assets.
metadata:
  olympus-type: action
---

# 建立部落格專案

依使用者指定的名稱、語言、網址與主題，選用[部落格模板](../../../templates/blog/README.md)。預設為 [Code ICU](../../../templates/blog/code-icu/README.md)。已有網站時先確認[專案與語系](../../../references/blog-content.md)，沿用原專案。

```sh
python <本-skill-目錄>/scripts/create_blog.py <新目錄> --title "My Blog" --site-url https://example.com/blog/
```

- 目的地必須尚不存在。若已存在，保留原檔並回報衝突。
- 用 `--theme`、`--copyright`、`--default-language` 覆寫預設值。未指定網址時使用 `http://localhost:8877/`。
- 預設提供可替換的雙語文章與打字範例。只需要網站骨架或已有首篇內容時使用 `--empty`。
- [專案說明範本](templates/project-readme.md)由程式套入站名與主題。只有同時要求建置且內容已備妥時才加 `--build`，避免在加入首篇文章前重複建置。

## 交付與驗收

提供專案位置，確認 `.demeter-blog.json`、各語言的首頁與內容目錄、元件、資源及 README 齊全，並核對有無範例符合要求。保留 `.env` 在本機。只建立專案時不宣稱已建置或上線。
