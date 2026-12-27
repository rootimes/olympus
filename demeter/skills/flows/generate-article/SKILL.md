---
name: generate-article
description: Coordinate Demeter startup (啟動 or start), blog setup followed by a local build, or a multi-stage article from sources to a verified deliverable. Startup preserves existing copy.
metadata:
  olympus-type: flow
---

# 啟動部落格或完成文章

依明確委託選擇一條路徑。只要求初始化、重建、查證、撰稿、原文轉檔或打包時，直接用對應的 Action。只啟動網站時沿用現有原稿。要求新站連同首篇文章時走文章路徑，等內容備妥才建置。

## 階段與判斷

### 啟動部落格

1. 在 `resource/` 的上層目錄核對[專案設定](../../../references/blog-content.md)。已有 `blog.json` 時直接進入建置。設定無效、無法讀取或路徑衝突時保留現況並回報，不重新初始化。
2. 只有缺檔時才依[首次設定](../../../references/blog-content.md#首次設定)逐題確認，顯示預設值並等候回答。跳過已有答案，接受「全部用預設」。只重問無效欄位，取消或未答完時不寫檔。
3. 答案齊全後用 `demeter:create-blog` 在原目錄初始化。指定新目錄時依委託建立新專案。確認設定與原稿完好再進入建置。
4. 使用 `demeter:build-blog` 完成一次整站建置。[終端啟動程式](../../../scripts/start.py)已完成同一次建站與建置時，直接驗收其結果。不要在對話中再執行啟動程式或另開一個 Codex。

### 製作文章

1. 確認素材、讀者、語言與目的地。獨立文章預設放在 `articles/<英文主題-slug>/`。加入部落格時沿用既有設定。新站需要初始化時只做上方設定與建站階段，指定新目錄可用 `--empty` 略過範例。此時先不建置。
2. 已有完稿且要求保留原文時跳過研究與改寫。需要查證的部分用 `demeter:research-topic`。證據不足時標明疑點，無法支持的主張先暫停。
3. 需要重組或撰文才用 `demeter:draft-article`。部落格沿用其 Markdown 來源。獨立文章若已有可編輯 HTML 就沿用，若要將完稿 Markdown 套版則用 `demeter:render-markdown`。只要草稿或 HTML 時交付即止。
4. 部落格檢查文章語言與收錄設定後，用 `demeter:build-blog` 建置整站一次。獨立文章需要部署包時，用 `demeter:compile-article` 打包已確認的 HTML 與附件。檢查失敗時修正來源，只重做受影響階段。

## 交付與驗收

交付指定成果的位置、已沿用的證據、限制與警告。啟動或建置網站時比對建置報告與實際頁面，依[收錄規則](../../../references/blog-content.md)確認各語言的首頁、搜尋與 RSS。文章另核對內容、引用、圖片及原稿保存情況。獨立部署包須能讀取本機資源且不含私人資料。到本機驗收即止，不自動提交或部署。
