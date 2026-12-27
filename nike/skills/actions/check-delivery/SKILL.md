---
name: check-delivery
description: Check progress against an existing delivery plan or acceptance checklist using available evidence. Report outstanding work, blockers and missing proof.
metadata:
  olympus-type: action
---

# 核對交付進度

以交付清單、里程碑或已確認的驗收條件為準。讀取委託者提供的進度、變更與驗證紀錄，核對目標版本、查核時間和涵蓋範圍。沿用同一版本、範圍和驗收條件下仍有效的核對結果，只補查新增、缺漏或失效的項目。僅查進度時不重跑測試。沒有基準時列出能確認的事實及缺少的條件，避免推估完成百分比。

## 交付與驗收

交付附有版本、查核時間、範圍及驗收依據的進度清單。逐項列出有證據支持的成果、尚缺的交付物、阻礙或無法核對的項目，附來源與下一個可確認的步驟。例如測試通過但仍缺獨立審查時，保留兩項各自的狀態。舊版本的測試結果無法證明新版本已通過。

只回報目前差距，不改工單、不排優先順序、不派工或宣布結案。歷史沿革由 Clio 記錄，是否交付由 Athena 依授權判斷。
