# ${title}

這個 Demeter 部落格使用 `${theme}` 主題。編輯 `resource/<語言>/` 的 Markdown、`pages/home.<語言>.md` 的首頁與 `.demeter-blog.json` 的網站設定。可直接修改 `assets/` 和 `components/`，並替換範例文章和打字資料。建置會重新產生 `html/` 與 `static/`。

## 建置與預覽

將 `<Demeter>` 換成 Demeter 原始碼或安裝後的 plugin 路徑。安裝版的技能路徑省略 `actions/`。

```sh
python <Demeter>/skills/actions/build-blog/scripts/build_blog.py .
python -m http.server 8877 --bind 127.0.0.1 --directory static
```

使用已安裝 Demeter 相依套件的 Python。瀏覽 `http://localhost:8877/`。正式部署前修改 `.env` 的 `SITE_URL` 再重建。CI 的同名環境變數優先。請將 `.env` 留在本機。

## 內容與索引

公開的 article 和 type 內容會列入首頁、搜尋和 RSS。`draft: true` 排除發布，`listed: false` 保留可直接造訪的公開頁面，但不收錄到列表。互譯版本使用相同的 `translation_key`。

建置會產生分頁、各語言的搜尋索引與 `rss.xml`，以及根目錄的預設語言 `rss.xml` 與 `sitemap.xml`。各語言即使沒有文章也會有首頁與訂閱。拖曳得墨忒耳閱讀工具可調整位置，並可用工具搜尋文章或調整字級。
