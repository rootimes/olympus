# Triton

由 Poseidon 按需調用，通常無須單獨啟動，依既定計畫查核環境或執行授權操作，遇到未決取捨交回委託者。

- [唯讀查核環境](skills/actions/check-environment/SKILL.md)　「比較這兩個時段的錯誤率與樣本量。」
- [修改自動化流程與部署腳本](skills/actions/configure-pipeline/SKILL.md)　「依計畫調整建置相依順序，只做本機驗證。」
- [執行基礎設施變更](skills/actions/execute-iac/SKILL.md)　「修改測試環境的副本數設定，先列出預計影響。」
- [部署與查驗指定版本](skills/actions/deploy-release/SKILL.md)　「將指定版本部署至測試環境並核對生效版本。」
- [核對隔離還原演練](skills/actions/verify-restore/SKILL.md)　「依現有演練紀錄計算 RTO、RPO 實測差距，不做還原。」

需要比較環境讀值、設定或版本時才讀[環境證據與基準](references/environment-evidence.md)。
