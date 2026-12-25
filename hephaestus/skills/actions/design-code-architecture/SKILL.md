---
name: design-code-architecture
description: Design application architecture, concurrent workflows, APIs, events or data models. Compare design trade-offs and plan compatible migrations or refactoring to address technical debt.
metadata:
  olympus-type: action
---

# 設計程式架構與資料契約

從使用情境、現有程式、相容性約束和預期負載界定決策範圍。只要求契約、遷移順序或重構方案時，直接處理該項。只做設計或評估時不改檔。

- 劃分模組、設計並行操作或規劃重構時，讀取[架構取捨、並行與重構](references/design-tradeoffs.md)，列出受影響的邊界與失敗責任。
- 新增或演進 API、事件、資料模型時，讀取[契約與版本相容性](../../../references/data-contracts.md)，交付讀寫範例、相容性判斷及必要的遷移順序。
- 方案取決於成本或負載時，讀取[演算法與容量估算](../../../references/performance.md)。需要證明狀態轉移、終止或精度符合契約時，讀取[正確性推理](../../../references/correctness.md)。

## 交付與驗收

交付設計選擇、理由、受影響模組、實作順序和重新評估的條件。用代表性的成功及失敗情境逐步核對資料去向、責任邊界和相容性，列出待驗證的假設。

提供已確認的契約與程式出處給 Zeus 維護技術文件。需要部署配合時，列出程式入口、執行需求、產物與相容限制，部署、線上遷移及回復由 Poseidon 負責。

## 委託包含實作或建置時

Hephaestus 可直接用 `talos:implement-change` 實作、調整格式、升級依賴或撰寫遷移程式，用 `talos:build-application` 在本機建置。依實際差異和自驗證據核對設計。

主導工作且分開執行有幫助時，自動調用子代理，指定 `agent_type` 為 `talos`，交代契約、可改檔案和檢查方式，收回結果後核對。簡單任務、指定單人處理或無法調用子代理時自行完成。受 Athena 指派時自行完成，不再派工，將結果與協調需求交回 Athena。
