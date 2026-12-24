# 技能整併對照

若有腳本或指令直接引用舊技能，請依下表更新。一般使用時仍可用主神名稱啟動，直接描述要交付的那一項。分析、預覽與檢查請求保持原有的唯讀範圍。

| 使用的主神 | 舊技能名稱 | 現行技能 | 可單獨請求的工作 |
| --- | --- | --- | --- |
| `athena` | `improve-teamwork` | [`plan-delivery`](../athena/skills/actions/plan-delivery/SKILL.md) | 交接、回顧、帶新人與改善提案 |
| `apollo` | `assess-requirement-change` | [`discover-specs`](../apollo/skills/flows/discover-specs/SKILL.md) | 既有需求的變更影響與驗收情境 |
| `apollo` | `apollo:find-specs` | [`pythia:find-specs`](../pythia/skills/actions/find-specs/SKILL.md) | 找出需求依據與相互衝突的來源 |
| `zeus` | `apollo:draft-spec` | [`calliope:write-technical-docs`](../calliope/skills/actions/write-technical-docs/SKILL.md) | 依已確認的需求撰寫規格草稿 |
| `zeus` | `review-engineering-ethics` | [`define-rules`](../zeus/skills/actions/define-rules/SKILL.md) | 專業責任與利害關係人影響 |
| `zeus` | `write-wiki` | [`calliope:write-technical-docs`](../calliope/skills/actions/write-technical-docs/SKILL.md) | 依確認內容撰寫 Wiki |
| `artemis` | `analyze-web-articles`、`hunt-code`、`hunt-articles` | [`hunt-practices`](../artemis/skills/actions/hunt-practices/SKILL.md) | 從程式、文章或既有專案取材 |
| `hephaestus` | `artemis:analyze-source-code` | [`hephaestus:analyze-source-code`](../hephaestus/skills/actions/analyze-source-code/SKILL.md) | 說明程式如何運作 |
| `hephaestus` | `design-data-contracts` | [`design-code-architecture`](../hephaestus/skills/actions/design-code-architecture/SKILL.md) | 設計 API、資料契約與相容策略 |
| `hephaestus` | `diagnose-defect`、`analyze-performance`、`reason-about-correctness` | [`analyze-source-code`](../hephaestus/skills/actions/analyze-source-code/SKILL.md) | 只讀除錯、效能分析或正確性推理 |
| `hephaestus` | `hephaestus:align-code-style`、`implement-data-migration`、`upgrade-dependencies` | [`talos:implement-change`](../talos/skills/actions/implement-change/SKILL.md) | 核對格式、撰寫遷移程式或升級套件 |
| `aphrodite` | `review-usability` | [`design-interface`](../aphrodite/skills/actions/design-interface/SKILL.md) | 只評估使用流程與易用性 |
| `aphrodite` | `check-interface` | [`aglaia:implement-interface`](../aglaia/skills/actions/implement-interface/SKILL.md) | 只核對畫面、鍵盤與多語呈現 |
| `hera` | `explore-behavior` | [`test-change`](../hera/skills/flows/test-change/SKILL.md) | 探索未涵蓋情境與判讀風險 |
| `hera` | `hera:write-tests` | [`argus:write-tests`](../argus/skills/actions/write-tests/SKILL.md) | 撰寫測試 |
| `hera` | `hera:run-tests`、`diagnose-flaky-test`、`benchmark-local` | [`argus:run-tests`](../argus/skills/actions/run-tests/SKILL.md) | 執行測試、重現偶發失敗或量測本機效能 |
| `poseidon` | `assess-capacity`、`define-observability` | [`plan-iac`](../poseidon/skills/actions/plan-iac/SKILL.md) | 只估算環境成本或規劃觀測與告警 |
| `hermes` | `dionysus:market-product`、`define-positioning`、`plan-campaign`、`review-campaign-results` | [`hermes:market-product`](../hermes/skills/flows/market-product/SKILL.md) | 只做市場定位、活動企劃或成效分析 |
| `hermes` | `dionysus:draft-marketing-copy` | [`hermes:draft-marketing-copy`](../hermes/skills/actions/draft-marketing-copy/SKILL.md) | 撰寫行銷文案 |
| `hermes` | `hermes:publish-post` | [`iris:publish-post`](../iris/skills/actions/publish-post/SKILL.md) | 預覽貼文，取得授權後發送 |

Herdr 的兩項技能都移至 [Hestia](../hestia/README.md)。使用 [`hestia:olympus-herdr-tab`](../hestia/skills/actions/olympus-herdr-tab/SKILL.md) 管理情境與分頁，使用 [`hestia:herdr-multi-agent`](../hestia/skills/flows/herdr-multi-agent/SKILL.md) 開啟或接續互動式工作階段。各角色直接接受使用者指令。需要安排開發流程時可找 [Athena](../athena/skills/flows/deliver-change/SKILL.md)。

Athena 的來源與其他角色統一為 `skills/flows/` 和 `skills/actions/`。讀取範本可直接參考[工單範本目錄](../athena/skills/actions/create-dev-ticket/templates/)及[規格草稿](../calliope/skills/actions/write-technical-docs/templates/spec-draft.md)。安裝後的技能仍位於各 plugin 的 `skills/<技能名稱>/`。升級既有設定時，參考[安裝位置與更新](../README.md#安裝位置與更新)。
