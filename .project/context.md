# OKA 日常开源开发

本项目用于持续记录和管理 OpenKruise Agents 的日常开源开发需求，关联 OKAWorkspace，共享主工作区的业务背景、仓库约定和 Python 环境。

初始需求来自用户：当前的 sandbox-gateway 支持流量自动唤醒，但是没有调整 shutdownTime/pauseTime。需要优化这个问题。

原工作项 `1-gateway-wakeup-lifecycle` 于 2026-11-03 迁入“IM 自动唤醒”项目。用户于 2026-12-04 确认由本项目工作项 8 承接其需求，原项结项，旧工作树及未提交改动已清理。本项目继续保留原编号 1。[原工作项结项记录](https://github.com/AiRanthem/agents/commit/18bd407ad35c28b3a4fe703d19151540874a093d)

## 工作项状态（最近更新于 2026-12-16）

| 工作项 | 当前进展 |
| --- | --- |
| [5-sandbox-manager-cancel-source](../workitems/5-sandbox-manager-cancel-source/context.md) | 变基后的未提交实现保留在本地，已登记当前基线和内容指纹。待核对当前快照的验证结果、独立复审和人工验收。 |
| [6-e2b-metadata-filter](../workitems/6-e2b-metadata-filter/context.md) | [PR #1291](https://github.com/openkruise/agents/pull/1291) 开放，GitHub 检查通过，Tide 待合并。工作树保留供跟进，独立实现审查和人工验收待完成。 |
| [7-checkpoint-retry-and-auto-pause](../workitems/7-checkpoint-retry-and-auto-pause/context.md) | 用户确认 v9 热修审查通过，定向测试通过，已创建内部合并请求，待合入及人工验收。 |
| [8-e2b-paused-retention](../workitems/8-e2b-paused-retention/context.md) | v27 计划分七片交付。第 2 片的工作树已移除，保留本地快照和完整开发树。待首片 [PR #1341](https://github.com/openkruise/agents/pull/1341) 合入上游 `master` 后重新提取第 2 片。 |
| [9-e2b-create-idempotency](../workitems/9-e2b-create-idempotency/context.md) | Issue #1129 按 v5 实现。无可返回结果时以 75 秒为界返回 409 或 422。[末轮独立评审](../workitems/9-e2b-create-idempotency/records/implementation-review-v5-2.md)要求修改，已修正并本地验证。按用户要求停止，修正后未再评审。源码在本地工作树，未人工验收或交付。 |
| [91-e2b-create-idempotency-proposal](../workitems/91-e2b-create-idempotency-proposal/context.md) | 用户已取消。英文 proposal 已更新到 v3 并通过独立内容评审，[PR #1322](https://github.com/openkruise/agents/pull/1322) 已关闭且未合并。本地工作树及分支已移除，保留远端源分支供恢复。 |
| [B-peer-config-hot-reload](../workitems/B-peer-config-hot-reload/context.md) | 设计 v6 已获用户批准，用户明确不要求后续增量评审；v6 未经独立设计评审。v1 至 v5 的独立评审结论均为 `changes-required`（报告 `records/design-review-v1.md` 至 `v5.md`）。v6 写明线上 peer 保护由 Manager chart 的两个 peer 开关决定，route sync 开启而开关为假时 controller 永久明文；controller 的三项线上改动在 KDM meta-cluster 模板，只记录为外部依赖。源码实现未开始，待实现授权。 |

## 待跟进的评审问题

原工作项 4 的完整请求头日志问题仍开放。原评审发现 `pkg/proxy/ext_proc.go` 在相应日志级别记录完整请求头，现场日志尚未核验。[原审查报告](https://github.com/AiRanthem/agents/blob/cfbf66f1be1200d37395e4a00daf07e2ed6644ea/workitems/4-sandbox-api-config-secret-wait/records/code-review.md)
