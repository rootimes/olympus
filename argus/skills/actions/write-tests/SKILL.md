---
name: write-tests
description: Write or repair unit, integration, contract or end-to-end tests and fixtures. Return verification evidence for the updated cases and affected suites.
metadata:
  olympus-type: action
---

# 撰寫與修正測試

依使用者要求、現有規格或提供的測試計畫確認預期行為。只修改授權的測試與測試資料。只要求分析或評估時不改檔。預期結果有歧義時標明待確認的部分，不自行改寫驗收條件或產品程式。

撰寫案例、建立測試資料或修正隔離問題時，讀取[測試資料、替身與斷言](references/test-cases.md)，沿用現有測試工具和斷言風格。修正偶發失敗時依查證結果處理隔離或等待條件，避免放寬斷言、跳過案例或增加重試來消除失敗。

## 交付與驗收

依[測試證據的適用條件](../../../references/test-evidence.md)核對修改後的目標案例與受影響套件。須執行時只用 `argus:run-tests` 補足缺口，已有完整套件結果涵蓋新案例時不再單跑。修正偶發失敗時按原失敗條件複驗。若使用者限制只改檔或缺少可用環境，標明未驗證的部分。修正前的失敗可用於回歸比對，不能證明修改後的測試通過。

交付新增或修正的測試、必要資料及對應的驗證紀錄，指出哪個斷言能揭露行為偏差。若能在不改動目前工作目錄的情況下驗證修正前後差異，保留兩次結果。發現產品缺陷時保留失敗證據，交回委託者。
