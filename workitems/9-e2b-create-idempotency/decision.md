# 工作项 9 的设计决定

2026-12-07，用户明确决定把占用存储改用 Lease。在收到整案修订并确认紧急删除操作后，用户回复“接受”。本次批准对应[正式设计 v2](spec.md)，作者为用户与 Codex。

- Manager 用一条内置 Lease 占用一个 `(team, key)`，首次成功才执行原有同步 Claim 或 Clone。保留按关联 Sandbox 当前状态重建响应、75 秒未知结果判断和既有后处理可见性，完整响应重放与安全失败后用原 key 再发起创建属于对外兼容性差异。
- 用户确认实际哈希碰撞时返回 503，提示更换幂等 key，并用概率估算说明取舍。缓存只用于快速处理原文相同的命中。`APIReader.Get` 仅用于同名创建返回 `AlreadyExists` 后按名确认。
- 用户接受旧 Lease 回收、同名新 Lease 创建后的 informer 同步窗口。缓存滞后的副本可能返回上一轮结果，以换取常见重试无需额外读写 API Server。后续直接读写 Redis 主节点的方案可避开此类窗口，作为选型依据。实际发生率尚未测量。
- 继续使用 24 小时默认保护期和容量软上限。用户接受按完整团队名和 key 重新定位 Lease、核对原文，并用 UID 与版本前提紧急删除。删除结束该轮占用，进行中的创建和现有 Sandbox 保持独立。

## 历史批准与评审

2026-12-04，用户批准[正式设计 v1](https://github.com/AiRanthem/agents/blob/9037fa77c8fe1add7bb547fc88f6ecadac081abe/workitems/9-e2b-create-idempotency/spec.md)。Qoder 在独立只读会话评审 v1 并给出 pass，用户随后授权登记和推送该结果。[v1 评审报告](records/design-review.md)对应独立 Record CR 设计。v2 的 Lease 存储、碰撞响应、缓存窗口和紧急删除由本轮独立评审判断。
