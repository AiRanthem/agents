# 将暂停沙箱保留期迁移到 E2B 标准协议

OpenKruise Agents 已能通过 Kruise 扩展设置沙箱暂停后的保留期。用户要求按 [openkruise/agents#1299](https://github.com/openkruise/agents/issues/1299) 提供 E2B 标准接口，使调用方通过 E2B SDK 创建和更新保留期，并读取回收时间。

E2B 设计覆盖由 E2B API 认领或克隆交付的沙箱，包括老版 E2B 管理的交付。管理员绕过 E2B 直接创建的 Sandbox CR 由原生 Sandbox 契约管理。

## 研发范围与验收

- `POST /v2/sandboxes` 接受 `pausedRetentionSeconds`，有效整数范围为 `3600` 至 `3153600000` 秒，非法值返回 `400`。
- `PUT /sandboxes/{sandboxID}/paused-retention` 支持设置或移除保留期。对运行中的沙箱，新设置在下一次暂停时生效；对已暂停的沙箱，从更新请求的时间重新计算。成功返回 `204`，遵守既有鉴权及沙箱归属规则。
- 详情和列表始终返回可为 `null` 的 `pausedRetentionSeconds` 和 `expiresAt`。旧扩展设置的有效非整秒保留期在 `pausedRetentionSeconds` 中向上取整，`expiresAt` 返回实际截止。用指定版本 E2B Python SDK 和 JS SDK 验证新旧沙箱可查询，设置和到期时间能从相应的 SDK 对象读取。
- 现有 Kruise 创建 metadata、暂停请求头和已持久化策略继续生效。按[项目约束](../../AGENTS.md)，默认及显式移除保留期使用底层 100 年 `forever` 期限。
- 在新版 Sandbox 中，Manager 以中立的保留策略传递时长，sandboxcr 将其保存为 Sandbox 注解。手动、运行超时或空闲探针发起暂停后，从本轮暂停完成 condition 的转换时间起算保留期。完成时无需专为保留期再写 CR。
- 新交付进入暂停时撤销本轮 E2B 运行期限。Controller 集中判断绝对删除时间和本轮暂停保留期限，任一到期即可删除。
- 运行中 PUT 只保存供下轮暂停使用的策略。成功进入暂停时撤销本轮 E2B 运行超时。已暂停续期成功后，基于旧截止的删除不得生效。新格式恢复后，上轮暂停期限失效；流量唤醒后的运行时长与探针任务补时按已确认的决定单独验收。
- 存量兼容只覆盖老版 E2B 管理的沙箱，包括暂停、续期、探针及流量唤醒、升级中断后的延迟调谐。手动修改 Sandbox CR 不在兼容范围内。旧格式双期限都已到时按[存量仲裁规则](spec.md#存量与升级)处理。

本轮交付工作项设计修订。独立评审、实现和源码交付另行记录。
