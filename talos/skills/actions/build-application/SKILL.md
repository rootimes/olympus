---
name: build-application
description: Reproduce a local application build, verify its artifacts or fix a scoped issue in the project's local build configuration.
metadata:
  olympus-type: action
---

# 重現本機應用程式建置

先確認目標平台、程式版本和要求的產物。只要求分析或評估時不改檔。只要求建置時保留專案設定與依賴版本。執行前將本機建置與發布、部署步驟分開。

1. 確認工具鏈與依賴時讀取[本機建置輸入與依賴版本](../../../references/build-inputs.md)的「還原與建置」，依專案入口在本機還原並建置。
2. 建置成功時依同一份參考的「產物核對」檢查內容。需要驗證可重現性時，在乾淨目錄以相同輸入重建並比較。
3. 失敗時指出首個有效錯誤與發生步驟。獲委託修復時只改指定的應用程式建置設定或腳本，重跑同一命令。CI/CD、部署腳本、發布與環境變更交由 Poseidon 負責。

## 交付與驗收

回報版本、工作目錄、命令及退出碼。逐一核對指定產物的路徑、格式和必要內容。只取得成功退出碼而未找到產物時，標記缺漏。附上檢查結果與未能重現的條件，省略機密值。
