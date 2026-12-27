# 功能開發的依賴範例

「修正匯出錯誤、補測、更新 API 文件並做獨立審查」可有下列依賴。只要求其中一項時，取用必要證據即可。

| 步驟 | 前置證據 | 選用技能和輸出 |
| --- | --- | --- |
| A 定位 | 失敗案例與程式版本 | `hephaestus:analyze-source-code` 說明觸發條件和偏差 |
| B 修正 | A 與已確認的預期行為 | `talos:implement-change` 產出程式差異 |
| C 補測 | 同一案例與預期行為 | `argus:write-tests` 產出回歸測試與結果，與 B 寫入範圍分開時可並行 |
| D 驗證 | B、C 已整合的同一版本 | `hera:test-change` 採用適用於整合版本的既有結果，只補查缺口並判讀是否達標 |
| E 審查 | 同一版本、需求和完整差異 | 新的 Hephaestus 工作階段用 `hephaestus:review-change` 只讀審查，可與 D 並行 |
| F 文件 | 確認後的 API 行為、版本和文件來源 | Zeus 在隔離的上下文中以 `calliope:write-technical-docs` 修訂指定 API 文件。需要整併多份手冊時才用 `zeus:govern-wiki` |

若 B 改變了 API 行為，D、E 和 F 要重新核對。可在不同 session 使用相同 profile。執行技能可由主神直接使用，例如 Hephaestus 可使用 `talos:implement-change`，無須額外安裝 Talos 的獨立入口。
