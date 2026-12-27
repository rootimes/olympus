---
name: create-blog
description: Initialize blog.json and resource/ in a chosen directory or scaffold a new multilingual project from a theme. Stop after setup.
metadata:
  olympus-type: action
---

# 初始化部落格專案

使用[已確認的設定](../../../references/blog-content.md#首次設定)。啟動流程負責逐題確認及後續建置。只要求初始化時，依提供的值或同意採用的預設值建立專案，不同時重建。

## 在目前目錄初始化

```sh
python <本-skill-目錄>/scripts/create_blog.py . --in-place --title "小島手記" --copyright "小島手記" --default-language zh-TW --site-url http://localhost:8877/
```

將範例參數換成已確認的設定。只新增 `blog.json`，缺少 `resource/` 才建立空目錄。保留原稿，不加入範例。已有設定檔、目錄衝突或輸入無效時停止，不覆寫也不自動建置。

## 在新目錄建立完整專案

```sh
python <本-skill-目錄>/scripts/create_blog.py <新目錄> --title "My Blog" --site-url https://example.com/blog/
```

- 目的地必須尚不存在。依需求選用[部落格模板](../../../templates/blog/README.md)，預設為 [Code ICU](../../../templates/blog/code-icu/README.md)。
- 用 `--theme`、`--copyright`、`--default-language` 覆寫主題預設值。網址存入 `blog.json` 的 `site_url`。
- 預設提供可替換的雙語文章與打字範例。只需要網站骨架或已有首篇內容時使用 `--empty`。
- [專案說明範本](templates/project-readme.md)由程式套入站名與主題。

## 交付與驗收

交付專案位置，核對 `blog.json`、語言、主題和 `resource/`。就地初始化須確認原稿未改動，新目錄另核對首頁、元件、資源、README 與範例。回報初始化結果，不宣稱已建置或上線。
