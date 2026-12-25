---
name: measure-delivery
description: Calculate cycle time, wait time, throughput, rework or effort ranges from supplied engineering records with explicit units, exclusions and sample size.
metadata:
  olympus-type: action
---

# 核算交付數據

1. 只讀取提供的紀錄。確認工作單位、時間窗、時區、起訖事件和狀態定義。缺少定義時只交付可核對的計數與缺口。
2. 依[指標定義與 CSV 範例](references/metrics.md)去重、分組並選擇公式。單一起訖時間的同類工作可用[本機計算工具](scripts/delivery_metrics.py)計算週期與等待時間。

## 交付與驗收

交付數值與計算依據，列出來源、樣本數、觀察窗、單位、排除原因與可能偏差。抽查個別樣本能否依相同起訖事件重算。隱去個資，不排名個人、不存取看板或決定工期與交付。
