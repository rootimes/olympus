---
name: integrate-changes
description: Inspect Git history and working changes, scope a commit, resolve merge conflicts, prepare or verify pull requests.
metadata:
  olympus-type: action
---

# 整合版本與變更

1. 確認儲存庫、分支、比較基準與要求的操作。依[Git 檢查方式](references/git.md)區分已提交、已暫存、工作區與未追蹤項目。只問進度或是否提交時，核對指定改動後停止。
2. 整合前保留既有修改與暫存內容。依兩端意圖解決衝突，產生檔由來源重建。無法分離他人改動或釐清衝突時保留現況並回報影響。
3. 核對最終差異、敏感資料、遺留衝突與測試。獨立審查由未參與實作的人完成。
4. 提交、推送、開 PR 與合併各依授權執行。先確認目標和部署影響，部署交給 Poseidon。回讀提交、PR 或檢查結果，列出剩餘變更與無法驗證的部分。
