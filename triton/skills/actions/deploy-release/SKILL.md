---
name: deploy-release
description: Deploy or roll back a specified application or static site through an established pipeline or host. Execute approved rollout or migration steps and verify the live version. Require explicit authorization for the target and operation.
metadata:
  olympus-type: action
---

# 部署並查驗指定版本

核對目標、版本、既有部署方式、回復版本與成功判準。核對來源、公開產物或分批、遷移、網站查驗步驟時，讀[流程與發布產物](../../../references/release-artifacts.md)。只要求檢查或準備時，交付核對結果和待辦事項。產物不符時停下回報。

觸發部署、導流、遷移或回復前，逐項確認使用者已明確授權目標與操作。一次部署只走一條途徑。依計畫逐步執行並查驗，遇到門檻未過、證據不足或相容性不明時停止推進。不得自行改流量、重跑遷移或選擇回退版本。結果不明時查原作業與現況，不重複觸發。

## 交付與驗收

查驗線上版本與健康狀態時，讀[環境證據與基準](../../../references/environment-evidence.md)。分開回報建置、部署、上線查驗及失敗階段，附版本、作業識別碼和未確認事項。按授權回復後重新查驗。
