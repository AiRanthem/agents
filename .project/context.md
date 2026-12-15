# OKA 日常开源开发

本项目用于持续记录和管理 OpenKruise Agents 的日常开源开发需求，关联 OKAWorkspace，共享主工作区的业务背景、仓库约定和 Python 环境。

初始需求来自用户：当前的 sandbox-gateway 支持流量自动唤醒，但是没有调整 shutdownTime/pauseTime。需要优化这个问题。

原工作项 `1-gateway-wakeup-lifecycle` 于 2026-11-03 迁入“IM 自动唤醒”项目。用户于 2026-12-04 确认由本项目工作项 8 承接其需求，原项结项，旧工作树及未提交改动已清理。本项目继续保留原编号 1。[原工作项结项记录](https://github.com/AiRanthem/agents/commit/18bd407ad35c28b3a4fe703d19151540874a093d)

## 工作项状态（最近更新于 2026-12-15）

| 工作项 | 当前进展 |
| --- | --- |
| [2-e2b-snapshot-create-latency](../workitems/2-e2b-snapshot-create-latency/context.md) | 用户确认完成。[PR #1390](https://github.com/openkruise/agents/pull/1390) 已合入上游 `master`（`9bf6415e`），[Issue #1386](https://github.com/openkruise/agents/issues/1386) 已关闭。本地工作树和分支已清理，原提交可从远端源分支恢复。 |
| [3-e2b-unit-test-speed](../workitems/3-e2b-unit-test-speed/context.md) | [单 agent 独立复审通过](../workitems/3-e2b-unit-test-speed/context.md#独立实现复审)。主包中位数 13.896 秒，达到 20 秒目标。共享测试设施有一项非阻塞建议。源码未提交，待人工验收。 |
| [4-sandbox-api-config-secret-wait](../workitems/4-sandbox-api-config-secret-wait/context.md) | 源码已交付，[PR #1237](https://github.com/openkruise/agents/pull/1237) 已合入 master。原人工验收对应首次 PR 提交，最终版本待确认。完整请求头日志问题仍开放。本地工作树及分支已清理。 |
| [5-sandbox-manager-cancel-source](../workitems/5-sandbox-manager-cancel-source/context.md) | 变基后的未提交实现保留在本地，已登记当前基线和内容指纹。待核对当前快照的验证结果、独立复审和人工验收。 |
| [6-e2b-metadata-filter](../workitems/6-e2b-metadata-filter/context.md) | [PR #1291](https://github.com/openkruise/agents/pull/1291) 开放，GitHub 检查通过，Tide 待合并。工作树保留供跟进，独立实现审查和人工验收待完成。 |
| [7-checkpoint-retry-and-auto-pause](../workitems/7-checkpoint-retry-and-auto-pause/context.md) | 用户确认 v9 热修审查通过，定向测试通过，已创建内部合并请求，待合入及人工验收。 |
| [8-e2b-paused-retention](../workitems/8-e2b-paused-retention/context.md) | v27 计划分七片交付。第 2 片的工作树已移除，保留本地快照和完整开发树。待首片 [PR #1341](https://github.com/openkruise/agents/pull/1341) 合入上游 `master` 后重新提取第 2 片。 |
| [9-e2b-create-idempotency](../workitems/9-e2b-create-idempotency/context.md) | Issue #1129 的 Lease 设计 v3 已获用户批准，Qoder 独立设计评审 pass，用户授权登记为可实现状态。新交付增加一次 Sandbox 完成写入，未交付实例默认 30 分钟回收。启用交付规则前需完成 Manager 网络策略编排。待源码实施授权。 |
| [91-e2b-create-idempotency-proposal](../workitems/91-e2b-create-idempotency-proposal/context.md) | 英文 proposal 已按父项 v3 更新并变基到最新上游 master，并按 `explain-design` 重写为自包含说明；独立内容评审通过，[PR #1322](https://github.com/openkruise/agents/pull/1322) 已同步改写描述，待上游评审。v1 独立审阅仅对应旧版本。 |
| [92-e2b-sdk-paused-retention](../workitems/92-e2b-sdk-paused-retention/context.md) | 最小兼容修复已提交 [PR #1330](https://github.com/openkruise/agents/pull/1330)。定向 Go 测试及 CI 同版本 Python SDK 回放已通过，待上游评审和 GitHub 检查。 |
| [A-e2b-provisioning-status](../workitems/A-e2b-provisioning-status/context.md) | Issue #296 的实现已提交并变基到最新上游 `master`（基线 `08a9f63c`），提交 `b71a4009e` 已推送到 `airanthem`。[PR #1346](https://github.com/openkruise/agents/pull/1346) 开放，正文写明 `fixes #296`。变基后 gofmt、vet、全模块构建和相关包完整测试通过。独立实现评审只覆盖 8 文件阶段，最终实现未经独立评审；人工验收未开始，待上游评审。 |
| [B-peer-config-hot-reload](../workitems/B-peer-config-hot-reload/context.md) | 设计 v6 已获用户批准，用户明确不要求后续增量评审；v6 未经独立设计评审。v1 至 v5 的独立评审结论均为 `changes-required`（报告 `records/design-review-v1.md` 至 `v5.md`）。v6 写明线上 peer 保护由 Manager chart 的两个 peer 开关决定，route sync 开启而开关为假时 controller 永久明文；controller 的三项线上改动在 KDM meta-cluster 模板，只记录为外部依赖。源码实现未开始，待实现授权。 |
