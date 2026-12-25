---
name: review-application-security
description: Assess reported risks and review existing application, supply chain or mitigation evidence against applicable defensive requirements. Use for read-only control reviews.
metadata:
  olympus-type: action
---

# 防禦性資安審查

依需求和適用政策，界定受保護的資料、環境、版本與防護原則。列出控制項、預期結果及判定所需的證據。唯讀使用提供的設計、設定、報告和本機既有測試結果，隱去憑證與敏感值。不尋找漏洞、不執行測試、掃描、探測或攻擊。

- 審查個資、授權或保留條件時，讀[資料與權限防護判準](../../../references/protection-criteria.md)。需要制定設計要求時用 `ares:design-data-protection`。
- 審查依賴、建置來源或產物時，讀[供應鏈證據](references/supply-chain.md)。
- 逐項比對既有證據可直接用 `phobos:check-controls`。主導任務且分開比對有助時，自動調用 `agent_type` 為 `phobos` 的子代理，提供清單與證據範圍。受 Athena 指派、指定單人或無子代理時自行完成。

## 交付與驗收

Ares 複核比對結果，區分已確認的偏差與證據缺口。依證據判定影響範圍及風險優先順序，附理由、來源、改善要求與負責領域。複審時比對改善前後的證據，列出剩餘風險和待補資料。受 Athena 指派時將結果及跨角色需求交回 Athena。
