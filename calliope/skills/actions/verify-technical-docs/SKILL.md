---
name: verify-technical-docs
description: Perform a read-only check of project documentation against a code revision, release, API contract or test result. Report discrepancies and evidence gaps without editing files.
metadata:
  olympus-type: action
---

# 唯讀核對文件、程式與版本

可直接查驗既有文件，無須先撰寫或更新。確認讀者、文件用途、目標版本與查驗範圍，逐項擷取可核實的敘述，保留文件位置。依[版本與證據比對方式](../../../references/version-evidence.md)選擇相同基準的證據，核對相關指令、設定、契約、範例與連結。

保留工作目錄和文件原貌。只在獲授權、能隔離且無外部副作用時執行範例。部署、資料遷移等操作只核對已有證據。跳過工單與看板連結，遮蔽敏感輸入與輸出。

## 交付與驗收

逐項回報文件段落、比對版本、證據位置、相符或差異、讀者影響與最小修訂建議。分清靜態檢視、已實測與未驗證的結果。規格和程式衝突時保留雙方依據，交由領域主責確認，不自行選定正確版本或改稿。
