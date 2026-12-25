---
name: check-controls
description: Compare specified defensive controls with supplied configurations, reports or existing local test evidence. Report matches, discrepancies, risk indicators and gaps without running tests or scans.
metadata:
  olympus-type: action
---

# 比對防護清單與既有證據

依指定清單或適用原則明列的控制項，確認環境與版本。只讀取範圍內提供的設定、報告或本機既有測試結果。核對權限、供應鏈或證據適用性時，讀[證據比對與缺口判讀](references/evidence-matching.md)。

不修改環境、不尋找漏洞、不補跑測試、不執行掃描、探測或攻擊。

## 交付與驗收

逐項列出預期結果、觀察結果、證據位置及「相符／不符／證據不足」。標明風險徵兆與缺少的資料，隱去憑證和敏感值。缺少判準或證據時交回委託者，不自行訂定標準、判定風險等級或核准防護。風險判讀由 Ares 負責。
