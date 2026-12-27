---
name: manage-public-relations
description: Establish a public position and communicate verified facts through announcements, community replies and crisis responses. Use for launch dates, availability or customer concerns.
metadata:
  olympus-type: flow
---

# 公關與對外溝通

依溝通目的選擇。新品上市時，公告適用對象、上市日期、支援政策或回應疑慮屬於公關。已確定推廣方向、要邀請讀者試用或購買時，直接用 `hermes:draft-marketing-copy`。

系統維護預告、進度與恢復通知由 Poseidon 撰寫與修訂。針對事件的公關回應可引用已確認的狀態，不改寫維護通知。專案技術文件由 Zeus 維護。

## 階段與判斷

1. 確認受眾、關切與溝通目的。沿用已有的回饋摘要與證據。若仍需從多則留言辨識問題，用 `hermes:analyze-feedback` 整理。已有明確問題時，直接核對相關事實。
2. 將可公開的已確認事實、待核實事項與內部建議分開。缺少關鍵事實時，只草擬可證實的部分，將疑問留給主責者。需要決定推廣策略時用 `hermes:market-product`。
3. 依[情境與措辭](references/messaging.md)把已確認事實整理成對外口徑。只需口徑時即停。需要溝通計畫時安排渠道、時機和回應方式。只需草稿時沿用已定方向，直接撰寫聲明或回覆。

## 交付與驗收

交回要求的口徑、計畫或稿件。逐項對照公開依據，核實各版本的時點、影響與承諾一致，確認內部意見和個資都留在對外文字之外。

只要求稿件時到此為止。撰稿、審閱和核准文字均不自動授權發送。
