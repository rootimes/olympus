# Olympus 的角色、技能與資源設計原則

這六項原則適用於每一位主神、執行角色及獨立管理 Herdr 工作區的 [Hestia](../hestia/README.md)。只有 Flow 和 Action 註冊為技能。每個角色依實際需要提供資源，無須湊齊六種檔案。

## 六項設計原則

| 類別 | 責任 | 如何檢查 |
| --- | --- | --- |
| Profile | 定義角色、專業能力、責任範圍與技能選擇。 | 能從使用者要的成果選到具名技能，知道何時停止、交接，以及誰有決策權。 |
| Flow | 處理具有明確階段依賴、判斷條件及驗收要求的複雜流程。 | 每一階段交代所需的前置成果。依證據決定繼續、分支、重做或停止，最後核對整體目標。 |
| Action | 完成使用者可以獨立提出、獨立驗收的任務。 | 已提供必要輸入時，可直接取得單一成果並核對。不自動接續其他交付或擴大授權。 |
| Script | 負責可重複執行的程式操作。 | 指定輸入、參數和輸出，能用測試驗證成功及失敗行為。共用操作只實作一次。 |
| Reference | 提供專業知識與判斷依據。 | 入口指出何時查閱。方法、判準和案例能解釋決策，操作權限與停止條件仍寫在技能內。 |
| Template | 提供可重複使用的產出格式。 | 能套用相同結構填入不同內容，範本與實際產物分開保存。 |

先依使用者要求判斷要驗收的成果。如果只要一份可檢查的成果，用 Action 即可，即使內部有多個程式步驟。當下一階段依賴上一階段的結果，且需要跨任務判斷與整體驗收時，才使用 Flow。指定其中一段時，可以從已核實的中間成果開始，在要求的範圍停止。

例如，請 Demeter 將一份完稿原樣轉成 HTML，可直接使用 [Markdown 渲染](../demeter/skills/actions/render-markdown/SKILL.md)。從筆記整理成可部署的文章，需要依素材決定查證、撰稿、套版與打包順序，由[文章產製流程](../demeter/skills/flows/generate-article/SKILL.md)負責。全站建置也使用相同的渲染程式，無須為每個程式步驟再建立技能。

<!-- olympus-shared-start -->
## 四條共用技能規則

1. **同一項交付成果只有一個主要 Action。** 依使用者要驗收的成果選擇技能。其他技能引用該 Action 或其結果，不複製操作程序。完成指定成果就停止。
2. **Flow 優先沿用已完成的成果。** 核對版本、輸入、環境、範圍與驗證條件。證據仍適用就直接引用，只補缺漏、已失效或明確要求重驗的部分。獨立審查須由非作者完成。外部操作結果不明時先查證，不重送也不擴大授權。
3. **Profile 聚焦角色、責任邊界與技能選擇。** 依技能執行問答、步驟與驗收。判準查 Reference，格式用 Template，重複操作用 Script。把詳細規則維護在負責的技能或共用資源。
4. **主神可以直接使用執行角色的 Action。** 在既有權限內直接使用已載入的技能，不為主神另建副本。分工時每項操作只指定一位執行者。執行角色回報成果與缺口，不轉派或自行擴權。
<!-- olympus-shared-end -->

[安裝程式](../scripts/install-profile.py)將以上四條規則加到每個主神、執行角色、Hestia 及子代理的指引。更新規則後請[重新整理現有入口](../README.md#安裝位置與更新)。每個角色的原始設定只維護自己的領域與分工。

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

- Athena 用 `athena:plan-delivery` 做估工、成本、排序或單項協作建議。跨角色分工、依賴、交接與驗收用 `athena:deliver-change`。只問進度時直接用 `nike:check-delivery`。開票或規劃不會啟動實作，也不會自動呼叫 Hestia。協作與 Git 整合各依使用者委託執行。
- Apollo 主要蒐集使用者故事，釐清使用者的情境、目標和價值。需要功能需求或驗收情境時，依使用者意圖、適用原則與已核准的例外判斷。Zeus 確認共用原則與例外的效力。原則明確時，Apollo 可直接處理。
- Zeus 主責專案技術文件。跨頁整理、治理或判定權威版本用 `zeus:govern-wiki`。單篇撰寫或唯讀查核直接用 Calliope 的 Action，決策沿革用 Clio 的 Action。各領域主神負責技術決策與事實核對。工單與工單範本由 Athena 負責。
- Hephaestus 負責程式碼與程式設計。Poseidon 負責自動化 pipeline 和所有部署相關工作。含有建置、測試與部署步驟的流程檔由 Poseidon 維護。
- [Demeter](../demeter/README.md) 負責建立與維護部落格、撰寫文章及建置本機靜態檔案。使用者要求網站上線時，由 Poseidon 依授權部署並查驗。
- Aphrodite 負責使用流程、應用程式介面與無障礙，Hephaestus 處理共用狀態、業務邏輯和資料存取。Hera 負責測試和品質判讀，Ares 負責防護設計與既有證據審查。作者自驗與獨立審查分別記錄。
- 效能問題依證據分工。程式與演算法瓶頸由 Hephaestus 分析，隔離環境的效能測試與判讀由 Hera 負責，正式環境觀測、容量、成本與復原由 Poseidon 負責。
- Artemis 從既有專案或文章提取可借鏡的做法。Dionysus 質疑既有假設、重新思考問題，從不同領域發想可選方向，說明各自的前提與取捨。工作止於構想。Dionysus 可以提議修訂原則，不能自行推翻原則或核准例外。
- Hermes 主責公關與對外溝通，包含品牌口徑、危機回應、社群互動與回饋整理。行銷活動的傳播策略、企劃、文案與成效分析由 Hermes 負責。需要突破既有做法時，Dionysus 提供創意選項。
- 系統維護通知由 Poseidon 撰寫與修訂。單一已確認稿件在指定平台的預覽或指定目的地的發送，直接用 `iris:publish-post`。規劃或協調多個版本、平台或目的地才用 `hermes:plan-publication`。只有使用者明確授權的版本與目的地才可發送。網站部署、通知定稿和社群發送各自獨立。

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
| `profile.toml` | 在 `developer_instructions` 指明角色、專業能力、責任與授權邊界、技能選擇及交接對象。`plugins` 指定角色自己的 plugin。 |
| `plugin.json`、`.codex-plugin/plugin.json` | 保持名稱、版本和摘要一致。Codex 另指定技能位置及需要的整合。 |
| `skills/flows/` | 說明各階段需要的輸入、判斷條件、交接和整體驗收方式。 |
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

每個 Profile 的 `developer_instructions` 都以 `角色:技能` 指出自己的技能與選用時機。技能正文寫明必要輸入與處理方式。Flow 在「階段與判斷」列出依賴、分支和停止條件。Flow 和 Action 都在「交付與驗收」說明要交付的結果、如何核對，以及無法完成時應交代的限制。需要工具時可使用 CLI、腳本或 MCP。

## 打包與驗證

在根目錄執行 `python3 scripts/install-profile.py olympus --build-only`。所有角色都從分類後的來源建立 `<agent>/.build/skills/<技能>/`，並保留角色共用資源和技能自己的資源。安裝程式會調整受目錄層級影響的 Markdown 相對連結。變更請編輯來源，重新打包即可。

執行 `python3 -B -m unittest discover -s scripts -v` 核對分類、領域歸屬、技能與資源連結、安裝及角色可見範圍。需要更新既有 profile 時，參考[安裝位置與更新](../README.md#安裝位置與更新)。

參考 [Agent Skills 規格](https://agentskills.io/specification)。
