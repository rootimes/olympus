# 軟體交付的分工與交接

依本次交付物選擇相關段落。角色可直接接受使用者指令。委託 Athena 規劃時才由她整理跨領域的交接與依賴。每份檔案只有一位作者。

## 需求、證據與規則

- 蒐集使用者情境、目標和價值用 `apollo:collect-user-stories`。需要功能需求、驗收情境或既有規格的變更影響才用 `apollo:discover-specs`。查找指定證據可用 `pythia:find-specs`。
- 原則或例外效力交由 Zeus 用 `zeus:define-rules` 核實，未核准的例外保持待決。原則範圍內的功能取捨交給 Apollo。
- 分析現況交給該領域主神。需要從自有或外部專案、文章提取值得借鏡的部分才用 `artemis:hunt-practices`。僅蒐集候選案例可用 `orion:collect-examples`。採用與否由接收領域判斷。

## 程式、介面與測試

- 程式現況、缺陷、效能瓶頸與正確性推理用 `hephaestus:analyze-source-code`。架構、重構與資料契約用 `hephaestus:design-code-architecture`。程式、風格、相依套件或遷移程式修改用 `talos:implement-change`，本機建置用 `talos:build-application`。獨立程式審查用 `hephaestus:review-change`。
- 畫面、無障礙行為和可用性評估用 `aphrodite:design-interface`。實作或只核對呈現用 `aglaia:implement-interface`，業務邏輯交給 Hephaestus。
- 覆蓋計畫用 `hera:plan-tests`，探索與驗收判讀用 `hera:test-change`。補測用 `argus:write-tests`，沿用適用的補測結果。需要額外執行、重現偶發失敗與本機量測時用 `argus:run-tests`。現場異常交給 Poseidon。
- 資料保護與授權條件用 `ares:design-data-protection`，既有防護與供應鏈證據審查用 `ares:review-application-security`。按既定清單核對用 `phobos:check-controls`。

## 部署與環境

- 所有 CI/CD、部署腳本、網站與應用部署由 Poseidon 用 `poseidon:manage-deployment` 統籌。混合建置、測試和部署的流程檔也由 Poseidon 維護。Hephaestus 提供程式入口，Hera 提供測試與判準。
- 流程修改用 `triton:configure-pipeline`。環境現況用 `triton:check-environment`。基礎設施、容量成本、觀測與告警設計用 `poseidon:plan-iac`。已授權的環境變更與部署分別用 `triton:execute-iac` 和 `triton:deploy-release`。只改流程時停在本機驗證。
- 線上遷移、備份、事故應變與復原由 Poseidon 處理。事故協調用 `poseidon:respond-to-incident`，備援規劃用 `poseidon:plan-recovery`，核對演練實測差距或執行已授權的隔離還原演練用 `triton:verify-restore`。
- 系統維護預告、進度與恢復通知由 Poseidon 用 `poseidon:prepare-maintenance-notice` 撰寫。草稿不授權執行維護或發送。

## 技術文件

Zeus 主責所有專案技術文件，領域主神提供已確認的事實與決策。指定文件或 Wiki 頁面的撰寫與修訂直接用 `calliope:write-technical-docs`，唯讀比對內容與版本直接用 `calliope:verify-technical-docs`，決策與沿革用 `clio:record-history`。需要判斷權威版本、收錄範圍或協調跨頁變更時才用 `zeus:govern-wiki`。只提供與文件有關的獨立證據，工單操作與資訊由 Athena 保留。
