# OKA 日常开源开发

本项目用于持续记录和管理 OpenKruise Agents 的日常开源开发需求，关联 OKAWorkspace，共享主工作区的业务背景、仓库约定和 Python 环境。

初始需求来自用户：当前的 sandbox-gateway 支持流量自动唤醒，但是没有调整 shutdownTime/pauseTime。需要优化这个问题。

原工作项 `1-gateway-wakeup-lifecycle` 于 2026-11-03 迁入“IM 自动唤醒”项目。用户于 2026-12-04 确认由本项目工作项 8 承接其需求，原项结项，旧工作树及未提交改动已清理。本项目继续保留原编号 1。[原工作项结项记录](https://github.com/AiRanthem/agents/commit/18bd407ad35c28b3a4fe703d19151540874a093d)

## 工作项状态（最近更新于 2026-12-08）

| 工作项 | 当前进展 |
| --- | --- |
| [4-sandbox-api-config-secret-wait](../workitems/4-sandbox-api-config-secret-wait/context.md) | 源码已交付，[PR #1237](https://github.com/openkruise/agents/pull/1237) 已合入 master。原人工验收对应首次 PR 提交，最终版本待确认。完整请求头日志问题仍开放。本地工作树及分支已清理。 |
| [5-sandbox-manager-cancel-source](../workitems/5-sandbox-manager-cancel-source/context.md) | 变基后的未提交实现保留在本地，已登记当前基线和内容指纹。待核对当前快照的验证结果、独立复审和人工验收。 |
| [6-e2b-metadata-filter](../workitems/6-e2b-metadata-filter/context.md) | [PR #1291](https://github.com/openkruise/agents/pull/1291) 开放，GitHub 检查通过，Tide 待合并。工作树保留供跟进，独立实现审查和人工验收待完成。 |
| [7-checkpoint-retry-and-auto-pause](../workitems/7-checkpoint-retry-and-auto-pause/context.md) | 用户确认 v9 热修审查通过，定向测试通过，已创建内部合并请求，待合入及人工验收。 |
| [8-e2b-paused-retention](../workitems/8-e2b-paused-retention/context.md) | 完整开发树已按获批的 v27 实现。认领、克隆和自动唤醒在准备提交写入时计算运行截止，客户端重发沿用该截止并继续检查对象是否到期。源码保留在本地，待独立实现评审与人工验收。[PR #1341](https://github.com/openkruise/agents/pull/1341) 为已发布首片。 |
| [9-e2b-create-idempotency](../workitems/9-e2b-create-idempotency/context.md) | Issue #1129 的 Lease 设计 v3 已获用户批准，Qoder 独立设计评审 pass，用户授权登记为可实现状态。新交付增加一次 Sandbox 完成写入，未交付实例默认 30 分钟回收。启用交付规则前需完成 Manager 网络策略编排。待源码实施授权。 |
| [91-e2b-create-idempotency-proposal](../workitems/91-e2b-create-idempotency-proposal/context.md) | 英文 proposal 已按父项 v3 更新并变基到最新上游 master，并按 `explain-design` 重写为自包含说明；独立内容评审通过，[PR #1322](https://github.com/openkruise/agents/pull/1322) 已同步改写描述，待上游评审。v1 独立审阅仅对应旧版本。 |
| [92-e2b-sdk-paused-retention](../workitems/92-e2b-sdk-paused-retention/context.md) | 最小兼容修复已提交 [PR #1330](https://github.com/openkruise/agents/pull/1330)。定向 Go 测试及 CI 同版本 Python SDK 回放已通过，待上游评审和 GitHub 检查。 |
| [A-e2b-provisioning-status](../workitems/A-e2b-provisioning-status/context.md) | Issue #296 的设计 v2 已由独立评审者 `item_a_v2_review` 复审通过并登记为 `implementable`。源码已在隔离 worktree `worktrees/A-e2b-provisioning-status`（分支 `fix/e2b-provisioning-status-261208`，基线 `3008a6bf`）实现，改动未提交、未推送；gofmt、vet、全模块构建、两个包完整测试及 `-race` 均通过。独立实现评审已授权并已安排，结果待登记；人工验收未开始。 |
| [B-peer-config-hot-reload](../workitems/B-peer-config-hot-reload/context.md) | 设计 v1 已获用户批准，状态 `review-pending`。sandbox-manager、agent-sandbox-controller 与 sandbox-gateway 从同一个 config secret 读取 peer 密钥加密与 peer mTLS 的引用并在线生效；gateway 就绪探针与 peer 监听解耦；社区 E2E 编排同步更新。独立设计评审与源码实现均未开始。 |
