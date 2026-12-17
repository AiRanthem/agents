# 2026-12-17 v11 独立设计评审

**通过。** 设计作者为用户和 Qoder。[评审原文](https://github.com/AiRanthem/agents/blob/7ecc178e70ce7e771e36f02a65d944fb3ea8ad3d/workitems/9-e2b-create-idempotency/context.md#2026-12-17-v11-独立设计评审)

Codex 独立主审完整核对了 [v11 需求与设计](https://github.com/AiRanthem/agents/tree/e92847b8ed08f638f2769ab6bb83cf5c51dc0e64/workitems/9-e2b-create-idempotency)和源码基线 `ee698860865b8ffb9cf0b439d5efe9fd78886c47`。与 [v10](https://github.com/AiRanthem/agents/blob/896a06711f51a6871aaa09a941633036a13fc00f/workitems/9-e2b-create-idempotency/spec.md) 相比，用户明确排除节点间时钟差，删除回收余量及对应验收。v10 的提前回收反例依赖该偏差，超出本版范围，历史评审结论保留。v8、v9 未经独立评审。

四条[创建路由](https://github.com/openkruise/agents/blob/ee698860865b8ffb9cf0b439d5efe9fd78886c47/pkg/servers/e2b/routes.go#L49-L53)共用鉴权和处理函数。匹配须使用调用方提交的参数及扩展，在解析卷、模板和检查点依赖前处理重试。现有 [Claim 和 Clone](https://github.com/openkruise/agents/blob/ee698860865b8ffb9cf0b439d5efe9fd78886c47/pkg/sandbox-manager/api.go#L128-L226) 均可在必要后处理成功后再登记短 ID。独立专项审查员 `identity`（GPT-6.2 Sol，xhigh）核查了短 ID、归属和凭据，主审复核采用。满足不复用前提时，可按原调用方和短 ID [查询](https://github.com/openkruise/agents/blob/ee698860865b8ffb9cf0b439d5efe9fd78886c47/pkg/sandbox-manager/api.go#L252-L294)，仅在实例启用流量认证时[重签 JWT](https://github.com/openkruise/agents/blob/ee698860865b8ffb9cf0b439d5efe9fd78886c47/pkg/sandbox-manager/traffic_token.go#L273-L288)。已核对 [E2B 创建协议](https://github.com/e2b-dev/E2B/blob/main/spec/openapi.yml#L5362-L5381)及用户接受的兼容差异。

已核对 Lease 占用、结果提交不明、条件回收、配额、代理和客户端日志保护及升级边界。按 24 小时到期时的规则枚举回收读取与删除、迟到的旧删除、原请求写入及两个新请求占用的 360 种顺序，未见同轮重复授权或旧写覆盖新轮次。这是设计推演，未运行 v11 代码或集群验证。旧 v5 工作树原地保留，其验证不适用于 v11。

两项低优先级验收建议，不阻塞设计通过。

- **成功登记传播。** 按[查询结果和后续观察规则](../spec.md#已有记录的响应)判断。若副本 A 在第 75 秒前刚写入短 ID，副本 B 的 [Lease 缓存](https://github.com/kubernetes/client-go/blob/v0.37.2/tools/cache/shared_informer.go#L61-L80)仍只有占用记录，B 在第 75 秒可暂答 422。[Python SDK](https://github.com/e2b-dev/E2B/blob/ee355b765ac0e884fbeaa69e4b44f4c7c58ed6b1/packages/python-sdk/e2b/retry.py#L62-L80) 收到 `Should-Retry: false` 会停止自动重试。建议覆盖同步后用原 key 再查返回原实例，全程只建一次。
- **配额临界值。** [配额准入更新用量](https://github.com/kubernetes/apiserver/blob/v0.37.3/pkg/admission/plugin/resourcequota/controller.go#L274-L303)发生在[存储检查同名冲突](https://github.com/kubernetes/apiserver/blob/v0.37.3/pkg/registry/generic/registry/store.go#L572-L598)之前。同名并发 Create 即使最终返回 `AlreadyExists`，也可能暂占配额，让其他新 key 提前收到 503。建议容量验证包含缓存未命中的并发重试和用量重新同步。
