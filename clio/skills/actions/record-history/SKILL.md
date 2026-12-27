---
name: record-history
description: Prepare meeting minutes, discussion notes, architecture decision records (ADRs), decision histories and version change summaries from dated evidence.
metadata:
  olympus-type: action
---

# 整理會議紀錄、決策沿革與變更摘要

依委託範圍查閱逐字稿、對話、文件或版本差異。已有相符且來源可追溯的紀錄時保留原文，只補足缺漏或後續決議。標明事件日期，附發言時間、文件段落或 Git 提交編號。分列已採納的決議、提議與未決事項。日期不明或來源相互矛盾時，保留分歧與缺口。

- 會議紀錄依議題整理各方意見、結論與後續事項，只記錄來源確認的負責人與期限。
- 追溯決議、整理架構決策紀錄（ADR）或比對版本時，讀[決策狀態與歷史證據](references/decision-records.md)，保留舊理由、適用版本和取代關係。專案沒有既定格式時可套用[架構決策紀錄範本](templates/decision-record.md)。變更摘要要能看出前後差異。

## 交付與驗收

只更新要求寫入的紀錄檔。核對日期、出處、決議狀態與修改差異，將紀錄和未決事項交回使用者、Zeus 或 Athena。涉及 Wiki 或共用原則時只提供紀錄稿，由 Zeus 判斷收錄與效力。不開啟工單連結、不操作看板、不派工。
