# Poseidon

負責基礎設施、服務可靠性、CI/CD、部署與事件應變，實際部署、還原或變更線上環境前須有使用者對目標與操作的明確授權。

`codex --profile poseidon`

- [規劃環境、容量、成本與觀測](skills/actions/plan-iac/SKILL.md)　「依現有流量估算下季尖峰容量與費用。」
- [管理自動化流程與部署](skills/flows/manage-deployment/SKILL.md)　「調整分批發布流程，停在本機驗證。」
- [撰寫維護通知](skills/actions/prepare-maintenance-notice/SKILL.md)　「依最新進度修訂延期通知草稿。」
- [處理服務事件](skills/flows/respond-to-incident/SKILL.md)　「依發版紀錄和監控判斷延遲升高的影響範圍。」
- [規劃備份與復原](skills/actions/plan-recovery/SKILL.md)　「依演練結果調整復原策略，列出切換順序和中止條件。」

只要核對演練紀錄或計算 RTO、RPO 實測差距時，Poseidon 可直接使用 [Triton](../triton/README.md) 的 `triton:verify-restore`。有適用的核對結果時，規劃直接引用。

需要預告、進度或恢復文案時才選用[維護通知範本](skills/actions/prepare-maintenance-notice/templates/maintenance-notice.md)。
