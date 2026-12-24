# Code ICU 部落格模板

[Code ICU](code-icu/README.md) 使用炭黑與芥末黃配色，附繁體中文與英文首頁範本。完整頁面結構由 [三種 HTML 版型](../layouts/README.md) 定義，分別用於首頁、文章與打字統計。

| 路徑 | 內容 |
| --- | --- |
| [theme.json](code-icu/theme.json) | 主題資訊、語言和網站預設值 |
| [assets/](code-icu/assets/) | CSS、JavaScript、標誌與得墨忒耳圖片 |
| [components/](code-icu/components/) | 頁首、頁尾、搜尋、本站資訊與浮動閱讀工具 |
| [pages/](code-icu/pages/) | `home.zh-TW.md` 和 `home.en-US.md` |
| [scripts/site_chrome.py](code-icu/scripts/site_chrome.py) | `context()` 組合共用 HTML 片段，`copy_assets()` 複製靜態資源 |

使用 `demeter:create-blog` 建立專案，再以 `demeter:build-blog` 產生頁面、搜尋索引、RSS 和網站地圖。若單獨使用模板，需自行提供頁面路徑、正文 HTML、基礎樣式與各版型的資料。搜尋和標籤篩選需要各語言的 JSON 索引。若啟用 RSS 和 sitemap 連結，也需另備對應的 XML 檔案。
