# 單獨啟動執行角色

平常只要啟動[主神](../README.md#十二神的寓意與分工)。完整安裝 `olympus` 包含 25 個 plugin，涵蓋 12 位主神、12 位執行角色與獨立管理 Herdr 工作區的 [Hestia](../hestia/README.md)。全新安裝只建立主神與 Hestia 的 13 個 profile。下表中的主神可以直接使用執行技能或調用執行角色，無須另裝入口。[Demeter](../demeter/README.md) 獨立處理部落格工作，沒有配對的執行角色。

若已有明確的工作範圍，想直接啟動其中一位執行角色，可在 Olympus 根目錄指定名稱安裝。例如只需要依現有測試計畫補測或執行測試，可先安裝 Argus。

```sh
python3 scripts/install-profile.py argus
```

再到目標專案啟動，無須先啟動 Hera。

```sh
codex --profile argus
```

將兩個指令的 `argus` 換成下表任一執行角色的名稱即可。你也可以在 Herdr 分頁裡啟動已安裝的執行角色，直接交代工作並收取結果。

重裝主神時會保留既有的執行入口。使用 [`--refresh-profiles`](../README.md#安裝位置與更新) 可備份並更新安裝範圍內已存在的執行入口，不會新增其他執行入口。

## 主神與執行角色的分工

直接受你指揮的主神可親自使用右欄的技能，也可按需委派。若你另請 Athena 安排執行，受派主神直接完成分內工作，不再派工。執行角色依使用者指示、專案慣例或明確的委託完成工作，自驗並回報證據。遇到未決取捨時，交回委託者，不改原則、擴大範圍、派工或自行核准交付。

| 主神 | 主神掌握的原則與判斷 | 執行角色 | 兩者都能執行的工作 |
| --- | --- | --- | --- |
| `athena` | 工單與流程安排、估算與排序、依委託整合 Git 變更 | [`nike`](../nike/README.md) | 核對進度與缺口，依資料計算工時、週期與等待時間 |
| `zeus` | 共用原則、例外效力與專業責任 | [`clio`](../clio/README.md) | 整理會議紀錄、架構決策沿革與版本變更摘要 |
| `zeus` | 所有專案技術文件與 Wiki 的內容、結構和一致性 | [`calliope`](../calliope/README.md) | 撰寫規格、API 文件、測試計畫、維運手冊和 Wiki，依版本核對內容 |
| `apollo` | 蒐集使用者故事、釐清意圖、判斷需求、驗收情境與變更影響 | [`pythia`](../pythia/README.md) | 查找需求證據、整理來源和衝突 |
| `artemis` | 篩選標準、做法取捨與適用性 | [`orion`](../orion/README.md) | 在指定範圍找程式或文章範例，標出來源 |
| `hephaestus` | 程式架構、資料契約、正確性、除錯、效能與程式審查 | [`talos`](../talos/README.md) | 實作、修復、重構、格式調整、建置、依賴升級與撰寫遷移程式 |
| `aphrodite` | 設計系統、易用性、使用流程與無障礙標準 | [`aglaia`](../aglaia/README.md) | 實作元件、樣式、版面與局部互動，核對多語和無障礙呈現 |
| `hera` | 測試策略、探索性測試、涵蓋範圍與通過標準 | [`argus`](../argus/README.md) | 重現問題、撰寫與執行測試、本機效能量測、排查偶發失敗 |
| `ares` | 資料保護、權限設計、供應鏈風險與修補標準 | [`phobos`](../phobos/README.md) | 依清單比對既有防護設定和檢查證據 |
| `poseidon` | 環境架構、CI/CD、部署、容量與觀測、事故應變與維護通知 | [`triton`](../triton/README.md) | 查核環境狀態，依計畫修改流程、部署腳本與 IaC，依授權部署、查驗與隔離還原演練 |
| `dionysus` | 質疑既有假設、重新思考問題，說明各方向的前提與取捨 | [`silenus`](../silenus/README.md) | 依題目與限制列出候選構想 |
| `hermes` | 公關與品牌口徑、危機溝通、社群回饋、行銷企劃與成效判讀 | [`iris`](../iris/README.md) | 依確認原稿整理格式與預覽，依明確授權發送到指定目的地並核對結果 |

執行角色的命名借用神話意象，例如[歷史繆思 Clio 與史詩繆思 Calliope](https://www.clevelandart.org/print/art/2003.6)。表中的配對代表專案分工。無論使用哪個角色，實際發布、推送或變更線上環境都需符合使用者的授權。

例如團隊決議搜尋要忽略大小寫。Clio 記下何時、為何採納，並保留尚未決定的重音符號處理方式。Zeus [維護共用原則](../zeus/skills/actions/define-rules/SKILL.md)並[檢查 Wiki](../zeus/skills/actions/govern-wiki/SKILL.md) 哪些頁面過時。Calliope 示範如何用 `python` 找到《Python 入門》。操作方式已確認時，Zeus 也能直接更新教學。
