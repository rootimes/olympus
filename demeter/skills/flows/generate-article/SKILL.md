---
name: generate-article
description: Coordinate source checks, writing and rendering for a standalone article or a blog post, then verify the requested local deliverable.
metadata:
  olympus-type: flow
---

# 從素材到可閱讀的文章

先確認素材、讀者、語言、交付位置與需要的成品。沿用已確認的決定和中間產物。只要求研究、撰稿、轉檔或打包時，直接選用相應的 Action。

## 階段與判斷

1. **選定目的地。** 獨立文章預設放在 `articles/<英文主題-slug>/`。要加入部落格時先確認[專案與收錄規則](../../../references/blog-content.md)。既有站沿用原設定，新站才使用 `demeter:create-blog` 搭配 `--empty`。
2. **確認素材。** 已有完整 Markdown 且要求保留原文時跳過研究和改寫。筆記、PDF 或多份來源需要查證時，先用 `demeter:research-topic` 取得可追溯的筆記。關鍵證據不足時保留疑點，無法支持主張就先停止該部分。
3. **決定文章形式。** 需要重組或撰文時，用 `demeter:draft-article` 依筆記完成草稿。部落格使用對應語言的 Markdown。獨立文章可直接設計 HTML，或先寫成 Markdown 再用 `demeter:render-markdown` 套版。只要求草稿時交回草稿，不重建網站。
4. **組裝指定成品。** 部落格文章核對 frontmatter 後以 `demeter:build-blog` 重建一次。獨立文章核對可編輯的 `html/index.html` 與附件，若只要 HTML 就停止。完整的單篇成品再用 `demeter:compile-article` 打包到 `static/`。檢查失敗時回到產生該內容的階段修正，不手改部署檔。

## 交付與驗收

回報實際採用的路徑、成品位置、來源限制和未解警告。核對內容、引用、圖片、版型與原稿保存情況。部落格要確認文章是否按草稿和收錄設定出現在各語系頁面、搜尋及 RSS。獨立部署包要核對 HTML 與本機資源完整且不含私人資料。只回報已驗證的本機成果，不自動提交或部署。
