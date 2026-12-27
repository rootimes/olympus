---
name: govern-wiki
description: Inventory technical documents and Wiki pages, identify authoritative versions from confirmed decisions and coordinate cross-page updates and navigation.
metadata:
  olympus-type: flow
---

# 盤點文件、判斷權威版本與協調跨頁維護

需要判斷哪些文件應收錄、哪一版適用或多頁如何同步時，使用此流程。指定文件或 Wiki 頁面的撰寫與修訂直接用 `calliope:write-technical-docs`，對照指定版本的唯讀查核直接用 `calliope:verify-technical-docs`，會議紀錄與決策沿革直接用 `clio:record-history`。單項成果完成即停。

領域主神核實事實、決定技術內容。排除獨立技術文章與部落格貼文，不讀取或處理工單、看板或工單範本，也不跟隨相關連結。

## 階段與判斷

1. **界定適用範圍。** 依[文件收錄與維護判準](references/document-governance.md)盤點讀者、用途、目標版本、候選頁面與引用關係。涉及原則或例外時依[規則與例外的效力](../../../references/rule-authority.md)確認決議。需核實或修訂原則、審議工程倫理時沿用 `zeus:define-rules` 的有效結論，缺少時才補查。
2. **決定收錄與版本。** 沿用同一文件內容、目標版本與範圍的查核結果，僅對缺口用 `calliope:verify-technical-docs` 補查。區分現行說明與歷史版本，逐頁提出保留、補充或整併的依據。權威來源不明時保留差異，交由領域主責或決策者確認。只要求盤點、判斷或建議時在此停止，保持文件原貌。
3. **同步已確認的內容。** 只在要求更新時，用 `calliope:write-technical-docs` 修訂指定頁面與必要導覽。另需紀錄新舊決議及理由時用 `clio:record-history`，已有適用紀錄就直接引用。保留未決事項，不把提案寫成現行規則。

由 Zeus 主持且分頭撰寫或查核有助於完成任務時，自動調用子代理。決策沿革指定 `agent_type` 為 `clio`，文件撰寫與查核指定 `calliope`。限定所需版本、來源與可改文件，每個檔案同時只有一位作者。獨立審查交給未參與撰寫者。簡單任務、受 Athena 指派、使用者要求單人處理或無法調用子代理時自行完成。

## 交付與驗收

交付適用版本、頁面清單、收錄依據及實際變更。採用各頁查核結果，另核對跨頁一致性、導覽連結與新舊版本的區隔。作者自驗不能代替獨立審查。列出仍需領域主責確認的技術內容和未決政策。
