# 工作项 9 的设计决定

## 当前决定

2026-12-07，用户收到包括 30 分钟待交付期限在内的整案摘要后回复“批准”。批准对象为[正式设计 v3](https://github.com/AiRanthem/agents/blob/b425d57f2bce71c10c04f5a5af99dbad6376191d/workitems/9-e2b-create-idempotency/spec.md)，作者为用户与 Codex。

2026-12-16，用户在得知旧请求（包括无 key 的 Clone）可能受影响后，明确选择“接受 400，保留筛选隔离，并明确升级说明（推荐）”。[正式设计 v4](https://github.com/AiRanthem/agents/blob/7d7b783d26a3d7e8fbdeb90660c58021a9f913c9/workitems/9-e2b-create-idempotency/spec.md) 在 v3 基础上补充该兼容性决定。启用 Sandbox 标签筛选时，最终标签会使待交付或已交付实例脱离管理范围的 Claim 和 Clone，在绑定或创建 Sandbox 前拒绝。其余决定沿用 v3。

2026-12-16，用户先选择根据活跃证据区分重试响应，随后要求“是否超过 75 秒无脑返回 422 更简单？选择更简单的方法”。[正式设计 v5](spec.md) 采用最新决定。原调用方和参数匹配、查询正常但暂无可返回的交付结果时，统一按 Lease 年龄返回 409 或 422。

- 通用创建幂等留在 Manager。Lease 按 `(group, key)` 命名，E2B 使用规范 team 作为 group。沿用完整摘要、原文校验、`AlreadyExists` 后的按名直读和确认撞名后的换 key 提示。
- 每个成功的新 Claim 和 Clone 多一次 Sandbox 完成写入，包括不带 key 的请求。完成记录供幂等成功重试和 E2B List、Describe、Connect 判断是否已交付。首次创建必要步骤完成后才能返回 201，HTTP 回包各自发送。网络策略编排下沉到 Manager 单独交付，是启用该交付边界的前置条件。
- 同 key 的 Create 重试在暂无可返回结果时，未满 75 秒返回 409，满 75 秒起返回 422。正在执行、等待就绪和已删除的情况都适用。后来能确认成功交付时可以返回 201。一次 Lease 占用只授予一轮创建执行权。
- Lease 默认保留 24 小时，各副本按对象记录自行判定到期，主副本延迟物理删除以覆盖正常时钟偏差。自动回收以自然到期为准。紧急删除保留核对原文和删除前提，人工提前删除后的旧缓存窗口作为已知限制记录。
- 未交付 Sandbox 默认 30 分钟后由主 Manager 回收。到期配置由 Config Secret 热加载，创建时取值。完成写入和回收用资源身份与版本前提保护。

## 历史批准与评审

2026-12-07，Qoder 在本轮独立只读会话中对正式设计 v3 的评审结论为 pass，未修改设计正文。用户随后要求“登记 implementable”，授权登记[本轮评审](records/design-review-v3.md)及可实现状态；该登记不构成源码实施、发布或人工验收授权。

2026-12-07，用户在确认改用 Lease、撞名策略、旧缓存窗口和紧急删除后回复“接受”，对应[正式设计 v2](https://github.com/AiRanthem/agents/blob/9e8029e8fa57b621b97c880cbcb79dd779e913ff/workitems/9-e2b-create-idempotency/spec.md)。独立 Astra 审查结论为 changes-required，见 [v2 审查报告](records/design-review-v2.md)。当时有效的完整决定保留在 [v2 批准记录](https://github.com/AiRanthem/agents/blob/9e8029e8fa57b621b97c880cbcb79dd779e913ff/workitems/9-e2b-create-idempotency/decision.md)。

2026-12-04，用户批准[正式设计 v1](https://github.com/AiRanthem/agents/blob/9037fa77c8fe1add7bb547fc88f6ecadac081abe/workitems/9-e2b-create-idempotency/spec.md)。Qoder 在独立只读会话评审 v1 并给出 pass，用户随后授权登记和推送该结果。[v1 评审报告](records/design-review.md)对应独立 Record CR 设计。
