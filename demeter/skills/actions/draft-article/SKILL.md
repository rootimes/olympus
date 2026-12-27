---
name: draft-article
description: Write or revise a draft from supplied notes and evidence. Deliver Markdown for a blog or editable HTML for an independent article.
metadata:
  olympus-type: action
---

# 撰寫或修訂文章

只有要求撰寫、重組或修訂內容時才使用。完稿原文轉 HTML 直接用 `demeter:render-markdown`，不重寫草稿。

依題目、讀者、使用者要求與已有的證據安排導言、論點、例子與結尾。保留來源、PDF 頁碼、資料欄位與單位。證據不足時標記待確認項目，不把推論寫成定論。保留 `resource/` 的原始資料。

- 部落格草稿依[內容與收錄規則](../../../references/blog-content.md)寫入對應語系的 Markdown，沿用互譯及草稿設定。僅要求新增草稿時標記 `draft: true`。既有文章的公開狀態依使用者要求調整。
- 獨立文章需要固定版型時交付整理過的 `resource/article.md`，保留之後套版所需的 `title`、`lang`、`layout`。
- 獨立文章需要自訂版面時交付可編輯的 `html/index.html`。依[模板說明](../../../templates/blog/README.md)沿用指定風格，保留授權與署名。使用語意化 HTML、合適的字級與對比，檢查手機排版、圖片替代文字和程式碼縮排。只將可交付的附件放入 `html/assets/`，用相對路徑連結，避免引用私有檔案。

## 交付與驗收

交付草稿位置與未確認事項，核對內容、引文及格式符合指定讀者與用途。修訂時說明改動範圍，確認沒有覆蓋原始素材。撰稿到此結束，不自行重建、打包或發布。
