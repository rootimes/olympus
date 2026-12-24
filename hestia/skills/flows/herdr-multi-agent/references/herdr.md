# Herdr 命令與狀態判讀

命令或參數不明時，查閱[官方操作文件](https://herdr.dev/docs/agent-automation/)與本機說明。

## 查詢與重用

```sh
rtk proxy herdr api snapshot
```

從主機讀取快照。若環境直接提供 `herdr`，可確認 `herdr --help` 後使用對應的原生命令。先確認 CLI 與 server 是否可用，缺少 `HERDR_ENV` 本身不足以判定無法連線。避免在回報中貼出可能含有機密的完整快照或畫面。

| 層級 | 重用前核對 | 無法重用時 |
| --- | --- | --- |
| workspace | 以目標目錄、專案與即時 workspace ID 確認，重名時按路徑和 ID 區分 | 只有執行需要且目標明確才建立，回讀初始 tab 和 pane |
| tab | 確認所屬 workspace、tab ID 與工作用途 | 用 [Olympus tab 管理](../../../actions/olympus-herdr-tab/SKILL.md)補齊或整理 |
| pane | 確認 tab、pane ID、工作目錄、分支及目前程序 | 可用空閒 shell 啟動，或在已確認的 tab 另開 pane。不得打斷其他程序 |
| agent | 核對 profile、工作版本及是否為使用者指定的 session | 需要新上下文時另開乾淨 session。不可在原作者的 session 做獨立審查 |

只查詢時不執行任何寫入命令。環境尚未準備好時依分頁管理流程處理，讀取每個回應的實際 ID，確認仍在目標 workspace 和 tab。

先確認要拆分的 `target_pane` 位於指定角色的分頁。可用現有 pane 時略過這一步。

```bash
split=$(herdr pane split "$target_pane" --direction right --no-focus)
new_pane=$(printf '%s\n' "$split" | jq -r '.result.pane.pane_id')
```

## 啟動互動式角色

只在使用者要求開啟角色時執行。先確認目標 pane 已回到 shell、工作目錄正確、Codex 使用預期的 `CODEX_HOME` 且所需 profile 已安裝。新工作階段使用唯一的 agent 名稱。以下示例假設使用者要求在已確認的 pane 開啟 Hephaestus。

```bash
herdr agent start backend --kind codex --pane "$target_pane" -- --profile hephaestus
```

`backend` 是工作階段名稱，`--profile hephaestus` 選擇角色。確認啟動後停在互動畫面，保留給使用者直接輸入。不要送出 `agent prompt` 或把設定檔的說明當成任務。需要另一個同名角色時，先分清接續或新開，避免搶用現有工作階段。

## 判讀工作階段

```bash
herdr agent wait backend --until blocked --until idle --until done --timeout 120000
herdr agent read backend --source recent-unwrapped --lines 120
```

使用者要求確認工作階段時，僅讀取辨識角色和狀態所需的資訊，避免揭露其他工作的內容。`blocked` 可能需要使用者介入。逾時或 `unknown` 時先重新核對快照、agent 和程序，禁止以重複啟動或發送按鍵來測試。不可因代理閒置而自行回收使用者的分頁。

## 生命週期與復原

- 正常 detach（`Ctrl+B`、`Q`）會保留 Herdr server 及 pane 中的程序。重新執行 `herdr` 可 attach。
- server 重啟只會復原 layout、工作目錄與可用的 agent session 參考。一般 shell、測試與開發伺服器不會繼續執行。
- 需要恢復 session 時先用 `herdr integration status` 核對可用功能。安裝整合會變更個人設定，只在使用者授權後依官方流程處理。
- 停止、重啟或釋放 pane 前，先確認使用者要求、現有程序和未保存內容。
