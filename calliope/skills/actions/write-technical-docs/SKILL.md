---
name: write-technical-docs
description: Draft or update project technical documentation from confirmed sources, including specifications, READMEs, architecture and API guides, test plans, runbooks, Wiki pages, onboarding tutorials and handover guides.
metadata:
  olympus-type: action
---

# 撰寫專案技術文件與 Wiki

確認讀者要完成的事、適用版本和已確認的來源。沿用既有位置、語言、格式及導覽。Wiki 若是唯一的正式文件就在原頁維護。只要求單一文件、教學或交接指南時直接完成該項。

- 撰寫規格、README、架構與 API 文件、測試計畫或維運手冊時讀[各類文件的內容與依據](references/document-types.md)。需求與驗收規格缺少既有格式時可套用[規格草稿範本](templates/spec-draft.md)。
- 編寫 Wiki、入門教學或交接指南時讀[知識移轉與操作教學](references/wiki.md)。可直接使用既有的有效決議與確認過的資料，連回原始規格。
- 需要核對版本、指令、範例或連結時讀[版本與證據比對方式](../../../references/version-evidence.md)。資料有落差時用 `calliope:verify-technical-docs` 核對，列出需由領域主責確認的事實。收錄或原則爭議交由 Zeus 判斷。

## 交付與驗收

草稿直接回覆。要求更新時只修改指定文件與必要導覽，核對差異、步驟、範例和連結。確認讀者能辨識適用版本、完成目標和判斷預期結果，指出尚未實測的操作。保留原則、歷史紀錄、程式、測試與部署設定原貌。不自行改變規格、工程決策或驗收標準，不開啟工單或對外發布。
