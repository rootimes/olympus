---
name: herdr-multi-agent
description: Hestia inspects, opens, resumes or stops Herdr sessions under direct user control. Open interactive Codex profiles in requested tabs without assigning development work.
metadata:
  olympus-type: flow
---

# 管理使用者直接操作的工作階段

每個 tab 都能獨立接受使用者指令。Hestia 負責在 Herdr 準備工作環境，工作內容由使用者與該角色決定。使用者無須先經過其他主神。

## 階段與判斷

1. 分清查詢、建立分頁、啟動互動式 profile、接續與停止。單純預覽或調整分頁時，用[情境與分頁管理](../../actions/olympus-herdr-tab/SKILL.md)後停止。查詢時只讀取狀態。
2. 按[即時狀態與代理命令](references/herdr.md)確認目標專案、版本、workspace、tab 和 pane。若使用者要求開啟情境中各角色的互動式 Agent，先確認情境與角色對應、目標工作目錄及可用的 profile。名稱不明或未安裝時回報缺項，不擅自替換或安裝。
3. 已開啟正確角色時沿用，正在處理使用者指令的 session 保留原狀。只有明確要求啟動才在可用的互動 shell 啟動指定 profile。分頁可以重用，工作階段仍須獨立判斷。例如獨立審查不能沿用實作者的對話，明確要求開啟時在另一個 pane 使用乾淨的 session。禁止接管用途不明的程序或遞迴啟動控制者。
4. 啟動後確認實際 profile 與可互動狀態，讓使用者自行進入分頁下指令。不要送出開發 prompt、替使用者選技能、安排流程或要求其他角色回報。要求接續時先核對原工作階段與輸出，不能重送舊任務。
5. 停止前核對指定對象、目前操作與未保存成果，只處理使用者點名的工作階段。保留其他 pane、修改和上下文。

斷線、逾時、`blocked` 或 `unknown` 時，先查快照與程序狀態再決定能否恢復。無法確認時保留現場，不重複啟動或代按核准。

## 交付與驗收

依最新快照逐項回報 workspace、tab、pane ID、角色及受阻原因。啟動或接續後確認正確角色可接受輸入，停止後確認指定程序已結束且其他工作階段未受影響。`idle` 或 `done` 只描述程序狀態，不能推定已完成任務。
