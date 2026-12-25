---
name: plan-publication
description: Coordinate social publication from a destination plan through preview, explicit authorization and delivery verification. Stop at the requested stage.
metadata:
  olympus-type: flow
---

# 規劃社群貼文發布與核對送達結果

此技能處理社群貼文的發布計畫、預覽與送達。尚需撰寫公關聲明或社群回覆時，用 `hermes:manage-public-relations`。若同時要求網站上線，網站部署與上線查證由 Poseidon 負責。網站部署與貼文發送各自需要使用者明確授權。

系統維護預告、進度更新與服務恢復通知由 Poseidon 撰寫及修訂。Hermes 依確認的原文製作所需的社群預覽，或依明確授權發送到指定帳號或頻道。需要改稿時交回 Poseidon。

## 階段與判斷

1. 依使用者要求列出平台、帳號或頻道、文案版本、素材、發布時機和授權狀態。只需規劃時交付清單即停。只做本機預覽時，有平台和稿件即可，尚未確認的目的地留待發送前核對。
2. 依清單使用 `iris:publish-post` 製作本機預覽，核對原文、換行、連結和圖片。文案或素材需更動時交回原作者修訂。只需預覽時到此為止。
3. 逐一確認使用者明確授權發送預覽中的版本和素材到指定帳號或頻道，且實際設定符合該目的地，才由指定發送者執行。審稿通過、要求預覽或代理交接均不構成發送授權。若稿件、素材或目的地改變，重做預覽並核對授權是否涵蓋變更。

Hermes 可直接使用 `iris:publish-post` 完成工作。尊重使用者的單人處理要求。適合按目的地分工時，自動調用子代理，指定 `agent_type` 為 `iris`，明列稿件、素材、目的地和授權範圍。每篇貼文在同一目的地只指定一人發送，已委派的項目由 Hermes 核對結果，避免重複發送。

## 交付與驗收

規劃或預覽時交回清單或預覽，標明尚待確認的設定和未發送狀態。若已執行發送，由 Hermes 逐項比對清單，列出已送達的貼文 ID、失敗原因、結果不明及尚未執行的項目。結果不明時先查驗目標帳號或頻道，無法確認就保留待查。只由指定發送者重試確認未送達且仍在授權範圍內的項目。
