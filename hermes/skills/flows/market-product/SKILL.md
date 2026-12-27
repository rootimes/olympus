---
name: market-product
description: Decide audience and positioning, plan campaign channels, goals and metrics, or assess marketing performance. Use when a marketing decision or evaluation is requested.
metadata:
  olympus-type: flow
---

# 產品與品牌行銷

## 階段與判斷

先確認要求的成果，沿用已有的定位或計畫。以新品上市為例，決定向誰推廣、在哪些渠道推廣與如何評估試用率，屬於活動企劃。只需依既定方向寫試用邀請時，直接用 `hermes:draft-marketing-copy`。只要成效分析時，從現有活動的目標和指標開始，直接進入第 3 步。

1. 受眾或價值主張未定時，依[市場定位](../../../references/positioning.md)核對產品證據和使用情境。標出需要驗證的假設，只需定位時到此為止。
2. 依定位選擇要促成的行動，按[活動企劃](references/campaign.md)規劃訊息、渠道、時程、資源及衡量方式。若缺乏受眾證據，先安排驗證假設的方法。只需企劃時交付計畫，另需文案才用 `hermes:draft-marketing-copy`。
3. 評估活動時，依[成效判讀](../../../references/results.md)比對原訂目標、觀察期間及實際數據。口徑不一致時分列結果，避免直接排名。資料不足時指出缺口與可補測的變因。

## 交付與驗收

按委託範圍交付定位、企劃或成效分析。確認定位有佐證、渠道與受眾相符、指標能衡量目標行動。報告成效時附上可回算的數據、差距與可信度，說明下一輪實驗要驗證什麼。

企劃中的渠道和時程只代表推廣建議。另需安排各帳號的發布版本與分工時才用 `hermes:plan-publication`。定稿不授權發送。維護及恢復通知交回 Poseidon。
