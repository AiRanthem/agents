# 用户决定

2026-12-04，用户要求为 sandbox-manager 的 E2B 接口设计 Issue #1129 的幂等 key 功能。同日用户在设计讨论中明确以下决定。

1. 选择方案 A。团队内按 key 去重，仅最初 API key ID 可重放；同团队换凭据命中时返回 403。
2. API 层接入 E2B Header。带 Header 的调用先查询幂等创建信息，再按需调用幂等创建，依据成功或错误构造协议响应。
3. Manager 在 `ClaimSandboxOptions` 中增加含 Key、Team、保护期限的中立 `IdempotencyPolicy`。Infra 提供“获取幂等创建信息”和“幂等创建”两项标准能力，具体实现返回幂等状态和成功时的 Sandbox。
4. sandboxcr 通过创建 SandboxClaim 领取实例，在 Claim 自身 annotation 保存参数 hash，以 Claim TTL 承载保护期限。同名并发创建报错，由查询方根据 Claim 状态计算结果。

v2 据此替换 v1 的 Redis 建议。重放精度、带 key 的检查点 Clone、期限细节及完整交付能力仍在讨论。上述决定已确认，整体设计待批准。
