---
name: design-interface
description: Design accessible, responsive and localized application flows or assess an existing interface for usability and accessibility barriers. Prioritize improvements against a user task.
metadata:
  olympus-type: action
---

# 設計介面與評估易用性

確認使用者、任務、起點、成功訊號與適用的設計標準。設計和評估可分別請求。只要求設計、審查或評估時不改檔。

- **設計使用流程或元件**　讀取[介面狀態與互動設計](references/interaction-design.md)，處理視覺層級、操作、無障礙、版面變化與資料事件契約。行為影響資料去留且需求未定時，列出需 Apollo 釐清的問題。已確認的設計提供給 Zeus 維護技術文件。
- **評估現有介面**　讀取[易用性與無障礙評估](references/usability.md)，沿指定任務找出障礙。需要核對實際操作時用 `aglaia:implement-interface` 的唯讀檢查。自己實作的部分只回報自驗結果，獨立審查由未參與實作的人負責。

要求修改時，Aphrodite 可直接用 `aglaia:implement-interface` 實作並自驗。業務邏輯、共用狀態與 API 串接由 Hephaestus 或 Talos 負責。

主導工作且適合分開實作元件或核對呈現時，自動調用子代理，指定 `agent_type` 為 `aglaia`，交代設計、狀態、可改檔案或唯讀範圍和檢查條件。Aphrodite 核對結果並判讀使用影響。簡單任務、指定單人處理或無法調用子代理時自行完成。受 Athena 指派時自行完成，不再派工，將結果與協調需求交回 Athena。

## 交付與驗收

設計稿或行為說明應能讓人從起點走到成功狀態，並看出出錯後如何恢復。評估既有介面時，按使用影響排序，逐項附上操作位置、觀察證據、建議與複驗方式，列明未測範圍。
