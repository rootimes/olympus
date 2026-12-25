---
name: plan-iac
description: Plan or review infrastructure as code, runtime configuration and drift. Use independently for service capacity, scaling, operating costs, SLIs, SLOs, error budgets, telemetry or alerts, including existing systems without IaC.
metadata:
  olympus-type: action
---

# 規劃基礎設施、容量與觀測

先界定服務、環境、期間和要做的決策。依需求選讀下列資料，任何一項都能單獨交付。分析既有系統的容量、成本或告警時，無須提供 IaC 或提出資源變更。

依現有證據作答，需要補查時用 `triton:check-environment`。規劃、估算與回放止於分析，不壓測、採購、改資源、啟用告警、變更值班路由或發送通知。另有實作需求時，用 `triton:execute-iac` 落實已界定的異動。實際變更須有使用者對目標與操作的明確授權。

主導任務且適合分工時，自動調用 `agent_type` 為 `triton` 的子代理，限定查核或實作範圍與授權，核對結果。每項異動由一人執行。受 Athena 指派、指定單人或無子代理時自行完成。

## 交付與驗收

- 資源或設定規劃依[設定與資源生命週期](references/configuration-lifecycle.md)對照宣告值、實際值與目標值，交付差異、異動順序、影響與回復條件。
- 尖峰、擴縮或費用估算依[容量與成本](../../../references/capacity-cost.md)核對負載與計費期間，列出瓶頸、餘裕、方案差額、假設與複驗方式。
- 服務指標、目標、遙測或告警設計依[服務觀測與告警](../../../references/observability.md)核對觸發及解除條件，附計算範例、門檻依據、應變責任與量測缺口。
