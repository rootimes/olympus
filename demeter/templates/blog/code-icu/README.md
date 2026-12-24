# Code ICU 主題

Code ICU 是炭黑與芥末黃配色的技術筆記網站主題，包含共用元件、CSS、JavaScript、Logo、得墨忒耳角色圖片及雙語首頁範本。完整的 [HTML 版型](../../layouts/README.md) 定義頁面結構。

## 版面與互動

- 頁首和頁尾的 Logo 連回同語言首頁。頁首中央是搜尋欄，右上角的地球按鈕可切換語言。
- 拖曳得墨忒耳角色按鈕或面板標題列即可移動閱讀工具。瀏覽器會記住位置和字級。
- 首頁和文章都可跳到頁首或頁尾。首頁工具可探索標籤，文章工具可查看目錄、調整字級或回到首頁。
- 打字統計頁提供趨勢圖、紀錄表與首頁捷徑。滑鼠移動、點選或鍵盤聚焦可顯示資料點提示，密集資料會選取最靠近游標的點。
- 本站資訊視窗預設沒有開啟入口，可在按鈕加入 `data-site-info-open`。頁尾預設為 `© Code ICU`。

## 主題 API

[scripts/site_chrome.py](scripts/site_chrome.py) 使用 Python 標準函式庫。

```text
context(destination, lang, title, homepages, translations, asset_root, relative_url,
        *, search_root=None, is_home=False, layout="article", discovery_root=None,
        project_root=None, site=None)

copy_assets(destination, *, favicon=None, project_root=None, site=None)
```

`context()` 回傳 `navigation`、`site_assets`、`site_footer` 與 `site_ui` 四個 HTML 片段，供版型套用。

- `destination` 為目前頁面的輸出檔路徑，`lang` 與 `title` 為頁面語系和標題。`layout` 決定閱讀工具，選項為 `home`、`article` 和 `type`。`is_home` 保留供相容使用。
- `homepages` 是 `{語系: (顯示名稱, 首頁路徑)}`，必須包含目前語系。`translations` 是 `{語系: 同一頁的對應路徑}`，缺少對應頁面時，語言選單會標示並連回該語言首頁。
- `asset_root` 為靜態資源目錄。請用 `pathlib.Path` 傳入各目錄，並提供 `relative_url(目標路徑, destination)` 函式，回傳從目前頁面指向目標的相對網址字串。
- 傳入 `discovery_root` 時，`site_assets` 會加上指向該目錄下 `<lang>/rss.xml` 和 `sitemap.xml` 的連結。請另外提供這兩個檔案。

`copy_assets()` 的 `destination` 是靜態資源輸出目錄，應與 `context()` 的 `asset_root` 一致。傳入有效的 `favicon` 檔案會額外複製為 `favicon.ico`。`site` 參數保留供相容使用。

## 搜尋索引

搜尋、標籤篩選與探索標籤都會讀取 `search.<lang>.json`。請將各語言的索引放在 `search_root` 指定的目錄，省略時使用 `asset_root`。

索引是 JSON 陣列，每筆文章請提供 `title` 和 `href`，另可加入 `description`、`date`、`tags`（字串陣列）和 `text`（可搜尋的正文）。`href` 的相對路徑以索引檔為基準，搜尋結果只顯示與目前頁面同源的連結。

## 檔案與覆寫

兩個函式都接受 `project_root`。`context()` 逐檔優先使用專案的 `components/<檔名>.html`，缺少時使用主題元件。`copy_assets()` 先複製主題資源，再複製專案的 `assets/`，覆寫同名檔案並加入額外資源。隱藏檔與符號連結會略過。

[繁體中文首頁](pages/home.zh-TW.md) 和[英文首頁](pages/home.en-US.md) 兩份範本會在建站時複製至專案的 `pages/` 目錄。編輯專案中的範本並重建即可更新首頁。單獨使用這些範本時，需自行讀取頁首設定並將簡介轉成 HTML。

## 網站設定

`settings(site)` 會讀取 [theme.json](theme.json) 的 `defaults`，再用 `site` 字典覆寫同名設定。`context()` 會套用這些設定。

| key | 型別 | 預設／用途 |
| --- | --- | --- |
| `title` | string | 預設為 `Code ICU`，用於 Logo 的替代文字、資訊視窗與 RSS 連結 |
| `copyright` | string | 頁尾署名預設為 `Code ICU`，不含 `©` |
| `assistant_name` | string 或語系字典 | 閱讀工具名稱與收合按鈕預設使用「得墨忒耳」和「Demeter」 |
| `default_language` | string | 預設為 `zh-TW`，供呼叫端選擇預設語系 |
| `languages` | 字典 | 供呼叫端參考的語系列表，預設為繁體中文與英文。語言選單依 `homepages` 顯示 |
| `description` | string 或語系字典 | 網站介紹，呈現於資訊視窗 |
| `about_detail` | string 或語系字典 | 資訊視窗的補充介紹 |

語系字典優先使用完整語系代碼（如 `zh-TW`），其次使用基礎代碼（如 `zh`），都沒有時使用內建翻譯。純字串會用於所有語言。`copyright_name` 是 `copyright` 的相容別名，兩者皆提供時以 `copyright_name` 為準。

元件採用 Python `string.Template`，可使用 `${site_title}`、`${copyright_name}`、`${assistant_name}`、`${home_href}`、`${logo_src}`、`${avatar_src}` 等佔位符。字面上的 `$` 請寫成 `$$`。`context()` 會跳脫插入 HTML 的文字和 JSON 設定中的 `<`。
