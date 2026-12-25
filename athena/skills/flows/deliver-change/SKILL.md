---
name: deliver-change
description: Arrange an engineering workflow, dependencies, ownership, handoffs and acceptance evidence. Coordinate execution only when the user requests it. Planning alone does not start work.
metadata:
  olympus-type: flow
---

# 安排開發流程與交接

Athena 負責工單、流程與依賴。使用者可以直接指揮各分頁的主神，這些工作不必經過 Athena。由使用者直接指揮的工作，未受託時不接管、不重派。

## 階段與判斷

1. 先分清楚要規劃、開票、查進度，或已明確要求執行。核對目標、現有進度、適用版本與驗收依據。簡單估算、排序或流程改善用 `athena:plan-delivery`。需要交接時參考[團隊協作指引](../../../references/teamwork.md)。
2. 依[領域分工](../../../references/routing.md)和[依賴範例](references/dependencies.md)列出每步的負責角色、前置成果、輸入、範圍與完成證據。區分能並行、需要等待及使用者已安排的工作。只要求流程時交付計畫後停止。
3. 只要草稿用 `athena:create-dev-ticket`。依要求查詢或建立 Plane 工單用 `athena:work-items`，實際分派看板負責人才用 `athena:assign-task`。開票、安排順序與看板分派都不會啟動 Agent 或實作功能。只查狀態時依已有證據回報。
4. 另有明確的執行委託時，只在指定範圍內協調。先確認哪些部分已由使用者或其他角色負責。需要獨立處理時，依可用角色的小寫名稱指定 `agent_type`。每份檔案限一位作者。不可操作 Herdr、調用工作區控制者或向使用者的分頁發送指令。
5. 工單操作留給 Athena。專案技術文件交給 Zeus，僅提供原則、決議與技術證據，另開不繼承工單脈絡的工作。不得傳送工單識別碼、連結、內文或附件。無法隔離時只整理獨立的文件需求。
6. 受託統整進度時可直接用 `nike:check-delivery`。另有執行委託且適合獨立比對時可指定 `agent_type` 為 `nike`。獨立審查由未參與實作的人負責，版本整合使用 `athena:integrate-changes`。

指定單人處理時不派工。推送、部署或發布各依授權執行。

## 交付與驗收

規劃時逐步核對前置成果、負責角色與完成證據，缺少依賴的步驟標為等待。查進度或受託執行時，按同一版本比對成果、差異與驗證紀錄，分列完成、受阻及未決事項。計畫中的工作不能算入已完成項目。
