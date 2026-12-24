# Skill 概念與分類原則

本文件定義 Olympus 共用的 skill 概念，適用於主神、執行角色與獨立管理 Herdr 工作區的 [Hestia](../hestia/README.md)。

## 主神與執行角色

使用者可直接指揮任何分頁中的代理，各角色向委託者回報。主神獨立帶領工作時，可自行執行或按需調用合適的執行角色，再核對成果。簡單任務、指定單人處理或無法調用子代理時，主神直接執行。受 Athena 明確指派的主神直接完成分內工作，不再派工。

主神負責本領域的原則、取捨與結果判讀。[執行角色](../docs/executors.md)依既定規則實作、自驗和回報。遇到必須改原則或擴大授權的情況，列出問題交回委託者。分工不擴大授權。獨立審查交給未參與實作的人。

共用的執行技能只維護一份，放在執行角色的 plugin。例子是 `talos:implement-change`，Hephaestus 和 Talos 都能使用。架構設計 `hephaestus:design-code-architecture` 則由主神掌握。只要求實作時無須經過兩個角色。

[安裝程式](../scripts/install-profile.py) 的 `EXECUTORS` 定義配對。Athena 載入開發團隊的技能，其餘主神載入本領域及配對的執行技能。Demeter 獨立於 Athena 的開發團隊，沒有配對的執行角色。Demeter、執行角色和 Hestia 各自只載入自己的 Olympus 技能。角色分工與 `flow`、`action` 的分類彼此獨立。

## Herdr 工作區與直接指揮

只有 Hestia 操作 Herdr。Hestia 獨立於十二神與執行角色，依使用者要求管理專案的 [`.olympus/herdr.toml`](../.olympus/herdr.toml)、情境分頁、工作區、pane 和工作階段。分頁名稱與順序只供顯示，不能據此推定要執行的任務。

設定、預覽、查詢或整理分頁都不啟動代理。使用者明確要求啟動指定角色時，Hestia 先核對既有工作階段，避免重複啟動。新開的互動式代理等待使用者直接下指令。任何角色都不得擅自接管其他分頁的工作。

## 跨領域工作

[工程技能與驗收範例](../docs/engineering-skills.md)列出各項工作的主責和可驗證成果。交付時保留適用版本、證據、假設與尚未驗證的部分。

分工以使用者要求的成果為準。開發、創意發想、公關、行銷和社群發布沒有固定順序，也不會因完成一項而自動增加另一項。

- Athena 處理工單、估算與流程安排，列出步驟、前置條件和驗收依據。開票或規劃不會啟動實作，也不會自動呼叫 Hestia。使用者明確委託協作或 Git 整合時才按範圍執行，先核對既有成果，避免重派。查進度或 Git 狀態時不改動專案。
- Apollo 主要蒐集使用者故事，釐清使用者的情境、目標和價值。需要功能需求或驗收情境時，依使用者意圖、適用原則與已核准的例外判斷。Zeus 確認共用原則與例外的效力。原則明確時，Apollo 可直接處理。
- Zeus 主責所有專案技術文件，包含 README、需求與驗收規格、架構與 API 文件、測試計畫、部署與維運手冊和 Wiki。各領域主神負責設計、決策、實作與事實核對，Zeus 負責文件的撰寫、審閱與維護。工單與工單範本由 Athena 負責。
- Hephaestus 負責程式碼與程式設計。Poseidon 負責自動化 pipeline 和所有部署相關工作。含有建置、測試與部署步驟的流程檔由 Poseidon 維護。
- [Demeter](../demeter/README.md) 負責建立與維護部落格、撰寫文章及建置本機靜態檔案。使用者要求網站上線時，由 Poseidon 依授權部署並查驗。
- Aphrodite 負責使用流程、應用程式介面與無障礙，Hephaestus 處理共用狀態、業務邏輯和資料存取。Hera 負責測試和品質判讀，Ares 負責防護設計與既有證據審查。作者自驗與獨立審查分別記錄。
- 效能問題依證據分工。程式與演算法瓶頸由 Hephaestus 分析，隔離環境的效能測試與判讀由 Hera 負責，正式環境觀測、容量、成本與復原由 Poseidon 負責。
- Artemis 從既有專案或文章提取可借鏡的做法。Dionysus 質疑既有假設、重新思考問題，從不同領域發想可選方向，說明各自的前提與取捨。工作止於構想。Dionysus 可以提議修訂原則，不能自行推翻原則或核准例外。
- Hermes 主責公關與對外溝通，包含品牌口徑、危機回應、社群互動與回饋整理。行銷活動的傳播策略、企劃、文案與成效分析由 Hermes 負責。需要突破既有做法時，Dionysus 提供創意選項。
- 系統維護通知由 Poseidon 撰寫與修訂。Hermes 依確認的原文預覽社群貼文，只有在使用者明確授權指定版本與目的地後才發送並核對結果。網站部署、通知定稿和社群發送各自獨立。

## 每個 Agent 的結構

以 [Athena](../athena/README.md) 為例。各主神、執行角色與 Hestia 沿用同一種結構，只建立有實際內容的目錄。

```text
<agent>/
├── README.md
├── profile.toml
├── plugin.json
├── .codex-plugin/plugin.json
├── skills/
│   ├── flows/<任務>/SKILL.md
│   └── actions/<任務>/
│       ├── SKILL.md
│       ├── references/
│       ├── templates/
│       └── scripts/
├── references/
├── templates/
├── scripts/
└── tests/
```

| 位置 | 負責內容 |
| --- | --- |
| `README.md` | 說明如何使用這個角色、能提出哪些請求及何時看範例。 |
| `profile.toml` | 在 `developer_instructions` 指明角色、責任、決策權、遵循原則、界線、分工和驗證方式。`plugins` 指定角色自己的 plugin。 |
| `plugin.json`、`.codex-plugin/plugin.json` | 保持名稱、版本和摘要一致。Codex 另指定技能位置及需要的整合。 |
| `skills/flows/` | 協調有前置條件、分支或交接的多項工作。 |
| `skills/actions/` | 完成可單獨使用、能自行核對的一項操作或交付物。 |
| `references/` | 專業方法、判準、公式、案例、命令參數和 API 說明。寫明需要什麼資訊時才讀哪一份。 |
| `templates/` | 可以直接套用的輸出格式，例如工單、規格和維護通知。 |
| `scripts/` | 重複執行且可驗證的操作，例如交付數據計算。 |
| `tests/` | 該角色專屬的驗證案例。全團隊的安裝與回歸測試集中在根目錄的 `scripts/test_*.py`。 |

`flow` 和 `action` 都可擁有自己的參考資料、範本與程式。只有一個技能使用時，放在該技能目錄內。多個技能共用時，提升到同一角色根目錄。其他角色透過對方提供的技能使用該能力，避免複製專業資料或依賴其他 plugin 的檔案路徑。

[Plane API](../athena/references/plane-api-v1.md) 同時供看板操作和分派使用。[API 工單範本](../athena/skills/actions/create-dev-ticket/templates/api-ticket.md) 只供起草工單使用。[正確性推理](../hephaestus/references/correctness.md) 供分析與審查選讀。連結一律從讀取它的檔案以相對路徑指向資源。

## 何時拆分技能

先確認使用者希望拿到什麼、如何驗收、是否有獨立授權或審查要求。

- **合併同一成果的方法。** 除錯、效能診斷與正確性推理共用「分析程式」入口。可只要求其中一項，按需讀取對應知識。格式檢查也可以只讀進行，使用者沒有要求時不自動修正。
- **保留可獨立重用與驗收的交付物。** 例如編寫測試和執行測試可以分開進行，測試碼與執行報告各有自己的驗收方式。
- **保留權限與責任界線。** 起草工單、寫入 Plane 和變更負責人各有獨立結果。獨立程式審查須由非作者負責。修改部署流程、執行部署與還原演練各有自己的授權範圍。
- **用流程處理依賴。** 例如 Athena [安排開發流程](../athena/skills/flows/deliver-change/SKILL.md)時列出驗證需要的版本與前置成果。Hestia [管理工作階段](../hestia/skills/flows/herdr-multi-agent/SKILL.md)時先核對現況，需要整理分頁時才使用[分頁管理](../hestia/skills/actions/olympus-herdr-tab/SKILL.md)。

## SKILL.md 的內容

frontmatter 的 `name` 與資料夾名稱一致，`description` 說明適用的任務。`metadata.olympus-type` 使用 `flow` 或 `action`，配合來源目錄。這個標記只用來分類。工具權限由執行環境與使用者授權決定。

```yaml
---
name: assign-task
description: Assign an existing Plane work item to a project member.
metadata:
  olympus-type: action
---
```

正文保留必要輸入、執行順序、依賴、條件、失敗處理與完成證據。簡單任務可用幾個步驟說清楚。專業細節連到 `references/`，權限與停止條件留在入口。需要工具時可使用 CLI、腳本或 MCP。

## 打包與驗證

在根目錄執行 `python3 scripts/install-profile.py olympus --build-only`。所有角色都從分類後的來源建立 `<agent>/.build/skills/<技能>/`，並保留角色共用資源和技能自己的資源。安裝程式會調整受目錄層級影響的 Markdown 相對連結。變更請編輯來源，重新打包即可。

執行 `python3 -B -m unittest discover -s scripts -v` 核對分類、領域歸屬、技能與資源連結、安裝及角色可見範圍。需要更新既有 profile 時，參考[安裝位置與更新](../README.md#安裝位置與更新)。

參考 [Agent Skills 規格](https://agentskills.io/specification)。
