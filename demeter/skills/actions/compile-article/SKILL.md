---
name: compile-article
description: Build deployment-ready static files from an AI-authored HTML working directory, minifying HTML and inline CSS while preserving layout and copying local assets. Use after article writing or layout edits.
metadata:
  olympus-type: action
---

# 建置靜態部署檔

使用本 skill 隨附的 `scripts/compile_article.py`，從 AI 加工完成的 `html/` 產生 `static/`。腳本位置相對於本 SKILL.md，依實際已載入 skill 的目錄解析。

```sh
python <本-skill-目錄>/scripts/compile_article.py <文章目錄>/html --output <文章目錄>/static
```

- 工具保留既有 HTML 的布局、內容、標記與樣式；不套用固定文章模板。壓縮 HTML 與內嵌 CSS，保留程式碼區塊的空白。
- 工具會複製工作目錄內其他檔案與相對目錄結構。建置前請核對 `html/` 內的檔案，避免將 `.env`、憑證或私人筆記一起打包。外部 CSS/JS 檔案與圖片會原樣複製。
- 修改內容或布局後回到 html 修訂，再加 `--force` 重建既有的工具產物目錄，避免修改 static 後於重建時遺失。
- 目的地不得與來源相同、包含來源或位於來源內。重建只接受帶有 Demeter 建置標記的目的地，避免誤清除其他檔案。
- `--no-minify` 可產生未壓縮的比較版本。
- 不會自行下載遠端資源或將 resource 內容全數公開。建置後檢查資源路徑與版面；只有部署平台接收檔案後才能稱為已發布。

工具也支援單一 HTML 檔案輸入。Markdown 直接轉換是便利功能，不取代 `resource → AI HTML → static` 的主要流程。gzip/Brotli 是部署平台的傳輸壓縮，需另外設定。

## 交付與驗收

交付本機 `static/` 或指定的單檔輸出。核對檔案清單、頁面與資源路徑，確認程式碼縮排及原始檔未變。依 JSON 結果回報檔案數、壓縮前後大小與清單開銷。失敗時說明原因與既有產物狀態。打包不會上傳檔案。
