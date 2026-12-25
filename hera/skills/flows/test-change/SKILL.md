---
name: test-change
description: Explore an untested workflow, verify a software change or assess functional and performance evidence against acceptance criteria. Report reproducible findings, coverage gaps and remaining risks.
metadata:
  olympus-type: flow
---

# 探索行為與驗證軟體變更

先確認任務範圍、版本與可用環境。只要求探索、分析或評估時不改檔。單獨規劃用 `hera:plan-tests`，只補測試用 `argus:write-tests`，只執行、重現或量測用 `argus:run-tests`，各自完成後即可回報。

## 階段與判斷

已有明確驗收條件與對應證據時，直接判讀。行為或風險尚不明確時，先探索指定範圍，再決定哪些情境需要驗證。

### 探索未涵蓋的行為

可單獨探索指定情境，不需要先有程式變更。讀取[探索範圍與重現方法](references/exploratory-testing.md)，選定風險、可觀察結果與停止點。只在獲准的測試環境使用可還原的資料。無法隔離外部發送、扣款或資料遺失等影響時，停在動作前並標明未驗證部分。

達到指定範圍或時間上限即停止。只要求探索時列出建議的回歸情境後結束。

### 驗證變更或判讀證據

1. 將驗收條件對應到同一基準的既有證據。需要補足案例設計時用 `hera:plan-tests`。預期結果仍有歧義時，保留實際觀察，交 Apollo 釐清。
2. 需要執行或隔離偶發失敗時用 `argus:run-tests`，保留首次失敗。只有獲授權補測時才用 `argus:write-tests` 修改測試與測試資料，執行新案例和相關套件。對照斷言和未執行分支找出缺口，覆蓋率本身無法證明行為正確。
3. 判讀效能時讀取[效能測試的設計與判讀](../../../references/performance-evidence.md)，沿用可比較的證據。需要新數據時用 `argus:run-tests` 在獲授權的隔離本機環境限量取樣。

## 執行分工

Hera 可親自執行。主導工作且適合分開重現、補測或量測時，自動調用子代理，指定 `agent_type` 為 `argus`，交代案例、輸入、預期、環境、執行上限和可改檔案或唯讀範圍。Hera 收回證據後自行判定。簡單任務、指定單人處理或無法調用子代理時自行完成。受 Athena 指派時自行完成，不再派工，將結果與協調需求交回 Athena。

## 交付與驗收

探索時列出已走過與未涵蓋的路徑，區分可重現缺陷、偶發現象和需求疑義。驗證變更時，依條件逐項列出通過、失敗、跳過、受阻或尚未測試的結果，附實際命令、補寫案例與剩餘風險。

缺陷附版本、輸入、最短重現步驟、預期依據與實際結果，交回委託者安排修正。修正後依新基準複核受影響的項目。
