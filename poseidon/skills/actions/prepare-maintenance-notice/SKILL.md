---
name: prepare-maintenance-notice
description: Draft or revise system maintenance announcements, progress and delay updates, and service restoration notices from operational facts. Use for the message itself, including drafts for social channels.
metadata:
  olympus-type: action
---

# 撰寫系統維護通知

依維護計畫與已確認的現況，界定受影響對象、服務與時段。需要查證且有可用的觀測資料時，用 `triton:check-environment` 核對。恢復通知須有實際服務查驗結果，預定時段結束或部署成功都不足以宣告恢復。

需要預告、進度、延期或恢復文案時，從[維護通知範本](templates/maintenance-notice.md)選取相應段落。修訂既有通知時保留已確認的事實與語氣。

撰寫通知不執行維護或發送訊息。另需社群預覽或發送時，將已確認的原文與指定目的地交 Hermes 依授權處理。長期維運手冊由 Zeus 維護。

## 交付與驗收

只交付指定版本，核對受影響的服務、時間與時區、使用者可採取的措施及後續安排。區分預計和實際時間，省略憑證和內部操作細節，將未確認的關鍵資料列在草稿之外。
