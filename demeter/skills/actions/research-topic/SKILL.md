---
name: research-topic
description: Read raw notes, text, Markdown, PDF or structured source data and gather article evidence, producing research notes connecting claims to source files, URLs or PDF pages. Use before synthesizing raw material into an article.
metadata:
  olympus-type: action
---

# 文章資料蒐集

使用目前可用的搜尋、瀏覽或已授權資料工具，按文章主題蒐集資料。工具不足時，保留可以確認的部分並指出缺口，不聲稱已查閱未開啟的網頁。

raw 資料不限定 PDF/Markdown。純文字與筆記直接讀取；CSV/JSON 依其結構解析，記錄使用的檔名、欄位、單位及必要的計算方式。使用者只要求整理提供的內容時，先以這些原料為依據，外部搜尋按內容需要補充。

先讀取使用者提供的 `resource/` 內容。MD 可直接讀取；PDF 使用目前可用的 PDF 工具擷取文字，保留文件名稱與頁碼。涉及表格、圖像、欄位布局或掃描頁時，應渲染相關頁面檢查或使用 OCR；文字擷取為空不代表文件沒有內容。缺少 PDF/OCR 工具時，明確指出無法確認的頁面，不猜測內容。不覆寫原始檔，必要的整理筆記另存為 `resource/research.md`。

- 優先查閱原始文件、官方資料與第一手研究；技術敘述以官方文件或原始研究為依據。
- 對容易變動的資訊確認發布、更新與事件日期；依文章需要交叉比對不同來源。
- 筆記包含主張、支持該主張的來源標題與 URL、適用時的日期，以及矛盾或待確認事項。區分來源事實、作者觀點與推論。
- 用自己的話摘要，保留引用歸屬；不要直接拼接來源文章或捏造引言。

## 交付與驗收

交付研究筆記，逐項核對重要主張能否追溯到原文、頁碼或資料欄位。標明相互矛盾、無法查閱或仍待查證的內容。需要保存時寫入指定的 Markdown 檔案。只要求研究時，到筆記為止。
