---
name: verify-restore
description: Check evidence from a backup restore drill or perform an explicitly authorized restore into an isolated target. Report data consistency, measured downtime and recovery point gaps.
metadata:
  olympus-type: action
---

# 核對隔離還原演練

只要求核對既有結果時，使用提供的備份清單、演練紀錄和驗證證據。準備演練、驗證一致性或計算復原落差時，讀[隔離條件與復原證據](references/restore-evidence.md)。備份作業成功無法證明可還原。

實際演練須有使用者對備份來源、復原點、隔離目的地與操作的明確授權。先確認隔離、權限、解密及資料處理限制，條件不明時停在檢查結果。依既定程序還原，結果不明時查原作業與目的地狀態，不重複觸發。

只依授權清理本次演練資源。遇到不一致或超出計畫的影響，停下並保留去識別證據交回委託者。不自行更換備份、改變目標、刪除備份或切換正式服務。

## 交付與驗收

回報還原結果、資料一致性、RTO 與 RPO 差距、缺漏和留存項目。附上計時起訖與最後一致的復原點，明列哪些結果來自既有紀錄、哪些是本次演練實測。
