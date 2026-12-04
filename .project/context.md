# OKA 日常开源开发

本项目用于持续记录和管理 OpenKruise Agents 的日常开源开发需求，关联 OKAWorkspace，共享主工作区的业务背景、仓库约定和 Python 环境。

初始需求来自用户：当前的 sandbox-gateway 支持流量自动唤醒，但是没有调整 shutdownTime/pauseTime。需要优化这个问题。

原工作项 `1-gateway-wakeup-lifecycle` 已按用户要求于 2026-11-03 迁入“IM 自动唤醒”项目，工作项记录与包含未提交代码的工作树一并迁移，保持既有状态；其已发布编号保留，不重新分配。

迁移目标：`/Users/sophon/Workspace/OKAWorkspace/projects/im-auto-wakeup/workitems/1-gateway-wakeup-lifecycle`；代码工作树位于目标项目的 `worktrees/1-gateway-wakeup-lifecycle`。迁移前记录可从本项目提交 `4939ae96e463dbf8064a752cc32853fb85a2034a` 恢复。

## 工作项状态（最近更新于 2026-12-04）

| 工作项 | 当前进展 |
| --- | --- |
| [2-sandboxset-create-consistency](../workitems/2-sandboxset-create-consistency/context.md) | 用户已确认完成，[PR #1207](https://github.com/openkruise/agents/pull/1207) 已合入 master，本地工作树及分支已清理。 |
| [3-sandboxset-test-latency](../workitems/3-sandboxset-test-latency/context.md) | 修复第 2 项引入的耗时回归。用户已确认关闭，[PR #1208](https://github.com/openkruise/agents/pull/1208) 已合入 master，CI 单测步骤由 21 分 45 秒降至 14 分 44 秒。本地工作树及分支已清理。 |
| [4-sandbox-api-config-secret-wait](../workitems/4-sandbox-api-config-secret-wait/context.md) | 源码已交付，[PR #1237](https://github.com/openkruise/agents/pull/1237) 已合入 master。原人工验收对应首次 PR 提交，最终版本待确认。完整请求头日志问题仍开放。本地工作树及分支已清理。 |
| [5-sandbox-manager-cancel-source](../workitems/5-sandbox-manager-cancel-source/context.md) | 变基后的未提交实现保留在本地，已登记当前基线和内容指纹。待核对当前快照的验证结果、独立复审和人工验收。 |
| [6-e2b-metadata-filter](../workitems/6-e2b-metadata-filter/context.md) | [PR #1291](https://github.com/openkruise/agents/pull/1291) 开放，GitHub 检查通过，Tide 待合并。工作树保留供跟进，独立实现审查和人工验收待完成。 |
| [7-checkpoint-retry-and-auto-pause](../workitems/7-checkpoint-retry-and-auto-pause/context.md) | 用户确认 v9 热修审查通过，定向测试通过，已创建内部合并请求，待合入及人工验收。 |
| [8-e2b-paused-retention](../workitems/8-e2b-paused-retention/context.md) | v25 已修复写入重发跨期、恢复中到期暂停及升级取消的期限问题。最终三项受影响路径定向复核通过，26 个包、定向竞态和固定 SDK 回放通过。临时 Pod 消失且未留下运行证据时的保留期取舍待用户确认。真实集群和人工验收待完成。 |
| [9-e2b-create-idempotency](../workitems/9-e2b-create-idempotency/context.md) | Issue #1129 正式设计 v1 已获用户批准。Manager 单次写入独立 Record CR，Infra 关联实例，E2B 动态重建响应。待独立设计评审。 |
