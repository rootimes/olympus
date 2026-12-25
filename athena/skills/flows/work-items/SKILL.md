---
name: work-items
description: Find, read or create Plane work items and update their non-assignee fields when the user names Plane or provides a Plane project or work-item URL. Invoke create-dev-ticket for development-ticket content and assign-task for assignees.
metadata:
  olympus-type: flow
---

# Plane work item 工作流程

以使用者提供的網址或目前明確的看板脈絡定位 Plane instance、workspace 與 project。可從網址的 `/{workspace_slug}/projects/{project_id}/` 辨識專案。當使用者指「這個看板」且沒有足夠脈絡時，請對方提供看板連結或專案名稱。

若透過 HTTP API 操作，先讀 [Plane v1 API 備忘](../../../references/plane-api-v1.md)。不要將 API key、session cookie 或 OAuth token 存進 skill、ticket 內容或 repository。

## 階段與判斷

1. 使用已授權的 Plane 工具、登入中的網頁介面或已配置認證的 API。沒有可用認證時，回報能確認的範圍，若要開票可先交付草稿，不聲稱已變更看板。
2. 查閱既有 work items 或搜尋相近標題，避免把既有票當成新需求重建。只要求查詢時，讀取指定範圍後結束。
3. 建立開發工單時用 [create-dev-ticket](../../actions/create-dev-ticket/SKILL.md) 依範本整理「標題、描述、驗收條件、待確認事項」四欄。已有完整內容時也要檢查，保留原意，不憑空補規格。非開發工作項目沿用使用者的需求。
4. 建立 work item 時，將「標題」映射到 Plane 名稱；將「描述」寫入正文，並在正文附上「驗收條件」清單與非空的「待確認事項」。不要假定 Plane 有同名的自訂欄位，也不要將交接欄位名稱原樣重複貼入正文。只設定使用者指定或已從專案查實的狀態、類型、標籤、優先級、日期與父子關係；負責人留給分派 action。其餘欄位讓專案預設值處理。
5. 更新或移動時，先讀取目標 work item 和專案可用狀態，再只修改指定的非負責人欄位。批次修改、刪除或關閉多張票之前，列出精確目標與變更供確認。
6. 同時要求開票與分派時，核對新工單的 ID 和內容後才用 [assign-task](../../actions/assign-task/SKILL.md) 分派。新增或更換既有工單的負責人可直接使用該 action。

## 交付與驗收

查詢時回報範圍、結果和來源。變更後逐項讀回或檢查工具回應，回報工單 ID 或連結、實際變更及分派結果。建立請求結果不明時，先搜尋是否已建立，避免盲目重送產生重複票。
