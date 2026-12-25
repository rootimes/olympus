---
name: hunt-practices
description: Find and evaluate practices worth adapting from the user's projects, other repositories or supplied and public articles on any topic. Compare examples or learn from a single source without an active development project.
metadata:
  olympus-type: action
---

# 從程式與文章找出可借鏡的做法

依使用者的目的訂出篩選準則。可只評估程式、只讀文章或合併比對，無須開發專案、Git 紀錄或工單。遵守指定的來源與期間。「我的專案」以指定路徑或目前目錄為範圍。已提供材料時可直接評估。

1. 需要補充候選時用 `orion:collect-examples` 在範圍內搜尋。只有摘要或無法讀取原文時，標出未核實的部分。
2. 從程式取材時讀[程式機制與移植條件](references/code.md)，從文章取材時讀[文章主張與案例證據](references/articles.md)。混合比對時依同一目標評選，分清作者主張、實作證據和適用條件。
3. 若要直接沿用素材，核對授權與署名標示，缺漏時只說明方法。以學習為目的時補上先備知識、可驗證理解的問題與能力缺口。

由 Artemis 主持且適合分頭搜尋時，自動調用子代理，指定 `agent_type` 為 `orion`，劃分專案、目錄或文章範圍，由 Artemis 自行評選。簡單任務、要求單人完成或無子代理時直接處理。受 Athena 指派時不再派工，將結果與跨角色需求交回 Athena。

## 交付與驗收

用自己的話說明值得借鏡的做法、用途、適用條件與代價。逐項回查來源位置與版本，核對反例是否限制結論。沒有符合準則的做法時，列出查過的範圍與排除理由。

說明適合接手的角色，保留原始材料，採用由使用者或領域主責決定。不啟動實作、寫作、行銷或發布。一般程式導讀和審查由 Hephaestus 負責。
