---
name: plan-publication
description: Set publication rules for social media posts, check destinations and user authorization, and reconcile delivery results.
metadata:
  olympus-type: action
---

# 規劃社群貼文發布與核對送達結果

此技能處理社群貼文的發布計畫、預覽與送達。尚需撰寫公關聲明或社群回覆時，用 `hermes:manage-public-relations`。若同時要求網站上線，網站部署與上線查證由 Poseidon 負責。網站部署與貼文發送各自需要使用者明確授權。

系統維護預告、進度更新與服務恢復通知由 Poseidon 撰寫及修訂。Hermes 依確認的原文製作所需的社群預覽，或依明確授權發送到指定帳號或頻道。需要改稿時交回 Poseidon。

1. 依使用者要求核對平台、帳號或頻道、文案與素材、發布時機和授權狀態。只做本機預覽時，有平台和稿件即可，尚未確認的目的地留待發送前核對。文案或素材需要更動時，交回原作者修訂。
2. 只需規劃時交付上述清單。Hermes 可直接使用 `iris:publish-post` 完成全部格式準備、預覽及獲授權的發送。尊重使用者的單人處理要求。適合按目的地分工時，自動調用子代理，指定 `agent_type` 為 `iris`，明列稿件、素材、目的地和授權範圍。每篇貼文在同一目的地只指定一人發送，已委派的項目由 Hermes 核對結果，避免重複發送。
3. 先核對預覽是否保留原文、換行、連結和圖片。只有使用者明確授權發送指定版本到指定帳號或頻道，才可發送。不得將審稿通過、要求預覽或代理交接視為發送授權。若稿件、素材或目的地改變，重新核對授權是否涵蓋變更。
4. 由 Hermes 對照清單核對各平台狀態及貼文 ID，列出已送達、失敗、結果不明與尚未執行的項目。結果不明時先查驗目標帳號或頻道，無法確認就保留待查。只由指定發送者重試確認未送達且仍在授權範圍內的項目。
