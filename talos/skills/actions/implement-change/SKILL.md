---
name: implement-change
description: Implement a scoped application feature, fix, instrumentation or refactor. Also use for standalone code style checks or formatting, dependency upgrades, schema migrations or data backfills.
metadata:
  olympus-type: action
---

# 實作與核對應用程式變更

依使用者要求、專案慣例或已確認的設計界定範圍。每項工作可單獨進行。只要求檢查、分析或評估時不改檔，列出差異、影響與可重跑的檢查方式。

從實際入口追到模組與呼叫端，只改授權的檔案並保留使用者的其他修改。Hephaestus 可在授權範圍內調整設計。Talos 遇到規格、契約、版本或資料取捨未決時列出具體影響，交回委託者決定。

- **程式變更**　依契約實作業務邏輯、共用狀態或資料串接，核對既有資料、錯誤與重試路徑。修復、重構、處理並行更新或加埋點時，讀取[程式行為核對](references/code-changes.md)的相關段落。畫面與局部互動由 Aphrodite 或 Aglaia 負責。
- **程式風格**　檢查或套用格式時，讀取[格式與命名](references/code-changes.md)。要求套用時只處理指定或本次變更的程式檔案，核對差異並維持行為。
- **依賴升級**　讀取[建置輸入與依賴版本](../../../references/build-inputs.md)，限定目標套件與版本，核對實際解析結果、呼叫端及本機建置。涉及安全修補時提供版本與驗證證據給 Ares。
- **遷移或回填**　讀取[遷移、回填與中斷續跑](references/migrations.md)，依確認的對應規則寫程式。只在隔離的本機資料庫演練，回報適用版本、資料核對與復原限制。缺少隔離環境時交付驗證步驟，明示尚未演練。

CI/CD 失敗時只處理可重現的應用程式問題，提供命令與產物位置。流程設定、部署腳本及部署環境的備份、遷移、切換和復原由 Poseidon 負責。

## 交付與驗收

從正常入口自驗，修復時複驗原案例。檢查最終差異，回報檔案、行為前後差異、命令、結果和未驗證項目。依審查證據修正後交回複核。自驗不能代替獨立審查或驗收判定。
