---
name: build-blog
description: Rebuild a Demeter site from blog.json and Markdown, including multilingual pages, search, RSS and sitemap.
metadata:
  olympus-type: action
---

# 建置整個部落格

只重建已有 `blog.json` 的專案。缺少設定、設定無效或無法讀取時，保留原稿與既有產物，回報缺口後停止。不進入問答或初始化。

```sh
python <本-skill-目錄>/scripts/build_blog.py <專案根目錄>
```

依[專案格式與收錄規則](../../../references/blog-content.md)核對 `resource/` 根目錄和子目錄中的 Markdown。保留原稿、附件及設定，不直接修改產出的頁面。缺少自訂首頁、元件或資源時使用內建主題。使用隨 Demeter 安裝的程式，必要時以 `--demeter` 指定可信任的 plugin 根目錄，不執行內容專案內的建置腳本。

整站建置共用單篇渲染與壓縮程式，無須逐篇另叫技能。先在暫存目錄完成建置與檢查，再替換帶有 Demeter 標記的產物目錄。遇到未標記的目錄時停止，不自行清除。

## 交付與驗收

交付 `html/`、`static/` 與 `build-report.json` 的本機路徑。核對所改頁面、導覽、版型、翻譯切換、圖片、搜尋索引、RSS 與網站地圖，列出草稿排除數及警告。沒有文章的語系仍須有首頁、空搜尋索引與訂閱檔。

確認 `static/` 不含 `.env`、憑證或私人筆記。另有部署要求時，將已驗證的 `static/` 與部署目標交給 Poseidon，依授權部署並查驗。
