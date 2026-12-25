---
name: olympus-herdr-tab
description: Hestia manages repository .olympus/herdr.toml scenarios and previews, creates, renames, or orders Olympus role tabs in Herdr. Layout requests never start agents.
metadata:
  olympus-type: action
---

# 管理專案情境與 Herdr 分頁

僅由 Hestia 操作。收到使用者請求時，先區分設定、預覽、查詢與套用。分頁只標示角色，不授權執行工作。

1. 依[情境設定與分頁操作](references/tabs.md)定位目標 repo。直接查詢、改名、排序或已提供分頁清單時，不需要設定檔。按情境規劃時才用[分頁規劃工具](../../../scripts/herdr_tabs.py)讀取 `.olympus/herdr.toml`，優先使用指定情境，否則按請求與情境說明比對。修改設定只更新指定項目，驗證後停止。預覽只交付合併後的清單，不建立工作區。
2. 實際查詢或套用時先讀即時快照。按 repo 路徑與 ID 確認 workspace、tab、pane 和順序。查詢到此停止。只有確定要準備環境且缺少符合的 workspace 時才以目標目錄建立，重新讀回預設 tab 與 pane。
3. 依目標工作區的既有名稱比對。重用符合的分頁，依情境順序只補缺少的項目。已有分頁改名、移動或跨工作區同步只在範圍明確時進行。只改名就保留原位置。重名、目標不明或回應不確定時先查證 ID，無法唯一辨識時停止相關操作。

不關閉多出的分頁，不依設定派工。只有另有具體的工作階段請求時才進入[工作階段管理](../../flows/herdr-multi-agent/SKILL.md)。

## 交付與驗收

設定或預覽時核對情境、分頁順序與去重結果，標明尚未套用。查詢時附即時狀態。套用後回讀最新快照，回報實際 workspace、重用、新增、改名、移動和未完成項目。核對既有 ID、pane 和無關工作的相對順序均保留，相同配置再次套用時不重複建立。
