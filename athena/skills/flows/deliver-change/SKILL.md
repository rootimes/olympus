---
name: deliver-change
description: Plan dependencies, schedules, handoffs and acceptance across engineering stages or roles. Coordinate execution only when explicitly requested.
metadata:
  olympus-type: flow
---

# 安排開發流程與交接

適用於安排工作順序、跨角色交接和分階段驗收。只需估工、比較成本、決定優先順序或取得一項協作建議，用 `athena:plan-delivery`。只查交付進度，直接用 `nike:check-delivery`。使用者可直接指揮各分頁的主神，不接管或重派已有安排。

## 階段與判斷

1. **確認起點。** 核對交付目標、適用版本、已有分工與驗收依據。沿用仍適用的估算、優先建議與進度核對結果。缺少必要估算時用 `athena:plan-delivery` 補足，缺少進度證據時用 `nike:check-delivery` 釐清缺口。
2. **安排順序與交接。** 依[領域分工](../../../references/routing.md)和[依賴範例](references/dependencies.md)列出每步的負責角色、前置成果、範圍與完成證據，按[交接指引](../../../references/teamwork.md)說明下一位接手者需要什麼。區分可並行與需等待的工作。需要排程時依最長依賴路徑、共用人力及審查瓶頸估計時程。只要求規劃時交付計畫後停止。
3. **依委託範圍執行。** 另有工單要求時，草稿用 `athena:create-dev-ticket`、查詢或建立 Plane 工單用 `athena:work-items`、既有工單的分派用 `athena:assign-task`。工單操作和排程不授權啟動代理或實作。只有明確受託執行時才協調分工，前置成果不足時保留阻礙並繼續不受影響的工作。版本整合用 `athena:integrate-changes`。
4. **判斷能否交接。** 採用同一版本、範圍和驗收條件下的進度核對結果，僅對新增或失效的證據用 `nike:check-delivery` 補查。依結果判斷能否進入下一階段。獨立審查須由未參與實作的人完成。

## 分工界線

指定單人處理時不派工。適合獨立處理時依可用角色的小寫名稱指定 `agent_type`，例如委派進度核對時指定 `nike`。每份檔案限一位作者。不可操作 Herdr、調用工作區控制者或向使用者的分頁發送指令。推送、部署或發布各依授權執行。

工單操作留給 Athena。專案技術文件交給 Zeus，僅提供原則、決議與技術證據，另開不繼承工單脈絡的工作。不得傳送工單識別碼、連結、內文或附件。無法隔離時只整理獨立的文件需求。

## 交付與驗收

規劃時交付各階段的順序、依賴、接手角色與驗收條件。受託執行時引用進度核對結果，說明哪些交接已完成、哪些仍受阻，以及下一個需要的決定。計畫中的工作不能算入已完成項目。
