---
name: assign-task
description: Assign or reassign existing Plane work items to project members when the user asks to allocate tasks or change assignees. Do not create tickets or draft their content.
metadata:
  olympus-type: action
---

# Plane 任務分派

只變更既有 Plane work item 的負責人，保留標題、內容與狀態。開票並分派的整體請求由 [work-items](../../flows/work-items/SKILL.md) 協調。本動作收到已確認的工單 ID 後才處理分派，不自行開票或重啟流程。

若透過 HTTP API 操作，先讀共用的 [Plane v1 API 備忘](../../../references/plane-api-v1.md)。不要將 API key、session cookie 或 OAuth token 存進 skill、ticket 內容或 repository。

1. 從使用者提供的連結、識別碼或專案資訊找到目標 work item；名稱搜尋有多個結果時，先確認是哪一張票。
2. 確認要分派給誰，讀取該專案的成員名單並比對名稱或 email。遇到同名、找不到成員或未指定人選時，不猜測使用者 ID，也不自行邀請或新增成員；請使用者釐清。
3. 讀取目前的負責人。若已有負責人，辨別使用者要「新增共同負責人」還是「改派／取代」；不明確時先確認，避免移除既有負責人。批次分派前列出每張票與預計負責人，確認歧義已排除。
4. 使用當前可用的已授權 Plane 工具、登入中的網頁介面或已配置認證的 API，只更新 assignees。若透過 API，依新增或取代意圖組成完整的目標負責人列表，保留不應移除的人；不要把其他欄位一併寫入。沒有可用認證時，交付待執行的分派清單，不聲稱已變更。

## 交付與驗收

逐張讀回工單，比對實際與預期的負責人清單，確認應保留的成員仍在。回報工單連結或 ID、分派結果與未完成項目。請求結果不明時先讀回，不盲目重送。
