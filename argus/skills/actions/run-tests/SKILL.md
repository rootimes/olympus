---
name: run-tests
description: Run selected tests or suites, reproduce a failure, diagnose flaky tests with controlled reruns, or benchmark bounded workloads in an authorized, isolated local environment.
metadata:
  olympus-type: action
---

# 執行測試、排查偶發失敗與本機量測

依[測試證據的適用條件](../../../references/test-evidence.md)確認是否需要新的執行紀錄。只要求分析時使用既有資料。受託驗證時沿用可用結果，只補驗缺口。明確要求執行測試、重現、獨立複驗或新量測時，按要求取得新證據。執行與診斷不改檔。連接資料庫、瀏覽器或服務前，核對目標與資料都在授權的測試範圍內。

- **執行或重現**　依指定命令或從專案文件、套件清單和 CI 確認標準入口。對照原版本、輸入與操作步驟，選擇涵蓋所需條件的案例或套件。
- **偶發失敗**　讀取[偶發失敗的控制實驗](references/intermittent-failures.md)，保留首次失敗，限定重跑次數或時間，取得可重現條件或達到上限時停止。列出各條件的失敗次數、總次數及未排除的假設。若需修正測試或測試資料，交回原失敗條件與診斷結果，不在複驗中啟動另一輪修正。
- **本機效能**　量測前讀取[本機效能取樣與計算](references/benchmarking.md)。只在獲授權、已確認隔離且負載有上限的本機測試環境執行。無法確認時只整理現有數據並說明阻礙。出現異常錯誤、資源耗盡徵兆或觸及上限時立即停測，保留部分結果。

## 交付與驗收

核對目標案例是否實際執行。列出沿用紀錄的來源與本次補跑原因，附版本、環境、輸入、驗證條件、案例範圍、工作目錄、命令、退出碼與實測數據或通過、失敗、跳過數，遮蔽敏感資訊。分列未收集、跳過、受阻和重試後通過的案例。失敗時附首個有效錯誤與各次觀察。Argus 提供證據，由 Hera 判定驗收結果。
