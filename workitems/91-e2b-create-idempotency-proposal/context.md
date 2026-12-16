# 单独提交 proposal 评审 · 上下文

2026-12-16，用户要求取消本子项并关闭 [PR #1322](https://github.com/openkruise/agents/pull/1322)。GitHub 已确认 PR 关闭且未合并。父项 9 的上游 [Issue #1129](https://github.com/openkruise/agents/issues/1129) 仍开放。

同日，按用户要求移除工作树 `worktrees/91-e2b-create-idempotency-proposal` 和本地分支 `doc/e2b-create-idempotency-proposal-261204`。清理前确认工作树无未提交改动，清理后确认目录、Git 工作树登记和本地分支均已移除。远端 `git@github.com:AiRanthem/agents.git` 的 `refs/heads/doc/e2b-create-idempotency-proposal-261204` 已回读，仍指向 PR 关闭时的源提交 `cbad3fd466338ad3b5e0be2f19697914ea7be1d5`，可从该引用恢复。

2026-12-04，用户要求给需求 9 新建子需求，用 `explain-design` 将已经完成的设计写成 proposal，先单独提交 PR 评审。

文档依据为父项[正式设计 v1](https://github.com/AiRanthem/agents/blob/9037fa77c8fe1add7bb547fc88f6ecadac081abe/workitems/9-e2b-create-idempotency/spec.md)、[v1 用户批准记录](https://github.com/AiRanthem/agents/blob/9037fa77c8fe1add7bb547fc88f6ecadac081abe/workitems/9-e2b-create-idempotency/decision.md)和 [Qoder 独立设计评审](../9-e2b-create-idempotency/records/design-review.md)。[父项现行设计](../9-e2b-create-idempotency/spec.md)已修订为 v3；本子项的 proposal 已于 2026-12-07 更新为 v3。

## 文档与审查

Codex 用 `explain-design` 编写英文 proposal `docs/proposals/20261204-e2b-create-idempotency.md`。文档说明保护期内的去重、关联实例与重试响应、调用者身份限制和容量淘汰，并交代与 Issue #1129 所述原响应重放的兼容性差异。

2026-12-04，独立 Codex 审查会话 `proposal_review`（GPT-6.2 Astra，high）先单独阅读英文文档，再按 `explain-design` 和 OpenKruise Agents 的 `code-review` 检查基线 `e607a483c021fbb2ae4249743f13c07065a0a10f` 到提交 `a85412fdf6a478cc73eb14e65af66f7c294a71c1` 的完整差异。审查核对父项正式设计 v1、Issue #1129 和 E2B OpenAPI，Critical 0，Warning 0。可选建议是更显式说明首次调用仍返回普通创建结果，现有表述已通过审查。文档元数据及 `git diff --check` 核验通过。

## 提交评审

工作树 `worktrees/91-e2b-create-idempotency-proposal` 从当日刷新并核验的 `upstream/master` 创建。分支 `doc/e2b-create-idempotency-proposal-261204` 已推送到 `AiRanthem/agents` 并设置跟踪，远端分支与上述审查提交一致。

[PR #1322](https://github.com/openkruise/agents/pull/1322) 于 2026-12-04 提交至 `openkruise/agents:master`，仅包含该英文 proposal，关联 Issue #1129。

## v3 更新

2026-12-07，按[父项正式设计 v3](../9-e2b-create-idempotency/spec.md)更新英文 proposal，并把 PR 描述改写为当前设计。分支从 `e607a483c021fbb2ae4249743f13c07065a0a10f` 变基到刷新并核验的 `upstream/master` 提交 `0ab2c8a0a655234f11726cd31822458964da2bd4`；变基后原提交为 `25d801650`，更新提交为 `4eb6e8c5d573a9ee1c9e08b4607342b4d3009021`。上游 `e607a483..0ab2c8a0a` 对创建、交付和可见性路径只有 Clone 指标与错误处理归一化、响应字段新增等改动，未改变 proposal 的假设。

proposal 现在描述 Lease 占用、Sandbox 交付完成写入、409／422 结果、24 小时保留与 30 分钟待交付回收，并新增 "The cost and benefit of the delivery-completion write" 一节：说明一次 PATCH 的写入量（带 key 冷启动或 Clone 9→10，热领取 11→12）、为何 Ready、绑定标记和 Lease 都不能替代完成记录，以及替代方案的成本比较。PR #1322 已更新到该提交，描述同步改写。v1 的独立内容审阅仍对应旧版本。

2026-12-07 补充：按 `explain-design` 技能重写 proposal，使其成为面向不熟悉仓库读者的自包含说明，保留 v3 设计契约与成本收益论证。独立子代理先独立阅读草稿，再对照 v3 设计、决定与基线 `e607a483` 源码核对，发现 5 项 material（网络策略前置的角色表述、完成标记与 Lease 的因果归属、后续轮次绝对化、Issue #1129 许可无据、SHA‑256 概率条件）和 2 项 stylistic；修订后复核全部解决，未发现新 material 问题。英文文档更新提交为 `cbad3fd466338ad3b5e0be2f19697914ea7be1d5`，PR #1322 描述同步修正。该内容评审针对说明文的可读性与忠实性，不等于独立设计评审。
