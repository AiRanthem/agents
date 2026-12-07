# 工作项 9 的设计决定

2026-12-04，用户对会话中“是否批准这份整体设计？”答复“批准。”。审批对象为[正式设计 v1](spec.md)，由用户与 Codex 共同设计。

- 采用 Manager 独立 Record CR 协调 E2B 请求，保留现有同步 Claim、Clone、配额准入及后处理路径。此前讨论过的 SandboxClaim 扩展和提交前预留配额随架构调整退出本项设计。[为什么不使用 SandboxClaim](records/why-not-sandboxclaim.md)
- Record 每轮只创建一次。Manager 管占用和回收，具体 Infra 管关联与查询，E2B API 管鉴权、响应和 75 秒错误映射。保护期内同团队原 owner 可以重试，admin 不支持此功能。
- 成功时从关联 Sandbox 重建响应。启用流量鉴权时重签 JWT；已确认删除返回 404，暂时缺少证据按结果未知处理。
- 用户确认“后台按照容量删除 Record 是一个兜底操作，只是为了保护集群”。24 小时默认保护期和最大记录数采用控制器全局配置。超限允许继续创建，控制器可提前删除任意最老记录，去重保证随该轮保护结束。
- 用户明确后处理完成前的资源可见性“与现在的功能对齐即可。这个问题后续单独解决”。本工作项不增加完成标记或额外 Sandbox Patch。

这是首次整案批准。旧记录的 v1～v4 是先前发布的讨论稿，可从 Git 历史追溯（最后一稿 `af39c2a`）。

2026-12-04，Qoder 在本轮独立只读会话中对正式设计 v1 的评审结论为 pass，未修改设计正文。用户随后要求“把评审结果写回需求9的记录，更新为可实现状态并提交推送。”，授权登记[本轮评审](records/design-review.md)及可实现状态，不构成源码实施、发布或人工验收授权。

## Lease 与 Redis 选型取舍

2026-12-07，用户在 Lease 方案讨论中决定接受 informer 的同步窗口。Lease 候选方案使用缓存处理已命中的 key，省去每次重试额外调用 Kubernetes `Create` 或 `Get` 的开销。

旧 Lease 到期或被容量淘汰后，其他副本可能已用同一个 key 创建同名的新 Lease，而接收重试的副本还未处理到删除和新建事件。如果旧 Sandbox 仍可见，重试可能沿用旧 Lease 的 UID，返回上一轮的 Sandbox。该情况须同时遇到同名重建和副本缓存滞后，实际发生率尚未测量。[v1 评审记录里的同类场景](records/design-review.md)

后续 Redis 方案若在请求路径直接读写负责该 key 的主节点，就没有 Manager 本地 informer 的这一同步窗口。将这个一致性差异与 API Server 请求成本一起作为选型依据，采用 Lease 时在对外文档中说明此限制。[Redis 复制机制](https://redis.io/docs/latest/operate/oss_and_stack/management/replication/)

本节记录 Lease 候选方案中已确认的单项取舍。[正式设计 v1](spec.md)及其独立评审仍以原验收口径为准，Lease 修订待整体确认。
