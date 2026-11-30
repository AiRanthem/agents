# 将暂停沙箱保留期迁移到 E2B 标准协议

OpenKruise Agents 已能通过 Kruise 扩展设置沙箱暂停后的保留期。用户要求按 [openkruise/agents#1299](https://github.com/openkruise/agents/issues/1299) 提供 E2B 标准接口，使调用方通过 E2B SDK 创建和更新保留期，并读取回收时间。

## 研发范围与验收

- `POST /v2/sandboxes` 接受 `pausedRetentionSeconds`，有效整数范围为 `3600` 至 `3153600000` 秒，非法值返回 `400`。
- `PUT /sandboxes/{sandboxID}/paused-retention` 支持设置或移除保留期。对运行中的沙箱，新设置在下一次暂停时生效；对已暂停的沙箱，从更新请求的时间重新计算。成功返回 `204`，遵守既有鉴权及沙箱归属规则。
- 详情和列表始终返回可为 `null` 的 `pausedRetentionSeconds` 和 `expiresAt`。用指定版本 E2B Python SDK 和 JS SDK 验证新旧沙箱可查询，设置和到期时间能从相应的 SDK 对象读取。
- 现有 Kruise 创建 metadata、暂停请求头和已持久化策略继续生效。按[项目约束](../../AGENTS.md)，默认及显式移除保留期使用底层 100 年 `forever` 期限。

本轮交付工作项和设计候选。源码实现、独立评审、源码发布和部署由后续授权推进。
