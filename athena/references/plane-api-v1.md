# Plane API v1 備忘

以 `PLANE_BASE_URL` 或既有 Plane 連線設定取得服務的基底網址。從目標專案的連結或已確認的專案資訊取得 workspace slug 與 project ID。實際操作前確認目標服務支援的 API 版本與認證方式。

| 操作 | HTTP | 路徑 |
| --- | --- | --- |
| 列出專案 work items | GET | `/api/v1/workspaces/{workspace_slug}/projects/{project_id}/work-items/` |
| 搜尋 workspace work items | GET | `/api/v1/workspaces/{workspace_slug}/work-items/search/?search={query}&project_id={project_id}` |
| 讀取 work item | GET | `/api/v1/workspaces/{workspace_slug}/projects/{project_id}/work-items/{resource_id}/` |
| 建立 work item | POST | `/api/v1/workspaces/{workspace_slug}/projects/{project_id}/work-items/` |
| 更新 work item | PATCH | `/api/v1/workspaces/{workspace_slug}/projects/{project_id}/work-items/{resource_id}/` |
| 列出專案成員 | GET | `/api/v1/workspaces/{workspace_slug}/projects/{project_id}/project-members/` |

Plane 官方文件：[API 與認證](https://developers.plane.so/api-reference/introduction)、[列出](https://developers.plane.so/api-reference/issue/list-issues)、[搜尋](https://developers.plane.so/api-reference/issue/search-issues)、[讀取](https://developers.plane.so/api-reference/issue/get-issue-detail)、[建立](https://developers.plane.so/api-reference/issue/add-issue)、[更新](https://developers.plane.so/api-reference/issue/update-issue-detail)、[專案成員](https://developers.plane.so/api-reference/members/get-project-members)。

API key 放在 `X-API-Key` header；OAuth access token 放在 `Authorization: Bearer` header。從安全的既有憑證來源取得，不要寫入檔案或輸出。建立時 `name` 必填；內容可使用目前實例支援的 `description` 或 `description_html`，先確認格式與呈現。若未指定 state、priority 或 assignee，不自行補值。列表有分頁，查看完整結果時要跟進 `next_cursor`。

分派時，先用專案成員 API 確認目標使用者，再讀取 work item 的現有 `assignees`。v1 更新 API 接受 `assignees` ID 陣列；送出前按新增或改派意圖組成完整目標列表，不要猜 ID 或無意移除既有人員。PATCH 後重新讀取驗證。
