# Olympus

Olympus 提供 **12 個主神 profile**，包括專門建立與維護部落格的 [Demeter](demeter/README.md)。十二神之外，另有獨立的 [Hestia](hestia/README.md) 管理 Herdr 工作區。

用 `codex --profile <主神名稱>` 啟動，或直接在 Herdr 各分頁指揮已啟動的代理。你可以同時請 Hephaestus 修程式、請 Hera 設計測試，各自向你回報。需要開票、安排流程或釐清步驟依賴時再找 Athena。

例如用 `codex --profile hephaestus` 可以請同一位主神設計架構、實作與驗證。若已有明確規格，直接請他照規格修改即可。

想知道一件工程工作該交給誰，可以查[軟體工程技能與驗收範例](docs/engineering-skills.md)。

所有角色遵循[六項設計原則](principle/README.md#六項設計原則)及[四條共用技能規則](principle/README.md#四條共用技能規則)。Profile 依交付成果選技能。單項成果直接交給主責 Action，跨階段的 Flow 沿用已核實的成果。Script 執行可重複的操作，Reference 提供判斷依據，Template 提供產出格式。

## 十二神的寓意與分工

先想你希望拿到什麼成果。每個 profile 都能分析自己的領域，只有想找出**值得借鏡的做法**時才找 Artemis。

神話職掌參考[大都會藝術博物館](https://www.metmuseum.org/essays/greek-gods-and-religious-practices)、[Theoi](https://www.theoi.com/greek-mythology/greek-gods-cult.html) 與[世界歷史百科](https://www.worldhistory.org/collection/58/the-12-olympian-gods/)。古希臘的十二神名單有不同版本，這裡採用 Dionysus。後兩欄是 Olympus 對神話的延伸。

| 主神與入口 | 神話職掌 | 在 Olympus 的寓意 | 主要交付 |
| --- | --- | --- | --- |
| 宙斯 [`zeus`](zeus/README.md) | 天空、眾神之王 | 維持共同秩序 | 確認原則與例外效力、維護 `principle/`、決策沿革、Wiki 和所有專案技術文件 |
| 雅典娜 [`athena`](athena/README.md) | 智慧、戰略 | 釐清工作的先後與依賴 | 工單、流程安排、估算與成本，按委託協作與整合 Git 變更 |
| 阿波羅 [`apollo`](apollo/README.md) | 神諭、音樂 | 把模糊的意圖說清楚 | 蒐集與釐清使用者故事（User Story），按需整理需求、變更影響和驗收情境 |
| 阿提米絲 [`artemis`](artemis/README.md) | 狩獵、荒野 | 循線尋找，帶回有用的部分 | 可借鏡的方法、出處、適用條件與建議接手者 |
| 赫菲斯托斯 [`hephaestus`](hephaestus/README.md) | 火、鍛造與工藝 | 理解、打造和修理程式 | 程式架構、演算法與資料契約、實作、除錯、效能和程式審查 |
| 阿芙蘿黛蒂 [`aphrodite`](aphrodite/README.md) | 愛與美 | 讓人看得懂、用得順 | 使用流程與易用性、介面實作、無障礙與多語呈現 |
| 赫拉 [`hera`](hera/README.md) | 婚姻守護者、眾神之后 | 檢驗承諾是否兌現 | 測試設計、探索、回歸、效能量測與品質判讀 |
| 阿瑞斯 [`ares`](ares/README.md) | 戰爭、衝突 | 檢查防護能否承受威脅 | 資料保護、權限設計、防禦性資安審查與改善複驗 |
| 波塞頓 [`poseidon`](poseidon/README.md) | 海洋、地震 | 掌握運行環境與變動 | CI/CD、基礎設施、所有部署、可觀測性、事故復原與系統維護通知 |
| 狄蜜特 [`demeter`](demeter/README.md) | 農耕、收穫 | 耕耘與收穫 | 建立與更新多語部落格、撰寫文章、轉換 Markdown、建置靜態網站 |
| 狄俄倪索斯 [`dionysus`](dionysus/README.md) | 葡萄酒、戲劇與慶典 | 質疑既有假設、重新思考問題 | 跨領域構想及各自的前提與取捨 |
| 赫爾墨斯 [`hermes`](hermes/README.md) | 眾神的信使、旅行 | 代表團隊與外界溝通 | 品牌口徑、公關聲明、危機溝通、社群互動與回饋、行銷策略與成效分析 |

## 同一件事該找誰

- **工單**　「以後所有 Bug 票都要提供重現步驟」由 Zeus 寫進規則文件。「更新工單範本、查某張票、起草或分派這張票」都由 Athena 處理。Zeus 連本機工單草稿也不寫。兩項都需要時，只把通用決議和規則文件交給 Zeus。
- **搜尋功能**　「目前怎麼比對」找 Hephaestus。「找舊專案值得沿用的搜尋技巧」找 Artemis。「搜尋應不應該忽略大小寫」找 Apollo 釐清。「驗證大小寫是否影響結果」找 Hera。
- **編輯草稿**　「我不想誤關視窗後重打」交給 Apollo [整理成使用者故事](apollo/skills/actions/collect-user-stories/SKILL.md)。Apollo 釐清使用者想保留哪些內容，Aphrodite 依已確認的行為設計關閉操作和提示。蒐集故事不會自動開票。
- **原則與功能衝突**　全站搜尋忽略大小寫，但商品編號可能要區分。Zeus 核實例外是否生效，Apollo 依適用規則決定比對行為與驗收情境。例外未獲核准時，保留為待決事項。
- **CI/CD 失敗**　程式缺陷找 Hephaestus，測試案例找 Hera，[自動化 pipeline 與部署](poseidon/skills/flows/manage-deployment/SKILL.md)找 Poseidon。建置、測試和部署寫在同一份流程檔時，由 Poseidon 統一維護。只改流程就停在本機驗證。
- **同一套 API**　改程式與介面契約找 Hephaestus，寫專案 API 文件找 Zeus。
- **登入體驗**　「其他產品怎麼讓人試用？」找 Artemis 取材。「一定要先登入才能試用嗎？還有哪些做法，各有什麼取捨？」找 Dionysus 探索。「如何向新用戶說明已推出的訪客模式，並回應疑慮？」找 Hermes。
- **部落格上線**　請 Demeter 整理文章並在本機建置網站，再由 Poseidon 依授權部署並查驗正式網址。另需對外宣布時，找 Hermes 規劃溝通方式。
- **系統維護通知**　Poseidon [撰寫或修訂通知](poseidon/skills/actions/prepare-maintenance-notice/SKILL.md)，包括預告、延期和恢復通知。只要草稿就到此為止。單一 Discord 公告的預覽或授權發送，Hermes 可直接用 [Iris 的發布技能](iris/skills/actions/publish-post/SKILL.md)。長期維運手冊由 Zeus 維護。

執行角色只依既定要求工作、自驗並回報。遇到未決取捨時交回委託者，不能改原則、擴大範圍、再派工或核准交付。發布、推送或變更線上環境都需符合使用者授權。

**Zeus 主責專案技術文件。** [文件治理](zeus/skills/flows/govern-wiki/SKILL.md)處理跨頁整理、收錄與權威版本判定。只改一篇 README、規格或手冊時直接用 Calliope 的[撰寫](calliope/skills/actions/write-technical-docs/SKILL.md)或[唯讀核對](calliope/skills/actions/verify-technical-docs/SKILL.md)技能。決策紀錄用 [Clio 的沿革整理](clio/skills/actions/record-history/SKILL.md)。各領域主神負責技術判斷與事實核對。同一檔案同時只有一位作者。獨立審查由未參與實作的同領域代理負責。

## 啟動團隊

使用 Python 3.11+ 及支援檔案式 profile、plugin 和子代理的 Codex CLI。在 Olympus 根目錄選一種方式安裝。Windows 可將 `python3` 換成 `python`。

| 安裝指令 | 全新安裝時建立的入口 |
| --- | --- |
| `python3 scripts/install-profile.py olympus` | 12 位主神與 Hestia，共 13 個 profile、25 個 plugin |
| `python3 scripts/install-profile.py athena` | Athena 與另外 8 位開發主神，共 9 個 profile、19 個 plugin。Hestia 另裝 |
| `python3 scripts/install-profile.py hera` | 只有 Hera。可換成其他可單獨安裝的主神名稱 |
| `python3 scripts/install-profile.py demeter` | 只有 Demeter，適合建立和維護部落格 |
| `python3 scripts/install-profile.py hestia` | 只有 Hestia，適合單獨管理 Herdr 工作區 |

安裝主神時會一併裝好對應的執行技能和子代理。在目標專案目錄直接啟動需要的角色。若已用 Herdr 開好分頁，可在各分頁分別啟動。

```sh
codex --profile hephaestus
```

例如在 `hephaestus` 分頁說「請修復搜尋忽略大小寫時漏掉的結果」。在另一個分頁用 `codex --profile hera` 啟動 Hera，請她「依現有規格補回歸測試，用修正後的版本驗證」。

需要工單或[安排流程](athena/skills/flows/deliver-change/SKILL.md)時，用 `codex --profile athena`。例如「幫我起草搜尋錯誤的工單，列出修復、補測與審查的先後順序」。Athena 交付草稿和計畫，只有明確要求執行時才安排實作，不會自動接管其他分頁或重派已有的工作。

Plane 為選用服務，需要操作看板時請參考 [Athena 設定](athena/README.md)。

## 在 Herdr 使用各角色分頁

需要管理工作區時，在目標專案啟動 `codex --profile hestia`。Olympus 的 Herdr 操作由 [Hestia](hestia/README.md) 獨立負責。已經有可用的代理時，直接切到該分頁交代工作即可。

- 「依 feature 和 docs 情境補齊分頁。」Hestia 依各專案的 [`.olympus/herdr.toml`](.olympus/herdr.toml) 重用或新增分頁，保留已有工作，不啟動代理。
- 「在 hera 分頁啟動 Hera，等我下指令。」Hestia 確認已安裝對應 profile，核對分頁與工作階段後才依要求啟動互動式代理，留給你直接指揮。

在 Olympus 根目錄可用[唯讀工具](hestia/scripts/herdr_tabs.py)列出情境，再預覽已有 `hephaestus` 分頁時還缺哪些分頁。兩個指令都只讀本機設定。

```sh
python3 hestia/scripts/herdr_tabs.py
python3 hestia/scripts/herdr_tabs.py feature docs --existing hephaestus
```

第二個指令會合併兩個情境，列出可沿用與缺少的分頁。各專案可自訂情境名稱與分頁。重複分頁保留第一次出現的位置，清單只決定顯示順序。

## 單獨使用 Artemis

Artemis 可以從自己的既有專案、其他專案或文章取材，無須工單或正在開發的功能。安裝 Athena 時已包含 Artemis，若只需要她，可在 Olympus 根目錄執行 `python3 scripts/install-profile.py artemis`。

```sh
codex --profile artemis
```

- [從程式取材](artemis/skills/actions/hunt-practices/SKILL.md)　「在我舊專案裡找出避免重複送出表單的做法，哪些部分可以沿用？」
- [從文章取材](artemis/skills/actions/hunt-practices/SKILL.md)　「只看這兩篇遊記，找出下次自己排行程時能借鏡的做法。」

Artemis 直接交付給你，你可以將想採用的做法交給相關角色。只想了解程式如何運作或審查程式變更，使用 `codex --profile hephaestus`。

## 創新與對外溝通

這些工作都能獨立完成。想跳脫折扣促銷的慣例，找 Dionysus [探索其他做法](dionysus/skills/flows/explore-alternatives/SKILL.md)。需要決定受眾、定位、渠道或評估成效，找 Hermes [規劃行銷活動](hermes/skills/flows/market-product/SKILL.md)。已有方向，只要一則邀請試用的貼文，直接[撰寫行銷文案](hermes/skills/actions/draft-marketing-copy/SKILL.md)，到草稿即止。

以下兩位主神可個別安裝，也包含在 `olympus` 中。Athena 的開發流程不載入這些技能。

| 啟動指令 | 用途 |
| --- | --- |
| `codex --profile dionysus` | 從不同領域發想替代方案，說明各自的前提與取捨，工作止於構想。可以質疑 Zeus 維護的原則，不能自行廢除原則或核准例外。 |
| `codex --profile hermes` | [說明已確認的事實與回應關切](hermes/skills/flows/manage-public-relations/SKILL.md)、[整理社群回饋](hermes/skills/actions/analyze-feedback/SKILL.md)。單篇定稿直接交給 Iris [預覽或依授權發送](iris/skills/actions/publish-post/SKILL.md)。多版本、多平台或需安排目的地時用[發布規劃](hermes/skills/flows/plan-publication/SKILL.md)。詳見[串接設定](iris/skills/actions/publish-post/references/setup.md)。 |

## 用 Demeter 建立部落格

Demeter 可單獨安裝，也包含在 `olympus` 中。安裝程式會在獨立的 Python 虛擬環境中安裝建置所需的套件。只安裝 Athena 時不含 Demeter。

把 Markdown 放進 `resource/`，在它的上層目錄執行 `codex --profile demeter 啟動`。已有 `blog.json` 就直接重建。首次建站時，Demeter 會逐一詢問站名、署名、主要語言和網址，答完才建立設定並在本機建置。也可以[從終端啟動 Demeter](demeter/README.md#從-resource-建站)，建好後再進入對話。

## 安裝位置與更新

安裝程式依 [Olympus 分類原則](principle/README.md) 打包技能，將各角色的 `profile.toml` 和四條共用規則合成直接啟動與子代理使用的設定。預設安裝位置是 `~/.codex`，可用 `CODEX_HOME` 或 `--codex-home` 指定，啟動時請使用同一目錄。`--build-only` 只打包技能。修改共用規則後，請按下方指令更新角色並開新對話。

重裝時只會覆寫指定角色和安裝範圍內的 Athena 設定，其他已有的 profile 與[進階執行入口](docs/executors.md)會保留。此次整理合併了部分技能，詳見[技能對照](docs/skill-migration.md)。升級既有團隊時可執行下列指令，同步更新各主神與 Hestia 的設定。它也會更新已安裝的執行入口，舊檔會備份到 `$CODEX_HOME/backups/`，自訂內容需自行合併。這個指令不會新增執行入口。

```sh
python3 scripts/install-profile.py olympus --refresh-profiles
```
