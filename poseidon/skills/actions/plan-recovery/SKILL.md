---
name: plan-recovery
description: Plan backup and disaster recovery for service continuity. Assess recovery time and data loss objectives (RTO and RPO), failover, failback and isolated restore drills.
metadata:
  olympus-type: action
---

# 規劃備份、復原與營運持續

界定中斷情境、最低可用功能、容許中斷時間（RTO）與容許資料損失時間（RPO）。目標未定時列出選項及代價。規劃備份、切換、切回或演練時，讀[復原條件與演練範圍](../../../references/recovery.md)。評估替代環境能否承接流量時，讀[容量與成本](../../../references/capacity-cost.md)。

核對演練證據或執行已獲明確授權的隔離演練時，用 `triton:verify-restore` 並複核實測結果。演練授權不涵蓋正式還原、切換、切回或刪除備份。線上事件用 `poseidon:respond-to-incident` 判讀，正式維運手冊由 Zeus 維護。

主導任務且分工有助時，自動調用 `agent_type` 為 `triton` 的子代理，限定查核或演練目標、範圍與授權。一次演練只指定一位執行者。受 Athena 指派、指定單人或無子代理時自行完成。

## 交付與驗收

交付復原順序、每一步的前提與中止條件。對照最低可用功能與最後一致的復原點，分別說明 RTO、RPO 的差距。標出估算、演練實測及尚未驗證的依賴。只要求計畫時不執行演練。
