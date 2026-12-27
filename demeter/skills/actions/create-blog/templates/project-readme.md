# ${title}

這個 Demeter 部落格使用 `${theme}` 主題。網站設定放在 `blog.json`，首頁文案在 `pages/home.<語言>.md`。可直接修改 `assets/` 和 `components/`，缺少的資源會使用內建主題。

## 建置與預覽

在本目錄執行下列指令。Demeter 會依 `blog.json` 直接重建 `html/`、`static/` 與 `build-report.json`。

```sh
codex --profile demeter 啟動
```

若只想在終端建置與預覽，請將 `<Demeter>` 換成 Demeter 原始碼或已安裝的 plugin 路徑。

```sh
python "<Demeter>/scripts/start.py" --build-only
python -m http.server 8877 --bind 127.0.0.1 --directory static
```

瀏覽 `http://localhost:8877/`。正式部署前修改 `blog.json` 的 `site_url` 再重建。環境變數 `SITE_URL` 優先，其次為既有 `.env` 的 `SITE_URL`。

## 內容與索引

把 `.md` 或 `.markdown` 放進 `resource/` 或其子目錄。`resource/original/` 與 `resource/assets/` 下的文件不列為文章。未填 `title` 時使用第一個 H1，若沒有 H1 則使用檔名。語言預設為主要語言，可用 `lang` 指定。放在語言目錄時，填寫的 `lang` 必須與目錄一致。互譯版本使用相同的 `translation_key`。

公開的 `article` 和 `type` 內容會列入首頁、搜尋和 RSS。`draft: true` 排除發布，`listed: false` 保留可直接造訪的公開頁面，但不收錄到列表。

建置會產生分頁、各語言的搜尋索引與 `rss.xml`，以及根目錄的預設語言 `rss.xml` 與 `sitemap.xml`。各語言即使沒有文章也會有首頁與訂閱。拖曳得墨忒耳閱讀工具可調整位置，並可用工具搜尋文章或調整字級。
