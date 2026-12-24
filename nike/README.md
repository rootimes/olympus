# Nike

Nike 只讀取提供的交付證據，回報缺口與數據。排程和結案由 Athena 決定。

Athena 按需調用，通常無須單獨啟動。

- [核對進度](skills/actions/check-delivery/SKILL.md)　「依這份驗收清單，列出還缺哪些證據。」
- [計算交付指標](skills/actions/measure-delivery/SKILL.md)　「用這批紀錄計算上月的審查等待中位數。」

需要比對時間窗、樣本和排除條件時，查閱[指標定義與 CSV 範例](skills/actions/measure-delivery/references/metrics.md)。
