# Hestia（赫斯提亞）

Hestia 是 Olympus 的獨立工作空間管理者，維護各專案的 Herdr 情境設定、分頁與工作階段。你可以直接在每個 tab 指揮對應角色。需要開票或安排流程時，再去 Athena 的分頁。

## 啟動

在 Olympus 根目錄執行 `python3 scripts/install-profile.py hestia` 即可單獨安裝。完整安裝 `olympus` 也會包含 Hestia。在目標專案用 `codex --profile hestia` 啟動。

- [設定與分頁](skills/actions/olympus-herdr-tab/SKILL.md)　「把這個 repo 的 feature 和 docs 情境合併預覽。」或「照 feature 補齊分頁，保留其他分頁。」
- [工作階段管理](skills/flows/herdr-multi-agent/SKILL.md)　「請在 feature 的各個角色分頁啟動互動式 profile，等我自己下指令。」

只整理環境時無須安裝其他主神。要求開啟互動式角色時，Hestia 核對現有 session 和已安裝的 profile，保留正在工作的分頁。整理 tab、開啟角色和交代開發工作彼此獨立。

## 每個 repo 一份設定

在目標工作樹根目錄建立 `.olympus/herdr.toml`，可參考[本專案範例](../.olympus/herdr.toml)。情境由專案自行命名。`description` 供選擇情境時參考，`tabs` 列出希望保留的顯示順序。

```toml
[scenarios.feature]
description = "開發介面、程式與回歸測試"
tabs = ["aphrodite", "hephaestus", "hera"]

[scenarios.docs]
tabs = ["zeus"]
```

使用者指定情境時優先沿用。未指定時依目標選擇符合的情境。多個情境依傳入順序合併，相同分頁只列一次。每個 repo 可設定不同的 `feature`。分頁清單不指定技能、工作順序或發布授權。任何情境都無須預設包含 Athena 或 Hestia。

從 Olympus 根目錄可用[唯讀工具](scripts/herdr_tabs.py)離線預覽。查詢其他專案時加上 `--repo /path/to/project`。

```sh
python3 hestia/scripts/herdr_tabs.py
python3 hestia/scripts/herdr_tabs.py feature docs --existing aphrodite --existing hephaestus
```

第二行會列出合併後的 `tabs`，並依提供的現有名稱區分 `reuse` 和 `missing`。工具不連線或修改 Herdr。實際套用時 Hestia 先查 workspace、tab 與 pane 的即時 ID，重用已有分頁，僅建立缺項，再核對結果。需要排序或改名時另按指示處理。詳細規則見[情境設定與操作](skills/actions/olympus-herdr-tab/references/tabs.md)。
