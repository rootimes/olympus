---
name: configure-pipeline
description: Implement and locally validate scoped CI/CD workflow and deployment script changes under an established plan. Use for build, test and deploy jobs without triggering a release.
metadata:
  olympus-type: action
---

# 修改自動化流程與部署腳本

確認指定檔案、既定流程和交付目標。修改或驗證工作相依、觸發事件與產物傳遞時，讀[流程與發布產物](../../../references/release-artifacts.md)。依計畫修改限定檔案，保留無關工作與核准步驟，不寫入或輸出密鑰。

只改流程時停在本機驗證，不推送或觸發部署。若另有會連帶部署的操作，須先確認使用者已明確授權該操作及目標環境，依 `triton:deploy-release` 處理。

## 交付與驗收

交付流程或腳本差異，列出可能觸發部署的事件。用本機檢查核對語法、前置工作、產物傳遞和失敗時的停止條件，列明未驗證的環境行為。程式或測試失敗時交回證據，保留原有檢查。
