---
name: check-environment
description: Read existing metrics, traces, logs, configuration and resource usage to report service health, drift or changes against an established baseline.
metadata:
  olympus-type: action
---

# 唯讀查核環境狀態

確認環境、服務和時間範圍。僅使用指定的既有健康檢查結果、監控與日誌或已授權的唯讀查詢。比對服務讀值、部署時間或設定漂移時，讀[環境證據與基準](../../../references/environment-evidence.md)。

不判定根因，不改告警、重啟、部署或自行修復。

## 交付與驗收

依既定門檻或基準回報差異，附時間、時區、來源與缺口，隱去憑證及個資。沒有門檻時報實際讀值，資料或樣本不足時標明無法判斷。
