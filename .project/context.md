# OKA 日常开源开发

本项目用于持续记录和管理 OpenKruise Agents 的日常开源开发需求，关联 OKAWorkspace，共享主工作区的业务背景、仓库约定和 Python 环境。

初始需求来自用户：当前的 sandbox-gateway 支持流量自动唤醒，但是没有调整 shutdownTime/pauseTime。需要优化这个问题。

原工作项 `1-gateway-wakeup-lifecycle` 已按用户要求于 2026-11-03 迁入“IM 自动唤醒”项目，工作项记录与包含未提交代码的工作树一并迁移，保持既有状态；其已发布编号保留，不重新分配。

迁移目标：`/Users/sophon/Workspace/OKAWorkspace/projects/im-auto-wakeup/workitems/1-gateway-wakeup-lifecycle`；代码工作树位于目标项目的 `worktrees/1-gateway-wakeup-lifecycle`。迁移前记录可从本项目提交 `4939ae96e463dbf8064a752cc32853fb85a2034a` 恢复。

## 工作项状态（2026-12-01 核对）

| 工作项 | 当前进展 |
| --- | --- |
| [2-sandboxset-create-consistency](../workitems/2-sandboxset-create-consistency/context.md) | 用户已确认完成，[PR #1207](https://github.com/openkruise/agents/pull/1207) 已合入 master，本地工作树及分支已清理。 |
| [3-sandboxset-test-latency](../workitems/3-sandboxset-test-latency/context.md) | 修复第 2 项引入的耗时回归。用户已确认关闭，[PR #1208](https://github.com/openkruise/agents/pull/1208) 已合入 master，CI 单测步骤由 21 分 45 秒降至 14 分 44 秒。本地工作树及分支已清理。 |
| [4-sandbox-api-config-secret-wait](../workitems/4-sandbox-api-config-secret-wait/context.md) | 源码已交付，[PR #1237](https://github.com/openkruise/agents/pull/1237) 已合入 master。原人工验收对应首次 PR 提交，最终版本待确认。完整请求头日志问题仍开放。本地工作树及分支已清理。 |
| [5-sandbox-manager-cancel-source](../workitems/5-sandbox-manager-cancel-source/context.md) | 变基后的未提交实现保留在本地，已登记当前基线和内容指纹。待核对当前快照的验证结果、独立复审和人工验收。 |
| [6-e2b-metadata-filter](../workitems/6-e2b-metadata-filter/context.md) | [PR #1291](https://github.com/openkruise/agents/pull/1291) 开放，GitHub 检查通过，Tide 待合并。工作树保留供跟进，独立实现审查和人工验收待完成。 |
| [7-checkpoint-retry-and-auto-pause](../workitems/7-checkpoint-retry-and-auto-pause/context.md) | v9 已按用户要求收敛为 ACS 创建拒绝和 common control 终态两处热修。内部工作树保留未提交源码，定向测试通过，待独立评审及人工验收。 |
| [8-e2b-paused-retention](../workitems/8-e2b-paused-retention/context.md) | 用户已明确 E2B 设计只覆盖由 E2B 交付的沙箱。v17 候选已明确新版运行截止和无旧保留键时的自动暂停规则，待确认和独立复审。唤醒后运行时长单独验收。源码工作树保留 v11 实现。[v16 评审](../workitems/8-e2b-paused-retention/records/design-review.md#工作项-8-设计-v16-独立评审) · [Issue #1299](https://github.com/openkruise/agents/issues/1299) 仍开放。 |
