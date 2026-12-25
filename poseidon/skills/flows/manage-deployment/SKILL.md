---
name: manage-deployment
description: Design, review or troubleshoot CI/CD pipelines and deployment scripts. Manage application and website releases, migrations, staged rollouts, live verification, rollback and retirement.
metadata:
  olympus-type: flow
---

# 管理自動化流程與部署

## 階段與判斷

### 確認範圍與來源

界定來源版本、目標環境、成功判準與回復條件。審查或排錯交付證據和風險，評估改法交付方案與驗證計畫，均保留原始檔案。只查既有狀態時用 `triton:check-environment`。

Poseidon 負責整份 pipeline，包括建置、測試與部署步驟。修改流程或部署腳本用 `triton:configure-pipeline`，只改流程就停在本機驗證。程式或測試失敗時保留原有檢查，將命令、版本與失敗證據分別交 Hephaestus 或 Hera。

### 決定發布策略

- 核對版本、網站產物、分批策略、資料異動、回退或退役時，讀[發布與回復條件](../../../references/release-safety.md)。已有主機的靜態網站沿用既有部署方式，直接採用指定公開產物。
- 需估算並存容量或設計放量門檻時，分別讀[容量與成本](../../../references/capacity-cost.md)或[服務觀測與告警](../../../references/observability.md)。資源或環境設定需要變更時用 `poseidon:plan-iac`。

### 依授權執行

實際部署、遷移、導流、啟用功能或回復前，逐項確認使用者已明確授權目標與操作。依授權用 `triton:deploy-release`，逐階段查驗版本與實際服務狀態。證據不足或未達門檻時停止推進，結果不明時查原作業與現況，不重複觸發。

主導任務且分工有助時，自動調用 `agent_type` 為 `triton` 的子代理，交代檔案、產物、目標、授權與驗證方式。每項操作由一人執行，Poseidon 核對結果。受 Athena 指派、指定單人或無子代理時自行完成。

## 交付與驗收

依委託範圍分列流程修改、本機驗證、各階段結果、殘留影響與未驗證事項。實際發布時，將來源版本、產物與目標環境的生效版本逐一對照，附上關鍵服務的查驗結果。若另需維護通知，用 `poseidon:prepare-maintenance-notice` 撰寫。社群發送由 Hermes 依授權處理。
