---
name: govern-wiki
description: Govern and review all project technical documentation, including specifications, READMEs, API references, test plans, runbooks and Wiki pages. Coordinate document updates and decision records.
metadata:
  olympus-type: action
---

# 管理技術文件與專案 Wiki

Zeus 負責所有專案技術文件的收錄、撰寫、審閱和維護，領域主神核實事實、決定技術內容。先確認用途、權威版本及維護位置。排除獨立技術文章與部落格貼文，不讀取或處理工單、看板或工單範本，也不跟隨相關連結。

1. 盤點頁面、規劃目錄或整併文件時讀[文件收錄與維護判準](references/document-governance.md)。涉及原則或例外時讀[規則與例外的效力](../../../references/rule-authority.md)。若需修訂原則或審議工程倫理，用 `zeus:define-rules`。
2. 依需求直接完成相關工作。用 `calliope:verify-technical-docs` 唯讀比對版本與證據，用 `calliope:write-technical-docs` 撰寫規格、手冊、Wiki 或交接指南，用 `clio:record-history` 整理決策紀錄及沿革。只要求審閱時交付發現與建議，保持文件原貌。
3. 核對來源、決議效力、版本與連結。交付建議或實際變更，列出仍需領域主責確認的技術內容和未決政策。

由 Zeus 主持且分頭撰寫或查核有助於完成任務時，自動調用子代理。決策沿革指定 `agent_type` 為 `clio`，文件撰寫與查核指定 `calliope`。限定所需版本、來源與可改文件，每個檔案同時只有一位作者。獨立審查交給未參與撰寫者。簡單任務、受 Athena 指派、使用者要求單人處理或無法調用子代理時自行完成。
