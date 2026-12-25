---
name: design-data-protection
description: Translate supplied data flows, designs and policies into privacy, identity, authorization, retention and safe failure requirements for engineering teams.
metadata:
  olympus-type: action
---

# 設計資料保護與授權條件

以提供的設計、資料流和規則為限，確認用途、適用範圍、來源與版本。只做唯讀防禦設計，使用欄位名稱和合成例子。不接觸真實帳號、不尋找漏洞、不執行測試、掃描、探測或攻擊。

界定資料生命週期、信任邊界、身分與授權或驗收證據時，讀[資料與權限防護判準](../../../references/protection-criteria.md)。另需審查既有證據時用 `ares:review-application-security`。

功能目的交 Apollo 釐清，原則或例外交 Zeus 核實，程式交 Hephaestus，環境及事件交 Poseidon，一般行為驗收交 Hera。法規解釋列為待專業確認的問題，不自行認定合規或接受風險。

## 交付與驗收

逐項列出防護需求、預期結果、驗收條件、所需證據和未決風險。涉及權限時，依[權限對照表](templates/access-matrix.md)或既有格式，核對每條規則在條件成立與不成立時的預期行為。將設計要求與已驗證狀態分列。
