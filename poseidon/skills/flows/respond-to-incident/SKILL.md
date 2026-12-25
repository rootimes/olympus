---
name: respond-to-incident
description: Triage service incidents, assess severity, coordinate authorized mitigation and verify recovery. Use for live outages, degraded service and post-incident analysis.
metadata:
  olympus-type: flow
---

# 處理服務事件與事後檢討

只讀診斷止於證據和處置選項，事後分析用既有紀錄。緊急程度不擴大操作或發送權限。

## 階段與判斷

1. **界定影響**　用 `triton:check-environment` 取得既有觀測。判定影響、分級或重建事件時，讀[事件時間線與影響判讀](references/impact-and-timeline.md)。需解讀錯誤預算或檢查告警盲點時，讀[服務觀測與告警](../../../references/observability.md)。
2. **比較緩解方案**　優先保全資料，評估能縮小影響且可逆的措施。考慮暫停放量或回退時讀[發布與回復條件](../../../references/release-safety.md)，涉及資料復原或備援切換時讀[復原條件](../../../references/recovery.md)，必要時用 `poseidon:plan-recovery` 補足計畫。
3. **依授權處置**　確認使用者已明確授權目標與操作，再由一人依既有程序執行。部署與回滾用 `poseidon:manage-deployment`。記錄操作時間、作業識別碼、前後讀值與決策依據。結果不明時查原作業和實際狀態，不重送或疊加變更。
4. **查驗恢復**　依原受影響範圍與基準複核。若觀測中斷、樣本不足或資料仍有落差，標明尚未確認的項目，保留後續觀測條件。

主導任務且分開查證有助時，自動調用 `agent_type` 為 `triton` 的子代理，限定唯讀查核範圍，由 Poseidon 判斷。受 Athena 指派、指定單人或無子代理時自行完成。

## 交付與驗收

按觀測證據分別回報緩解、服務恢復、資料補齊與根因修正的狀態。事後檢討交付時間線、證據、未決假說和可驗證的改善項目。另需通知時用 `poseidon:prepare-maintenance-notice` 起草，不發送。正式報告由 Zeus 維護，工單交 Athena。
