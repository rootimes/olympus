---
name: review-change
description: Review application code changes for regressions, compatibility issues and missing behavior without modifying files. Independent review requires a non-author.
metadata:
  olympus-type: action
---

# 審查程式變更

對照需求和指定基準確認審查範圍。檢查工作區時涵蓋已暫存、未暫存和本次新增的程式檔案。審查時不改檔。曾參與該變更的實作者只能回報自查結果。混合變更中的 CI/CD、部署腳本和基礎設施由 Poseidon 審查。

從差異追到實際呼叫端和可觀察結果，區分原有問題與本次引入或暴露的風險。檢查相關邊界、錯誤、重試與並行路徑，確認既有測試斷言能抓到具體回歸。需要重現時使用隔離的測試資料。

- 涉及契約變更或遷移時，讀取[版本相容性](../../../references/data-contracts.md)，核對新舊讀寫及中斷後的資料。
- 重構時比較同一輸入的回傳值、錯誤與副作用。不變量、終止條件或精度有疑義時，讀取[正確性推理](../../../references/correctness.md)，找出反例或說明適用範圍。
- 懷疑效能退化時，讀取[演算法成本與效能證據](../../../references/performance.md)，附上足以觸發問題的輸入規模、操作次數或實測結果。

## 交付與驗收

按影響排序列出問題，每項附檔案與行號、觸發條件、預期及實際結果、證據和修正建議。分列待查疑點。未發現問題時說明範圍和測試缺口。受 Athena 指派時交回 Athena 協調修正。複核時重查原案例和修正後的新差異。
