---
name: verify-restore
description: Verify existing restore drill evidence and calculate measured gaps against supplied RTO and RPO targets. Perform a new isolated restore drill only when explicitly authorized.
metadata:
  olympus-type: action
---

# 核對隔離還原演練

核對既有紀錄時保持唯讀，依[隔離條件與復原證據](references/restore-evidence.md)檢查備份清單、演練紀錄和一致性證據。沿用相同版本、環境、演練範圍與目標下可追溯的實測結果。若只改了目標，且計時與資料一致性的定義相同，沿用原始量測，僅更新差距。缺少目標時回報可確認的量測，交由 Poseidon 決定目標。備份作業成功無法證明可還原。

實際演練須有使用者對備份來源、復原點、隔離目的地與操作的明確授權。先確認隔離、權限、解密及資料處理限制，條件不明時停在檢查結果。依既定程序還原，結果不明時查原作業與目的地狀態，不重複觸發。

只依授權清理本次演練資源。遇到不一致或超出計畫的影響，停下並保留去識別證據交回委託者。不自行更換備份、改變目標、刪除備份或切換正式服務。

## 交付與驗收

回報還原結果、資料一致性、缺漏和留存項目。附上版本、環境、演練範圍、紀錄來源、計時起訖與最後一致的復原點。RTO 與 RPO 各列目標、實測值、差距及證據限制，明列哪些結果來自既有紀錄、哪些是本次演練實測。
