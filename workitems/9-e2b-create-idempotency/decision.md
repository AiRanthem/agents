# 工作项 9 的设计决定

## 当前决定

2026-12-16，用户确认首版用单条 Lease，不引入 Redis、额外 Secret 或分片 Lease；选择“以当前状态为准”，并接受不保存原始失败响应。用户要求仅在开启短 ID 时受理幂等 key，随后确认保留期内未记录成功的匹配重试直接按首次占用后的 75 秒分流，不再为安全失败重新授予执行权。

用户在过度设计检查后回复“可以”，接受首版使用具体 Lease 实现、以可选的成功短 ID 表示状态、固定 24 小时和 75 秒，以及同名但身份不符采用普通 503。随后，在说明下一步为写回现有工作项后回复“继续，你推进，我去吃饭”，授权登记[整案 v6](https://github.com/AiRanthem/agents/blob/3b6bcd9357bef9c4f536f2221598a9160a188c99/workitems/9-e2b-create-idempotency/spec.md)。这次确认不涵盖独立评审、源码实现、验收或发布。

2026-12-17，用户在收到 v6 独立评审结论及最小修正建议后回复“改”，授权按四项发现修订设计；未另行确认整版 v7，也未授权源码实施或发布。原有功能取舍保留，修订条件和验收见[当时的 v7](https://github.com/AiRanthem/agents/blob/47fbd345416bf0678bc9b37efa9607aec71e5dad/workitems/9-e2b-create-idempotency/spec.md)。

2026-12-17，用户在 v7 复审后明确要求只修订短 ID 恢复和 24 小时回收，选择最简单的方式，保留单 Lease 和现有分层，不改源码。按此登记[当时的 v8](https://github.com/AiRanthem/agents/blob/d9fed77f9c5d065cccf3eaea23751cd8f56c7395/workitems/9-e2b-create-idempotency/spec.md)。

2026-12-17，用户明确“一切以存储的状态来”：key 存在即已有记录，不存在即无记录；“用过但记录丢了”不在首版需求内。用户要求继续推进。[v9](https://github.com/AiRanthem/agents/blob/caaf4e8229d1b26ffae4f0bd23417865623350d4/workitems/9-e2b-create-idempotency/spec.md)以当前存储状态决定轮次，不按历史状态拦截；保留不可把缓存未命中或存储故障认作无记录、只有确认占用成功才建箱的规则。

2026-12-17，用户要求按自查建议优化并再次申请复审。[当时的 v10](https://github.com/AiRanthem/agents/blob/896a06711f51a6871aaa09a941633036a13fc00f/workitems/9-e2b-create-idempotency/spec.md)明确以 `creationTimestamp` 而非实际提交时刻计算 24 小时，仅保留正常时钟余量与条件回收；原子占用不依赖预查，并明确配额拒绝时缓存不能用于确认的应答。

2026-12-17，用户在了解 v10 复审中的提前回收反例后明确“不考虑时钟差”。[v11](spec.md)不再为节点间时钟差设余量、校验或验收。24 小时仍以存储创建时间起算，回收仍验证 Lease UID 和版本。v10 结论保留。

2026-12-17，用户在收到 [v11 独立设计评审](context.md#2026-12-17-v11-独立设计评审)通过的结论和两项非阻塞验收建议后，回复“批准”，确认[已评审的 v11 整案](https://github.com/AiRanthem/agents/blob/e92847b8ed08f638f2769ab6bb83cf5c51dc0e64/workitems/9-e2b-create-idempotency/spec.md)。设计已可实施，待实现授权。

- E2B 负责准入、占用及响应；用短 ID 查询原实例，沿用现有状态和令牌能力，接受暂时不可查的 404 及传播窗口。只保存短 ID，不保存 Sandbox Kubernetes UID；对象身份与观察细节仍封装在后端。
- 去掉 v5 对 Sandbox 待交付／已交付状态、无 key 创建、读接口、待交付回收和配置热加载的扩展。保留原子占用、有前提的成功写入和自然到期回收。
- 上游要求原响应重放及明确安全失败后的再次尝试。本项接受成功返回当前状态、不重放失败、保留期内同 key 永不重新执行三项差异。

## 历史批准与评审

之前的 [v5 设计](https://github.com/AiRanthem/agents/blob/d0fce6972e03fe1ee6d7511c2e2ec4488a22c5d9/workitems/9-e2b-create-idempotency/spec.md) 和[批准记录](https://github.com/AiRanthem/agents/blob/d0fce6972e03fe1ee6d7511c2e2ec4488a22c5d9/workitems/9-e2b-create-idempotency/decision.md)保留在 Git。v5 末轮实现评审及验证按原目标记录，不延伸为 v6 的评审或验收。

2026-12-07，Qoder 在本轮独立只读会话中对正式设计 v3 的评审结论为 pass，未修改设计正文。用户随后要求“登记 implementable”，授权登记[本轮评审](records/design-review-v3.md)及可实现状态；该登记不构成源码实施、发布或人工验收授权。

2026-12-07，用户在确认改用 Lease、撞名策略、旧缓存窗口和紧急删除后回复“接受”，对应[正式设计 v2](https://github.com/AiRanthem/agents/blob/9e8029e8fa57b621b97c880cbcb79dd779e913ff/workitems/9-e2b-create-idempotency/spec.md)。独立 Astra 审查结论为 changes-required，见 [v2 审查报告](records/design-review-v2.md)。当时有效的完整决定保留在 [v2 批准记录](https://github.com/AiRanthem/agents/blob/9e8029e8fa57b621b97c880cbcb79dd779e913ff/workitems/9-e2b-create-idempotency/decision.md)。

2026-12-04，用户批准[正式设计 v1](https://github.com/AiRanthem/agents/blob/9037fa77c8fe1add7bb547fc88f6ecadac081abe/workitems/9-e2b-create-idempotency/spec.md)。Qoder 在独立只读会话评审 v1 并给出 pass，用户随后授权登记和推送该结果。[v1 评审报告](records/design-review.md)对应独立 Record CR 设计。
