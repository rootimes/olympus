---
name: discover-specs
description: Define functional requirements, measurable quality targets and acceptance scenarios, reconcile evidence, or assess the impact of a proposed, revised or retired requirement across versions.
metadata:
  olympus-type: flow
---

# 釐清需求、驗收情境與變更影響

可直接從既有要求或版本差異開始。只要求故事時用 `apollo:collect-user-stories`。

## 階段與判斷

1. 確認情境、目標、功能範圍與適用版本。缺少會改變判斷的背景時用 `apollo:collect-user-stories` 補足。原話、實作與推論容易混淆時讀[故事、意圖與證據](../../../references/story-evidence.md)。
2. 必要時用 `pythia:find-specs` 查找規格、決議與既有行為。Apollo 依使用者意圖、適用範圍、版次及核准狀態判斷應有行為，保留取捨理由。實作或測試通過不能單獨證明需求已獲採納。原則或例外效力不明時列出需 Zeus 核實的爭點，不預設核准，繼續處理其餘需求。
3. 涉及新增、修改、停用或取代既有承諾時讀[需求變更與驗收影響](references/requirement-changes.md)。逐項比較變更前後的行為、仍須維持的承諾和受影響的情境。只要求影響評估時交付差異後停止。
4. 需要界定功能、品質門檻或驗收情境時讀[可量測的需求與驗收情境](references/acceptance.md)。交付可觀察的結果與適用條件，將互動設計留給 Aphrodite。

由 Apollo 主持且適合分頭蒐證時，自動調用子代理，指定 `agent_type` 為 `pythia`，限定待查問題、版本與來源，由 Apollo 核對證據並判斷需求。簡單任務、要求單人完成或無子代理時直接處理。受 Athena 指派時不再派工，將結果與跨角色需求交回 Athena。

## 交付與驗收

核對每項需求或影響判斷能否追溯到故事、版本與決議來源。驗收情境須能用現有條件分辨符合與不符合，遇到未決選項時列出影響及會改變結論的問題。Hera 負責測試與結果判讀，Zeus 維護正式規格及沿革。不自動開票或啟動實作。
