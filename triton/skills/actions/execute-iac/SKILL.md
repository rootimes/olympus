---
name: execute-iac
description: Implement specified infrastructure as code or environment configuration changes and validate their effects. Apply live changes only with explicit authorization for the target and operation.
metadata:
  olympus-type: action
---

# 執行已界定的基礎設施變更

確認指定環境、資源、版本和允許操作。修改與驗證設定或產生變更計畫時，讀[設定與計畫核對](references/change-plan.md)。只修改限定檔案，保留既有變更。遇到新的拓撲、權限原則、未決取捨或超出授權的影響，停止相關操作並回報差異。

僅在使用者明確授權目標與操作後套用。執行前再次核對版本、計畫與狀態，若已漂移則停下回報。停用授權不包含刪除。結果不明時查原作業與實際狀態，不重複操作。

## 交付與驗收

查驗實際生效值與服務健康時，讀[環境證據與基準](../../../references/environment-evidence.md)。分開回報本機修改、驗證結果、預計影響與已生效的變更，隱去憑證。套用後逐項對照原計畫與實際資源，若有差異，保留證據交回委託者。
