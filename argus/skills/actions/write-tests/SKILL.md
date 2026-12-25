---
name: write-tests
description: Write or repair unit, integration, contract or end-to-end tests and fixtures for a specified behavior, regression or isolated test failure.
metadata:
  olympus-type: action
---

# 撰寫與修正測試

依使用者要求、現有規格或提供的測試計畫確認預期行為。只修改授權的測試與測試資料。只要求分析或評估時不改檔。預期結果有歧義時標明待確認的部分，不自行改寫驗收條件或產品程式。

撰寫案例、建立測試資料或修正隔離問題時，讀取[測試資料、替身與斷言](references/test-cases.md)，沿用現有測試工具和斷言風格。修正偶發失敗時依查證結果處理隔離或等待條件，避免放寬斷言、跳過案例或增加重試來消除失敗。

## 交付與驗收

交付新增或修正的測試與必要資料，指出哪個斷言能揭露目標行為的偏差。用 `argus:run-tests` 執行目標案例與受影響的套件。回歸測試若能在不改動目前工作目錄的情況下驗證修正前後差異，保留兩次結果。回報檔案、命令、實際結果和未驗證部分。發現產品缺陷時保留失敗證據，交回委託者。
