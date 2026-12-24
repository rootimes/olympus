---
name: draft-article
description: Organize notes or research into a Markdown post for a Demeter blog, or an editable standalone HTML article, preserving source attribution.
metadata:
  olympus-type: action
---

# 整理內容並設計文章 HTML

若交付目標是 Demeter blog，把文章寫入該專案 `resource/<語言>/posts/<slug>.md`，補上 `title`、`date`、`lang`、`layout: article` 等 frontmatter。打字紀錄使用 `type` 版型。段落依原始資料與使用者要求整理，完成後交給 `demeter:build-blog` 產生整站。下列 `html/index.html` 流程適用於獨立文章。

依讀者、主題與資料產生 `html/index.html`。`resource/` 是原始資料層，`html/` 是 AI 加工與人工修訂層；不要將原始檔覆寫成加工後的內容。

raw 資料先由 `research-topic` 整理成來源筆記，根據已知主題與讀者決定文章主軸，再產生 HTML。CSV/JSON 等資料需保留欄位、單位和來源關係；不足以支持結論時明列缺口。若需要固定閱讀版型，先另存整理後的 `resource/article.md`，再交給 `demeter:render-markdown`。完整 Markdown 只需轉格式時直接使用該 action。

- 先找到本 skill 所屬的 plugin 根目錄（向上尋找 Demeter 的 `plugin.json`），閱讀 `templates/blog/README.md` 並依其規則選用 site template。沿用使用者指定或 blog 專案既有的模板；多個候選且無法判斷時先詢問。指定模板不存在時指出缺少的名稱；尚無模板時說明採用自行設計的布局。
- 將選定模板所需的 HTML 與本地資源複製到文章 `html/` 後再加工內容；保留共用模板原檔、授權與署名資訊，並修正文章中的資源路徑。
- 先理解與重組資料，再撰寫清楚的論點、導言、章節與具體例子。保留來源歸屬、PDF 頁碼及推論的不確定性，不虛構引用或個人經驗。
- 依文章需要設計閱讀布局，例如導讀、目錄、重點卡片、比較表或圖說；只加入有助理解的元素。Markdown 可以作為暫存大綱，但不限制 HTML 的布局。
- 產生完整、可閱讀的 UTF-8 HTML，包含語言、viewport、文件標題與語意化標記。提供響應式版面與可讀的字級、行距、對比；程式碼區塊保留縮排，圖片有替代文字。
- 優先採用精簡 CSS，避免為簡單布局加入 JavaScript、外部字型或大型框架。工作層的 HTML 保留可讀格式，壓縮交給建置工具。
- 本地資源放在 `html/assets/`，使用部署後仍有效的相對路徑。來源引用優先連到已查閱的公開來源；若要公開提供原始 PDF，明確複製該附件到 `html/assets/`。不要用部署包外的 `../resource/` 或本機絕對路徑作為頁面連結。
- 查證不足時回到 `demeter:research-topic`，不要把原始資料中尚未確認的主張寫成定論。
- 修訂內容、樣式與布局都以 `html/` 為依據。需要壓縮打包時再交給 `demeter:compile-article` 產生 `static/`；從 Markdown 重轉時需先把要保留的內容修訂同步回整理後的 Markdown。

交付實際 HTML 與資源路徑；只完成工作層時不要聲稱靜態部署包已建置或網站已發布。
