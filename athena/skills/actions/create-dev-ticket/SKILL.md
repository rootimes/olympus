---
name: create-dev-ticket
description: Draft or check development tickets for APIs, databases, integration tests, bugs, migrations, refactoring and performance. Produce ready-to-use content without operating a board.
metadata:
  olympus-type: action
---

# 起草開發工單

先確認目標與範圍。沿用使用者的事實和用詞，既有程式、文件或規格提供的要求附上來源。只讀取本次工作適用的範本。

- 實作或修改 API：[API 開發範本](templates/api-ticket.md)
- 設計關聯式資料庫表與關係：[DB relation schema 範本](templates/db-relation-schema-ticket.md)
- 撰寫跨元件測試：[整合測試範本](templates/integration-test-ticket.md)
- 修復可重現的錯誤：[Bug 修復範本](templates/bugfix-ticket.md)
- 遷移或回填既有資料：[資料遷移範本](templates/data-migration-ticket.md)
- 改善內部結構或償還技術債：[重構範本](templates/refactor-ticket.md)
- 改善延遲、吞吐量或資源使用：[效能改善範本](templates/performance-ticket.md)

## 交付與驗收

同一張票可合併多種範本的要求。每張票都要有以下四欄。若指定分票，說明票與票之間的依賴。

- **標題**　用單行描述可辨識的工作成果。
- **描述**　保留背景、範圍、具體要求、限制與依賴，逐項核對範本的領域細節。
- **驗收條件**　列出能獨立檢查、對應上述要求的清單。
- **待確認事項**　無依據的資訊標示「待確認」，確無缺口時填「無」。避免推測端點、欄位、測試結果、負責人、優先級、工期或截止日。

核對每項要求都有可觀察的驗收條件或明列的缺口。只交付草稿，收到看板流程委託時將四欄交回，不假定看板已有對應欄位。此步驟不查寫看板、不分派、不實作或宣稱已開票。
