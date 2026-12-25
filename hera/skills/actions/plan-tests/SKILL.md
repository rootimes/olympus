---
name: plan-tests
description: Choose risk-based unit, integration, contract and end-to-end test coverage, expected outcomes and performance criteria for a change.
metadata:
  olympus-type: action
---

# 規劃測試範圍與案例

從需求、驗收條件、變更入口和既有測試確認行為與基準版本。預期結果有歧義時列出會改變判定的問題，交由 Apollo 釐清，避免直接把現況當成需求。

- 選擇功能案例或評估現有涵蓋範圍時，讀取[依風險選擇測試層級](references/test-levels.md)，為各風險選擇能揭露問題的觀察點。
- 有速度、吞吐量或資源需求時，讀取[效能測試的設計與判讀](../../../references/performance-evidence.md)，列出可比較的工作量和門檻來源。沒有門檻時僅規劃比較。

只要求規劃或評估時不改檔，無須執行測試。需要撰寫或更新專案測試計畫文件時，提供案例與依據給 Zeus。

## 交付與驗收

沿用專案格式或[測試案例表](templates/test-cases.md)。核對每項驗收條件能否對應到可操作的案例與可觀察的預期結果。區分現有涵蓋、待補案例、環境依賴及尚無法判定的項目。
