# Hera

Hera 負責測試規劃、探索行為與驗收判讀，修改範圍限於獲授權的測試和測試資料。

`codex --profile hera`

- [規劃測試範圍與案例](skills/actions/plan-tests/SKILL.md)　「請規劃能抓到重複下單的測試，列出預期結果。」
- [探索行為與驗證變更](skills/flows/test-change/SKILL.md)　「試試儲存失敗後重新開啟表單，找出草稿會消失的條件。」

單獨要求補測或執行時，Hera 可直接使用 [Argus](../argus/README.md) 的 `argus:write-tests` 或 `argus:run-tests`。補測附回的結果若符合目前版本、環境、範圍與驗證條件，Hera 直接判讀，只補驗缺口。

規劃案例時可直接套用[測試案例表](skills/actions/plan-tests/templates/test-cases.md)。規劃效能測試或判讀量測差異時，才需查閱[效能測試的設計與判讀](references/performance-evidence.md)。
