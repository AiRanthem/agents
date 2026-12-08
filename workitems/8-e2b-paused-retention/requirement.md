# 将暂停沙箱保留期迁移到 E2B 标准协议

OpenKruise Agents 已能通过 Kruise 扩展设置沙箱暂停后的保留期。用户要求按 [openkruise/agents#1299](https://github.com/openkruise/agents/issues/1299) 提供 E2B 标准接口，使调用方通过 E2B SDK 创建和更新保留期，并读取回收时间。

E2B 设计覆盖由 E2B API 认领或克隆交付的沙箱，包括老版 E2B 管理的交付。管理员绕过 E2B 直接创建的 Sandbox CR 由原生 Sandbox 契约管理。

## 研发范围与验收

- `POST /v2/sandboxes` 接受 `pausedRetentionSeconds`，有效整数范围为 `3600` 至 `3153600000` 秒，非法值返回 `400`。
- 新版 Manager 认领或克隆交付的沙箱支持 `PUT /sandboxes/{sandboxID}/paused-retention`。运行中设置在下一次暂停时生效，已暂停时从更新请求的时间重新计算。成功返回 `204`，遵守既有鉴权及归属规则。对已获授权、存活且状态稳定的老格式沙箱，该接口返回 `409`。
- 详情和列表始终包含 `pausedRetentionSeconds` 和 `expiresAt`，各字段分别返回能确认的值或 JSON `null`。旧扩展设置的有效非整秒保留期在 `pausedRetentionSeconds` 中向上取整，`expiresAt` 返回实际截止。用指定版本的 E2B Python 和 JS SDK 验收。新交付的沙箱按 SDK 公开的字段读回真实值。缺少完整策略的老沙箱须能正常查询详情和列表，E2B API 在详情中省略整个 `lifecycle`，无需推算动作。
- 现有 Kruise 创建 metadata、暂停请求头和已持久化策略继续生效。按[项目约束](../../AGENTS.md)，默认及显式移除保留期使用底层 100 年 `forever` 期限。
- 在新版 Sandbox 中，Manager 以中立的保留策略传递时长，sandboxcr 将其保存为 Sandbox 注解。手动、运行超时或空闲探针发起暂停后，从本轮暂停完成 condition 的转换时间起算保留期。完成时无需专为保留期再写 CR。
- 新交付进入暂停时撤销本轮 E2B 运行期限。Controller 集中判断绝对删除时间和本轮暂停保留期限，任一到期即可删除。
- 运行中 PUT 只保存供下轮暂停使用的策略。成功进入暂停时撤销本轮 E2B 运行超时。已暂停续期成功后，基于旧截止的删除不得生效。新格式沙箱恢复给用户使用后，上轮暂停期限失效；流量唤醒后的运行时长与探针任务补时按已确认的决定单独验收。
- 老版 E2B 管理的沙箱沿用既有的暂停、恢复、运行超时调整、探针与流量唤醒及延迟调谐行为。旧格式双期限都已到时按[存量仲裁规则](spec.md#存量与升级)处理。存量对象迁移工具、迁移文档及迁移验收均已移出交付范围。手动修改 Sandbox CR 不在兼容范围内。

本轮交付工作项设计修订。独立评审、实现和源码交付另行记录。

## 补充需求（2026-12-03）｜Gateway 流量唤醒与自动续期

工作项 8 一并承接 IM 自动唤醒项目工作项 1 的生命周期需求。Gateway 流量唤醒已暂停的 Sandbox 后，应按生命周期配置设置本轮运行期限及到期动作，与工作项 8 共用同一套规则。[IM 工作项 1 原始需求](https://github.com/AiRanthem/agents/blob/18bd407ad35c28b3a4fe703d19151540874a093d/workitems/1-gateway-wakeup-lifecycle/requirement.md)

已开启流量自动唤醒的计时 Sandbox 支持按实际流量自动续期。Gateway 复用本次交付保存的运行时长 `RunFor`。创建时可通过 metadata 的 `e2b.agents.kruise.io/auto-renew-threshold` 以百分比字符串设置续期阈值；省略时取 `RunFor` 的 50%。当剩余运行时间大于零且小于该阈值时，经 Gateway 准入的新请求或双向非空数据可以触发续期，尝试将运行截止延长至本次流量时刻加 `RunFor`。空闲连接不触发续期；暂停后的保留期沿用上文需求。[IM 工作项 1 的流量场景来源](https://github.com/AiRanthem/agents/blob/18bd407ad35c28b3a4fe703d19151540874a093d/workitems/1-gateway-wakeup-lifecycle/spec.md)

## 切片特别要求

- 工作项 8 整体紧急。以提高合入效率为目标，从第一片起就可以适当扩大范围。依赖紧密的改动可以合在同一个 PR，只要该片能独立合入和验收。常规 500～1000 行作为参考。
- 提高 Gateway 流量续期的交付优先级。选片时优先安排续期及其必要前置，按真实依赖尽早合入。第一片的范围按其可独立交付的行为确定，续期可以随合适的后续切片交付。

完整 diff 保留在工作项 8 的开发树中，按上述要求切成多个 PR 逐步合入。

## 补充决定（2026-12-08）｜升级、恢复和保留期更新

- 新格式沙箱临时唤醒升级仍属原暂停周期。升级成功、取消或临时 Pod 消失，均沿用原有效保留截止。升级进行中到期也允许回收。
- 新格式沙箱的普通恢复等进入 `Running` 后再执行已到期的 `PauseTime`。恢复期间独立的 `ShutdownTime` 到期仍可回收。
- 并发保留期 PUT 各按自己的请求接收时间计算，最后成功写入的值生效。[v26 批准记录](decision.md#v26-设计批准)
