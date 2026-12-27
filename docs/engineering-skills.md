# 軟體工程技能與驗收範例

用 `codex --profile <主神名稱>` 啟動，或在各分頁直接指揮已啟動的代理。最後一欄連到實際操作指引，同一列的工作也能分開請求。例如只想核對格式、分析錯誤原因或評估行銷成效，直接指定該項即可。

**直接分工**　以「修好重複下單並補回歸測試」為例。你可以請 Hephaestus 修程式，再把修正版本交給 Hera，驗證重送只產生一張訂單。規則不明時找 Apollo。需要開票或排流程時找 Athena，單純規劃不啟動實作。

**Herdr 工作區**　用 `codex --profile hestia` 請 [Hestia](../hestia/README.md) 管理專案設定、分頁和工作階段。只整理分頁不會啟動代理。

## 工程工作

面向編號取自 [IEEE Computer Society《SWEBOK Guide V4.0》表 I.1](https://ieeecs-media.computer.org/media/education/swebok/swebok-v4.pdf#page=40)。這裡用實務任務檢查涵蓋範圍。範例、角色和驗收方式是 Olympus 的分工設計。相同編號表示同一面向有不同工作可選。

### 從需求到驗證

| 面向 | 找誰 | 可以這樣問 | 怎麼驗收 | 可用技能 |
| --- | --- | --- | --- | --- |
| 01 需求 | `apollo` | 使用者抱怨每次都得重打，先幫我整理故事。 | 有情境、目標、價值、原話和待確認事項。只要故事時就交稿。 | [蒐集故事](../apollo/skills/actions/collect-user-stories/SKILL.md) [查證來源](../pythia/skills/actions/find-specs/SKILL.md) |
| 01 需求 | `apollo` | 把草稿保留時間從一天延到一週，舊草稿怎麼辦？ | 區分提案、已確認規則及現況，能追到受影響的版本、品質門檻和驗收情境。 | [需求與變更影響](../apollo/skills/flows/discover-specs/SKILL.md) |
| 02 架構 | `hephaestus` | 匯出改成背景工作會改變哪些故障模式？ | 比較同步與非同步方案的模組責任、狀態、失敗處理、一致性和代價。 | [架構取捨](../hephaestus/skills/actions/design-code-architecture/SKILL.md) |
| 03 設計 | `hephaestus` | API 要更換欄位型別，怎麼讓舊版仍可使用？ | 契約列出型別、錯誤、資料限制、相容窗口和淘汰條件。 | [API 與資料契約](../hephaestus/skills/actions/design-code-architecture/SKILL.md) |
| 03 設計 | `aphrodite` | 新手能否看懂匯出失敗後的下一步？ | 有可操作的狀態與焦點設計，分清設計評估與使用者實際觀察。 | [介面設計與易用性評估](../aphrodite/skills/actions/design-interface/SKILL.md) |
| 04 建構 | `hephaestus` | 在本機建置，依既有契約加入重試。 | 版本和命令可重現，只修改必要路徑，附格式檢查和自驗結果。 | [本機建置](../talos/skills/actions/build-application/SKILL.md) [實作與格式檢查](../talos/skills/actions/implement-change/SKILL.md) |
| 04 建構 | `aphrodite` | 依設計實作進度視窗，檢查鍵盤與長譯文。 | 介面可操作，列出實際檢查的尺寸、語系、焦點、縮放及未測情境。 | [介面實作與核對](../aglaia/skills/actions/implement-interface/SKILL.md) |
| 05 測試 | `hera` | 幫我補出能抓到重複下單的測試。 | 情境對應契約，選擇適當的單元、整合、契約與端對端層級，沿用同版、同環境且涵蓋指定範圍的執行證據，保留修正前後差異。 | [規劃案例](../hera/skills/actions/plan-tests/SKILL.md) [補測](../argus/skills/actions/write-tests/SKILL.md) [執行](../argus/skills/actions/run-tests/SKILL.md) |
| 05 測試 | `hera` | 有時重跑才通過，幫我分辨原因。 | 有可重現的環境、順序或時間條件，列出已排除的因素與仍未知的範圍。 | [排查偶發失敗](../argus/skills/actions/run-tests/SKILL.md) [探索性測試](../hera/skills/flows/test-change/SKILL.md) |

### 維運、維護與版本

| 面向 | 找誰 | 可以這樣問 | 怎麼驗收 | 可用技能 |
| --- | --- | --- | --- | --- |
| 06 維運 | `poseidon` | 尖峰時會先耗盡什麼資源？怎麼提早發現？ | 說明環境基準、容量瓶頸、成本、服務指標、目標值來源和告警後的動作。 | [查環境](../triton/skills/actions/check-environment/SKILL.md) [容量、觀測與告警](../poseidon/skills/actions/plan-iac/SKILL.md) |
| 06 維運 | `poseidon` | 發版後延遲暴增，先判斷影響並草擬維護通知。 | 按時間線區分觀察與推測，列出緩解選項、恢復依據和通知草稿。 | [事件處理](../poseidon/skills/flows/respond-to-incident/SKILL.md) [維護通知](../poseidon/skills/actions/prepare-maintenance-notice/SKILL.md) |
| 06 維運 | `poseidon` | 如何確定備份可以還原？ | Poseidon 訂復原目標、順序與中止條件。既有演練紀錄由 Triton 核對實測差距，只有另獲授權才執行還原。 | [復原計畫](../poseidon/skills/actions/plan-recovery/SKILL.md) [隔離還原](../triton/skills/actions/verify-restore/SKILL.md) |
| 07 維護 | `hephaestus` | 為什麼取消後還會扣款？先釐清原因再修。 | 追到第一個偏離預期的程式位置，有可反駁的推論、重現條件與修後結果。 | [程式分析與除錯](../hephaestus/skills/actions/analyze-source-code/SKILL.md) [修復](../talos/skills/actions/implement-change/SKILL.md) |
| 07 維護 | `hephaestus` | 升級套件並遷移舊資料，先在本機驗證。 | 列出依賴版本與相容性，檢查重跑、資料筆數與回復條件。線上變更由 Poseidon 處理。 | [依賴升級與資料遷移](../talos/skills/actions/implement-change/SKILL.md) |
| 08 組態管理 | `athena` | 有 commit 了嗎？這些檔案在哪個版本？ | 分清未追蹤、未暫存、已暫存、提交和遠端狀態。只查詢時保持工作區原狀。 | [Git、衝突與合併](../athena/skills/flows/integrate-changes/SKILL.md) |
| 08 組態管理 | `poseidon` | 對照測試與正式環境的基礎設施設定。 | 指出漂移、影響範圍和回復方式。只要差異時不套用變更。 | [規劃環境](../poseidon/skills/actions/plan-iac/SKILL.md) [依計畫實作](../triton/skills/actions/execute-iac/SKILL.md) |
| 08 組態管理 | `poseidon` | 更新 CI/CD 讓已驗證的同一份產物分批發布。 | 串起提交、產物與環境，列出停止與回滾條件。只改流程時停在本機驗證。 | [調整流程](../triton/skills/actions/configure-pipeline/SKILL.md) [發布策略](../poseidon/skills/flows/manage-deployment/SKILL.md) [依授權部署](../triton/skills/actions/deploy-release/SKILL.md) |

### 規劃、品質與專業實務

| 面向 | 找誰 | 可以這樣問 | 怎麼驗收 | 可用技能 |
| --- | --- | --- | --- | --- |
| 09 工程管理 | `athena` | 下週先做哪些項目？ | 交付優先順序與估工依據，不啟動實作。 | [估算與排序](../athena/skills/actions/plan-delivery/SKILL.md) |
| 09 工程管理 | `athena` | 哪些項目還缺驗收證據？ | 對照指定版本回報進度和阻礙，不重排時程。 | [核對進度](../nike/skills/actions/check-delivery/SKILL.md) |
| 09 工程管理 | `athena` | 先寫一張錯誤工單草稿。 | 有重現步驟、預期、實際行為和驗收條件。操作看板或分派依委託進行。 | [起草](../athena/skills/actions/create-dev-ticket/SKILL.md) [操作看板](../athena/skills/flows/work-items/SKILL.md) [分派](../athena/skills/actions/assign-task/SKILL.md) |
| 10 工程流程 | `athena` | 為什麼最近送審後常等三天？ | 定義等待時間與樣本，列出排除項目、可檢查的改善措施與複查時機。 | [量測交付](../nike/skills/actions/measure-delivery/SKILL.md) [回顧與改善](../athena/skills/actions/plan-delivery/SKILL.md) |
| 10 工程流程 | `athena` | 重複下單的修復已在進行，幫我安排補測和審查流程。 | 列出可並行項目、所需版本、前置證據和驗收條件。保留正在進行的工作，只交付計畫。 | [安排流程](../athena/skills/flows/deliver-change/SKILL.md) |
| 10 工程流程 | `hestia` | 依 feature 和 docs 情境補齊分頁。 | 依專案設定與即時 ID 重用分頁，保留既有 pane 和程序。再次執行無須變更，全程不啟動代理。 | [Herdr 分頁管理](../hestia/skills/actions/olympus-herdr-tab/SKILL.md) |
| 10 工程流程 | `hestia` | 在 hera 分頁啟動 Hera，等我下指令。 | 核對專案、分頁、profile 和既有工作階段，避免重複啟動。代理就緒後等待使用者指示。 | [Herdr 工作階段管理](../hestia/skills/flows/herdr-multi-agent/SKILL.md) |
| 11 模型與方法 | `hephaestus` | 用狀態轉移檢查取消與付款同時發生的結果。 | 狀態、合法轉移、不可破壞的條件及反例都能對應程式位置。 | [系統建模](../hephaestus/skills/actions/design-code-architecture/SKILL.md) [正確性推理](../hephaestus/skills/actions/analyze-source-code/SKILL.md) |
| 12 品質 | `hera` | 這版有足夠證據符合驗收條件嗎？ | 每項條件都對應同版本的通過、失敗、受阻或未驗證結果，列出剩餘風險。 | [判讀驗收證據](../hera/skills/flows/test-change/SKILL.md) |
| 12 品質 | `hephaestus` | 請另一位沒實作的人檢查這份變更。 | 依影響排序，附位置、觸發條件與可驗證的修改建議。自行複查須明示。 | [程式審查](../hephaestus/skills/actions/review-change/SKILL.md) |
| 13 安全 | `ares` | 客戶匯出含個資，怎麼界定權限並核對保護措施？ | 有資料生命週期、授權矩陣、現有證據差距與改善判準。依提供的資料檢查供應鏈與防護。 | [資料與權限](../ares/skills/actions/design-data-protection/SKILL.md) [核對清單](../phobos/skills/actions/check-controls/SKILL.md) [判讀風險](../ares/skills/actions/review-application-security/SKILL.md) |
| 14 專業實務 | `athena` | 幫新人接手，處理團隊對重構範圍的分歧。 | 列出共同目標、分歧、可比較的證據、練習與下一位決策者。 | [協作建議與指導](../athena/skills/actions/plan-delivery/SKILL.md) |
| 14 專業實務 | `zeus` | 例外是否仍然有效？對不同使用者有何影響？ | 能追到決議、範圍、效期與待核准項目。列出專業責任與尚需確認的問題。 | [共用原則與工程倫理](../zeus/skills/actions/define-rules/SKILL.md) |
| 14 專業實務 | `zeus` | 更新公開 API 手冊、Wiki 和架構決策紀錄。 | 讀者能按特定版本操作，分清現行指引與歷史原因，有可核對的來源。 | [文件治理](../zeus/skills/flows/govern-wiki/SKILL.md) [技術文件與 Wiki](../calliope/skills/actions/write-technical-docs/SKILL.md) [決策沿革](../clio/skills/actions/record-history/SKILL.md) [核對版本](../calliope/skills/actions/verify-technical-docs/SKILL.md) |
| 14 專業實務 | `artemis` | 從舊專案與文章找能借鏡的做法。 | 附出處、版本、適用條件、署名、反例與移植成本。領域主神決定是否採用。 | [找案例](../orion/skills/actions/collect-examples/SKILL.md) [評選程式與文章做法](../artemis/skills/actions/hunt-practices/SKILL.md) |
| 15 工程經濟 | `athena` | 自建、採購或保留舊系統，一年成本差多少？ | 在同一期間與工作量下比較導入、維護、移轉和退出成本，指出會改變選擇的假設。 | [成本與取捨](../athena/skills/actions/plan-delivery/SKILL.md) |

### 基礎能力

| 面向 | 找誰 | 可以這樣問 | 怎麼驗收 | 可用技能 |
| --- | --- | --- | --- | --- |
| 16 計算基礎 | `hephaestus` | 逐筆搜尋和先建索引，什麼情況各自划算？ | 比較時間與空間複雜度、資料分布、記憶體與 I/O，區分估算與量測。 | [演算法與效能](../hephaestus/skills/actions/analyze-source-code/SKILL.md) |
| 17 數學基礎 | `hephaestus` | 依賴圖有環時搜尋會停嗎？逐筆捨入會差多少？ | 說明假設、不變量、終止條件與誤差界限。反例、證明、測試結果分開回報。 | [邏輯、圖與數值](../hephaestus/skills/actions/analyze-source-code/SKILL.md) |
| 18 工程基礎 | `hera` | 兩版執行時間相差 8%，怎麼判斷改善是否可信？ | 固定工作量與環境，對照正確性、重複取樣、分布與誤差來源。樣本不足時保留結論。 | [量測設計](../hera/skills/actions/plan-tests/SKILL.md) [本機量測](../argus/skills/actions/run-tests/SKILL.md) [判讀](../hera/skills/flows/test-change/SKILL.md) |

## 部落格、創意與對外溝通

以下工作按需求選用。專案的公開 API 手冊由 Zeus 維護。

| 面向 | 找誰 | 可以這樣問 | 怎麼驗收 | 可用技能 |
| --- | --- | --- | --- | --- |
| 部落格 | `demeter` | 幫我建中英文部落格，把這份筆記整理成中文文章，先在本機預覽。 | 保留原稿，確認兩種語言的首頁都能開啟，中文首頁、搜尋與 RSS 都能找到該文。上線由 Poseidon 依授權處理。 | [建立部落格](../demeter/skills/actions/create-blog/SKILL.md) [建置網站](../demeter/skills/actions/build-blog/SKILL.md) [製作文章](../demeter/skills/flows/generate-article/SKILL.md) [蒐集資料](../demeter/skills/actions/research-topic/SKILL.md) [撰寫草稿](../demeter/skills/actions/draft-article/SKILL.md) |
| 單篇文章 | `demeter` | 將這篇定稿原樣轉成 HTML，再打包。 | 只轉檔時交付可編輯 HTML，需要部署包才繼續壓縮。 | [轉換 Markdown](../demeter/skills/actions/render-markdown/SKILL.md) [打包單篇文章](../demeter/skills/actions/compile-article/SKILL.md) |
| 突破假設 | `dionysus` | 如果不要求先註冊，還有哪些接觸產品的方式？ | 比較不同前提、受益者、代價與限制，停在構想與建議。 | [重新思考](../dionysus/skills/flows/explore-alternatives/SKILL.md) [提出選項](../silenus/skills/actions/generate-variants/SKILL.md) |
| 公關與回饋 | `hermes` | 將外界疑慮分組並草擬回應。 | 有引據、樣本限制和可公開的說法。維護通知原文及修訂仍由 Poseidon 負責。 | [整理回饋](../hermes/skills/actions/analyze-feedback/SKILL.md) [公關回應](../hermes/skills/flows/manage-public-relations/SKILL.md) |
| 行銷傳播 | `hermes` | 為既有產品規劃推廣，如何判斷成效？ | 對齊受眾、定位、目標、渠道與可量測結果。只要企劃時不發送。 | [定位、活動企劃與成效判讀](../hermes/skills/flows/market-product/SKILL.md) |
| 行銷文案 | `hermes` | 為已定受眾寫一篇試用邀請。 | 依既定定位草擬文案，有明確行動呼籲，停在草稿。 | [行銷文案](../hermes/skills/actions/draft-marketing-copy/SKILL.md) |
| 社群發送 | `hermes` | 先預覽指定頻道的公告。 | 保留確認版本，預覽不發送。另有明確版本和目的地授權才發送並查證。 | [預覽與授權發送](../iris/skills/actions/publish-post/SKILL.md) |
| 發布規劃 | `hermes` | 同一篇公告要上三個平台，先列發布計畫。 | 按平台列版本、素材、目的地及授權，沿用適用的預覽和結果。 | [發布規劃與結果核對](../hermes/skills/flows/plan-publication/SKILL.md) |

[回到十二神分工](../README.md#十二神的寓意與分工) · [查看執行角色權限](executors.md)
