---
name: build-blog
description: Rebuild an existing Demeter blog or Hugo import into a complete static site with multilingual pages, search, RSS and sitemap.
metadata:
  olympus-type: action
---

# 建置整個部落格

依[專案格式與收錄規則](../../../references/blog-content.md)確認專案根目錄、語言及可公開的內容。來源缺漏或網址設定無效時，指出缺口並保留既有產物。只從維護中的原稿重建，不直接修改產出的頁面。

```sh
python <本-skill-目錄>/scripts/build_blog.py <專案根目錄>
```

使用隨 Demeter 安裝的建置程式與模板，必要時以 `--demeter` 指定可信任的 plugin 根目錄。只套用專案提供的 `assets/` 和 `components/` 覆寫，不執行內容專案內的建置腳本。保留原始 Markdown、原始匯入資料及既有設定。

整站建置共用單篇渲染與壓縮程式，無須逐篇另叫技能。先在暫存目錄完成建置與檢查，再替換帶有 Demeter 標記的產物目錄。遇到未標記的目錄時停止，不自行清除。

## 交付與驗收

交付 `html/`、`static/` 與 `build-report.json` 的本機路徑。核對所改頁面、導覽、版型、翻譯切換、圖片、搜尋索引、RSS 與網站地圖，列出草稿排除數及警告。沒有文章的語系仍須有首頁、空搜尋索引與訂閱檔。

確認 `static/` 不含 `.env`、憑證或私人筆記。另有部署要求時，將已驗證的 `static/` 與部署目標交給 Poseidon，依授權部署並查驗。
