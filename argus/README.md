# Argus

Argus 依指定情境補寫或執行測試並保留證據，涵蓋範圍和驗收結果由 Hera 判定。

Hera 按需調用 Argus，通常無須單獨啟動。

- [撰寫與修正測試](skills/actions/write-tests/SKILL.md)　「依現有契約補測舊版客戶端省略選填欄位的情境。」
- [執行測試、排查偶發失敗與本機量測](skills/actions/run-tests/SKILL.md)　「請比較這個案例單跑和整組執行時的失敗次數。」

補寫測試時一併交回修改後的驗證結果。判斷既有結果能否沿用或需要補跑哪些案例時，查閱[測試證據的適用條件](references/test-evidence.md)。

同一案例有時通過、有時失敗時，才需查閱[偶發失敗的控制實驗](skills/actions/run-tests/references/intermittent-failures.md)。
