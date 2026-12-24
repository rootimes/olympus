---
name: generate-article
description: Produce HTML articles through standard Markdown rendering or AI organization of raw sources. Coordinate research, authoring and optional static packaging.
metadata:
  olympus-type: flow
---

# 文章產生流程

Demeter 統一以 `resource/` 保存原料，`html/index.html` 交付可閱讀、可編輯的文章；完整流程預設交付 `static/` 壓縮部署包。

完整 blog 的新建使用 `demeter:create-blog`。已有 `.demeter-blog.json` 或 `.demeter-hugo.json` 的專案，文章修訂回到 `resource/<語言>/`，以 `demeter:build-blog` 重建整站，保留共用外觀、搜尋、分頁與訂閱。從 Hugo 匯入的專案會收錄 `posts/` 的文章及 `type/` 的統計紀錄。

1. 確定主題、讀者、語言、文章角度與輸出位置。沿用已知偏好，語言未指定時使用使用者目前的語言。可合理推定的細節說明假設後繼續。
2. 選擇處理路徑。使用者要求「Markdown 轉 HTML」、提供完整文章且未要求改寫時，使用 `demeter:render-markdown`，保留內容與順序。使用者要求整理 raw 資料、合併來源或重新撰文時，先使用 `demeter:research-topic`，再使用 `demeter:draft-article`。raw 可包含筆記、文字、Markdown、PDF 或可讀取的結構化資料；依檔案格式讀取，不把副檔名當成已理解內容。
3. 整理 raw 資料時，原檔放在 `resource/`，研究筆記另存 `resource/research.md`，記錄來源及待確認事項。PDF 的表格、圖像與掃描頁需視覺檢查或 OCR。`draft-article` 依使用者指定或既有的模板整理內容與布局；沒有模板時使用自訂布局。需要一致閱讀外觀時，可先另存含 `title`、`layout`、`lang` frontmatter 的 `resource/article.md` 再用 `render-markdown` 產生 HTML；該檔是整理後的文章，不可冒充原稿。
4. 檢查 HTML 的內容、來源連結與版面，確認本地圖片等資源位於 `html/` 內，使用可供部署的相對路徑。可用預覽工具時檢查排版。
5. 預設使用 `demeter:compile-article` 從 `html/` 建置 `static/`。使用者明確只要工作 HTML 時才略過打包。之後修訂回到 `html/` 再重建。
6. 回報採用的路徑、實際輸出位置、檢查結果與資料限制。只產生 HTML 時不要聲稱已建置 static；交付檔案不代表網站已發布。

未指定輸出位置時使用目前工作目錄的 `articles/<英文主題-slug>/`：

```text
resource/             原始 MD、PDF、來源資料與另存的研究筆記
html/index.html       AI 整理與布局的可編輯文章
html/assets/          文章使用的圖片等本地資源
static/index.html     工具產生的壓縮版
static/assets/        隨建置複製的部署資源
```

避免將 plugin 的 skills 來源與文章的 resource 混為一談。不要把所有原始資料自動放入部署包；文章需要公開提供某個原始附件時，將該附件複製到 `html/assets/` 並從 HTML 連結它。
