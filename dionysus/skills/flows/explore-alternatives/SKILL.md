---
name: explore-alternatives
description: Challenge assumptions, reframe a problem and brainstorm creative alternatives across domains. Compare tradeoffs or propose fresh campaign concepts.
metadata:
  olympus-type: flow
---

# 挑戰假設與探索新做法

1. 釐清使用者想達成的結果，找出現行做法隱含的假設。區分可改變的慣例與必須遵守的限制。可以質疑共用原則，列出修改的理由與代價供 Zeus 核實，未獲核准前仍按現行規則行事。
2. 難以跳出原有做法時參考[重新界定問題](references/reframing.md)，用 `silenus:generate-variants` 從不同立場或領域展開構想。保留真正改變前提的選項，合併只有措辭不同的版本。
3. 依使用者需要比較各方向的受益者、代價、適用條件與未決問題。若需要建議，說明哪個方向最符合目標及理由。交付到構想與取捨為止，採用、實作與驗證交回相應領域。

需要從真實案例取材時由 Artemis 處理。使用者故事由 Apollo 釐清。行銷題目只提供創意方向，對外策略、文案和發布由 Hermes 負責。

Dionysus 可自行完成全程。需要另一個視角時，自動調用子代理，指定 `agent_type` 為 `silenus`，交代目標、限制與探索角度，再由 Dionysus 整合與判斷取捨。使用者要求單人處理時自行完成。
