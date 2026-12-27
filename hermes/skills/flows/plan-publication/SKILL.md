---
name: plan-publication
description: Plan social publication or coordinate multiple platforms, destinations or versions. Reconcile authorization and delivery reports against the plan. Route one confirmed post for a single target directly to Iris.
metadata:
  olympus-type: flow
---

# 規劃社群貼文發布與核對送達結果

使用者要求發布計畫、跨平台、跨目的地或多版本協調時，由 Hermes 統籌。只需在單一平台預覽一篇定稿或依授權送到一個目的地，直接用 `iris:publish-post`，無須另建計畫。網站部署與上線查證由 Poseidon 負責，網站部署與貼文發送各自需要使用者明確授權。

稿件尚待修訂時交回原作者。系統維護預告、進度更新與服務恢復通知只能沿用 Poseidon 的定稿，需要修改時交回 Poseidon。

## 階段與判斷

1. 依文案版本和目的地列出平台、帳號或頻道、素材、時機、使用者授權範圍及負責人。合併重複項目，區分候選版本與實際要發的版本。若同一目的地有互斥版本，先列為待確認。只要求規劃時交付清單即停。
2. 比對已有的預覽、授權及送達紀錄。稿件、素材、平台、目的地與設定一致時沿用既有預覽。缺少預覽或其中一項變更時，僅對相關項目使用 `iris:publish-post` 補做預覽。只要求預覽時交回結果即停。
3. 僅將使用者明確授權的版本、素材和目的地交給指定發送者，由其使用同一個 `iris:publish-post` 執行發送與查驗。版本、素材或目的地改變時，須重新核對授權範圍。清單內已送達、正在執行或送達不明的項目均不得再派發。

每篇貼文在同一目的地只指定一位發送者。指定單人、簡單任務或無法使用子代理時，Hermes 直接使用該 Action。分工有助於完成工作時，自動調用子代理，指定 `agent_type` 為 `iris`，交付對應清單、既有預覽與授權範圍。代理選擇留在內部，Hermes 彙整受派者的結果，不再代發。

## 交付與驗收

逐項比對清單與發送者的回報，列出已送達的貼文 ID、失敗原因、結果不明及尚未執行的項目。只規劃或預覽時標明未發送及待確認事項。結果不明時由原發送者查驗，保留待查狀態，避免把部分成功當成整批完成或整批重試。
