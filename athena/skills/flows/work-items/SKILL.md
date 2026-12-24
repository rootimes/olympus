---
name: work-items
description: Find, read or create Plane work items and update their non-assignee fields when the user names Plane or provides a Plane project or work-item URL. Invoke create-dev-ticket for development-ticket content and assign-task for assignees.
metadata:
  olympus-type: flow
---

# Plane work item 工作流程

這個 flow skill 負責定位 Plane 專案、查詢與建立 work item、更新非負責人欄位。只要求查詢時，讀取指定範圍並回報結果與來源後結束。建立開發 ticket 時，先用 `$create-dev-ticket` 產生票內容，再由本 flow 寫入 Plane。非開發工作項目沿用使用者的需求。分派或更換負責人由 [assign-task](../../actions/assign-task/SKILL.md) 處理。若同時要求開票與分派，先建立 work item，再執行分派 action。

以使用者提供的網址或目前明確的看板脈絡定位 workspace 與 project。網址的 `/{workspace_slug}/projects/{project_id}/` 路徑可用來辨識專案。當使用者指「這個看板」且沒有足夠脈絡時，請提供看板連結或專案名稱。

## 操作流程

1. 確定 Plane instance、workspace 與 project。查閱既有 work items 或搜尋相近標題，避免把既有票當成新需求重建。
2. 若要建立開發 ticket，載入並執行 [$create-dev-ticket](../../actions/create-dev-ticket/SKILL.md)：依任務類型選用其範本，取得「標題、描述、驗收條件、待確認事項」四欄。使用者已提供完整內容時仍交由該 skill 檢查與整理，保留原意，不憑空補規格。這一步只產生內容，不操作 Plane。
3. 使用當前可用的已授權 Plane 工具、登入中的網頁介面，或已配置認證的 API。沒有可用認證時，回報能確認的範圍並交付草稿；不要聲稱已變更看板。
4. 建立 work item 時，將「標題」映射到 Plane 名稱；將「描述」寫入正文，並在正文附上「驗收條件」清單與非空的「待確認事項」。不要假定 Plane 有同名的自訂欄位，也不要將交接欄位名稱原樣重複貼入正文。只設定使用者指定或已從專案查實的狀態、類型、標籤、優先級、日期與父子關係；負責人留給分派 action。其餘欄位讓專案預設值處理。
5. 更新或移動時，先讀取目標 work item 和專案可用狀態，再只修改指定的非負責人欄位。批次修改、刪除或關閉多張票之前，列出精確目標與變更供確認。
6. 變更後讀回或檢查工具回應，回報實際 work item ID／連結與變更結果。建立請求結果不明時，先搜尋是否已建立，避免盲目重送產生重複票。

若透過 HTTP API 操作，先讀 [Plane v1 API 備忘](../../../references/plane-api-v1.md)。不要將 API key、session cookie 或 OAuth token 存進 skill、ticket 內容或 repository。
