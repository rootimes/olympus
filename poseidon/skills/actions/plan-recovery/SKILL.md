---
name: plan-recovery
description: Plan backup and disaster recovery for service continuity. Define recovery objectives (RTO and RPO), failover and failback strategy, drill scope, recovery order and stop conditions using available findings.
metadata:
  olympus-type: action
---

# 規劃備份、復原與營運持續

界定中斷情境、最低可用功能、容許中斷時間（RTO）與容許資料損失時間（RPO）。目標未定時列出選項及代價。規劃備份、切換、切回或演練時，讀[復原條件與演練範圍](../../../references/recovery.md)。評估替代環境能否承接流量時，讀[容量與成本](../../../references/capacity-cost.md)。

核對演練紀錄、計算 RTO 與 RPO 實測差距或執行已獲明確授權的隔離演練，統一用 `triton:verify-restore`。若已有相同版本、環境、情境與目標下的核對結果，直接引用其證據和差距，據此調整策略，不重新計算或還原。缺少證據時標明未驗證的假設。只要求計畫時不執行演練。

演練授權不涵蓋正式還原、切換、切回或刪除備份。線上事件用 `poseidon:respond-to-incident` 判讀，正式維運手冊由 Zeus 維護。

主導任務且分工有助時，自動調用 `agent_type` 為 `triton` 的子代理，限定查核或演練目標、範圍與授權。一次演練只指定一位執行者。受 Athena 指派、指定單人或無子代理時自行完成。

## 交付與驗收

交付復原目標、備份與切換策略、復原順序、每一步的前提與中止條件。核對方案能否支援最低可用功能。區分規劃估算、引用的實測結果與尚未驗證的依賴，說明哪些落差需要調整方案。
