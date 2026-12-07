---
design_version: 2
design_status: review-pending
---

# E2B Sandbox 创建幂等 · 正式设计 v2

## 摘要

- Manager 用一条内置 Kubernetes Lease 占用一个 `(team, key)`。每轮只有确认创建 Lease 成功的请求才能启动建箱。
- 同 key 的常见重试从 informer 找占用记录，按 Lease UID 查询关联 Sandbox 并重建响应。Lease 同名重建后，缓存滞后的副本可能短时间返回上一轮的结果。
- Lease 默认保留 24 小时，容量压力下可提前回收。紧急删除同样结束这一轮保护，运维须先核对原文，再带 UID 和资源版本前提删除。

## 背景

客户端可能在服务端已经开始创建 Sandbox 后丢失响应。普通团队可以用 `Sandbox.create(template="base", idempotency_key="order-42")` 发起创建，再用同一个 key 安全重试。一次占用至多启动一轮现有同步创建流程，覆盖模板 Claim 和检查点 Clone，并沿用各自的分配尝试、配额准入、网络配置和失败清理。

Lease 已提供同名创建裁决、对象 UID 和创建时间，足以承载一次写入的占用记录。Manager 在普通重试中用 informer 降低 API Server 请求量，代价是接受回收后的同步窗口。[Kubernetes Lease API](https://kubernetes.io/docs/reference/kubernetes-api/coordination/lease-v1/)

## 设计终态

### 入口与职责

`POST /v2/sandboxes`、`POST /sandboxes` 及其 `/kruise/api` 别名共用同一 key 空间。省略 Header 的请求沿用普通创建。携带 `Idempotency-Key` 时，E2B 沿用服务就绪检查和鉴权。Header 只能有一个值，由 1～255 个小写 ASCII 字母、数字或连字符组成。空值、多值或非法格式返回 400。普通团队可以使用该功能，admin 使用时返回 403，关闭鉴权时的匿名身份和按现有规则归入 admin 的旧凭据也适用此限制。

| 边界 | 职责 |
| --- | --- |
| E2B API | 解析 Header 和请求参数，确定调用方与参数匹配语义，映射 Manager 的结果和重试提示。 |
| Manager | 按规范团队名和 key 原子占用 Lease，核对原文、首次 API key ID 和参数摘要，管理保护期与回收。 |
| Infra | 在 Claim、Clone 原有的绑定或创建写入中关联可选的 `recordID`，并提供按该标识查询 `infra.Sandbox` 的能力。具体 Infra 将观察结果映射为中立状态。 |

### 存储、占用与关联

每个 `(team, key)` 对应一条 `coordination.k8s.io/v1` Lease。承接同一部署创建流量的 Manager 副本使用同一个 Kubernetes 集群和专用命名空间。对幂等 Lease 新增的删除权限限定在该命名空间，Lease 使用专用名称前缀和用途标签供回收筛选。跨副本保护要求所有承接创建请求的 Manager 都识别该 Header 并共享此占用范围。

Lease 名称由规范团队名和 key 的无歧义编码计算完整 SHA‑256 后得出。Annotations 只保存团队名、key 原文、首次 API key ID 和参数摘要。`metadata.uid` 是本轮 `recordID`，`metadata.creationTimestamp` 是占用时间。占用记录每轮一次 Create、一次 Delete。对外错误和日志使用脱敏信息，完整 key 由具备专用命名空间读取权限的主体核对。

Manager 先查 informer。命中且团队与 key 原文相符时直接处理该记录，无需为此次重试读写 API Server 上的 Lease。未命中或缓存中的原文不同，尝试一次同名 `Create`。只有确认 `Create` 成功的一方取得建箱执行权。写入结果不明时，本次请求返回服务错误，已写入的 Lease 按正常规则保留和回收。

只有 `Create` 返回 `AlreadyExists` 时，Manager 才通过 `APIReader.Get` 按名读取当前 Lease。读取失败、对象已回收或记录缺少必要字段时返回普通 503。只有确认当前同名 Lease 保存的团队名或 key 原文不同时，返回碰撞专用的 503 和 `Should-Retry: false`，提示本次请求未启动建箱，请用另一个 `Idempotency-Key`。原 Lease 继续受保护。按均匀分布估算，同时保留 1 万个不同 `(team, key)` 时，任意两组完整 SHA‑256 摘要撞名的概率约为 4.3 × 10⁻⁷⁰。对外文档说明该概率假设和恢复方式。

原文相符时先检查首次 API key ID，再比较摘要。摘要涵盖创建接口识别且影响创建的参数，包括来源 ID 和创建扩展。等价 JSON 对象的字段顺序、路由别名、追踪 ID 以及服务端本次生成的值均不影响匹配。两项校验通过后查询 Infra，来源模板或检查点后来是否存在不影响此查询。

在 sandboxcr 中，`recordID` 随原有的 Sandbox 绑定或创建写入建立关联。重试按索引查询对应实例，继续遵守现有的资源身份、owner 和可见性规则。其他 Infra 可在各自后端建立并查询同样的联系，Lease 的读写由 Manager 负责。

### 匹配重试的响应

| 观察到的事实 | 调用方得到的结果 |
| --- | --- |
| 同团队其他 API key ID 命中 | 403，响应保护原请求参数、实例和令牌。 |
| 原调用方使用不同参数 | 409，`idempotency_request_mismatch`，`Should-Retry: false`。 |
| Infra 找到按现有规则可返回的关联 Sandbox | 201，根据当前信息重建响应。envd token 沿用已有读取方式。流量鉴权开启时按既有策略重签 Gateway JWT，返回相应到期时间，旧 JWT 保留原有效期。 |
| Infra 明确报告仍在创建 | 409，`idempotency_in_progress`，`Should-Retry: true`。 |
| Infra 报告创建结果未知 | 从 Lease 创建起，不足 75 秒返回上述进行中 409，达到或超过 75 秒返回 422，`idempotency_outcome_unknown`，`Should-Retry: false`。 |
| 能确认关联 Sandbox 已删除 | 404，`Should-Retry: false`。消息说明，在这轮 key 保护仍有效时，应使用新 key 发起独立创建。 |
| 查询后端暂不可用 | 503，保留占用，本次重试结束。 |

75 秒只用于重试时解释未知结果。首次请求仍返回现有创建流程的实际业务结果。仅持有 Lease 或查不到 Sandbox 时，只有获得明确的删除证据才能返回 404。重试沿用现有 Sandbox 可见性判断，因而可能在部分后处理完成前看到实例。

本设计提供同一轮的请求去重和当前状态查询。E2B 上游另要求重放首次已完成的状态码和响应体，并允许明确可安全重试的失败在保留期内用原 key 再尝试一次。这两项属于对外需说明的兼容性差异。[E2B OpenAPI](https://github.com/e2b-dev/E2B/blob/main/spec/openapi.yml#L5084-L5098)

### 回收、紧急删除与选型取舍

保护期和 `maxRecords` 由部署全局配置。默认自 Lease 创建起保护 24 小时，重试不续期。主副本按 informer 中 Lease 的创建时间处理到期记录。超过容量软上限时仍接收新 key，从最老的记录开始回收。已成功提交但缓存尚未观察到的删除计入回收结果，避免重复按同一批已删除记录计算积压。自动删除使用 UID 和 `resourceVersion` 前提。

紧急删除一个 key 时，运维使用已知的规范团队名和 key 计算 Lease 名称，读取对象并核对 annotations 中的两项原文，再带上读取到的 UID 和 `resourceVersion` 删除。如果同名对象已经换成新一轮，删除前提会失败，需以当前对象重新核对。自动回收或紧急删除都只结束该轮幂等保护，原 Sandbox 和进行中的创建继续按各自生命周期运行。之后相同 key 可以取得新一轮占用。[Kubernetes 删除前提](https://kubernetes.io/docs/reference/kubernetes-api/definitions/preconditions-v1-meta/)

旧 Lease 到期、容量淘汰或被人工删除后，其他副本可能已建立同名新 Lease，而处理请求的副本仍看到旧缓存。用户接受这段窗口内按旧 Lease 查询的结果，旧 Sandbox 仍可返回时可能拿到上一轮的实例。这个缓存命中路径只有查询权限，即使缓存滞后也不会授予建箱执行权。对外和运维文档说明这一限制，实际发生率尚未测量。后续 Redis 方案若直接读写负责该 key 的主节点，可避开 Manager 本地 informer 的这类窗口。将这个差异和 API Server 请求成本一起作为选型依据。[Redis 复制机制](https://redis.io/docs/latest/operate/oss_and_stack/management/replication/)

### 验收场景

- 两个副本同时收到同团队、同 key 的创建，只启动一次创建流程。重试途经路由别名可查到已占用记录，其他团队可以独立使用相同 key。
- 原调用方将来源模板改成检查点时得到参数冲突，换同团队其他凭据则得到 403。从检查点首次创建也适用同样的去重规则。
- 已占用但结果未知时，第 5 秒重试得到 409，第 75 秒仍未知得到 422。若 Infra 明确知道仍在创建，则继续返回 409。后来可见时可以返回 201。
- 同名 Lease 的原文确实不同，新的请求得到要求换 key 的专用 503，已占用的请求仍能查询自己的 Sandbox。缓存里的原文差异本身不足以判定碰撞。
- 回收旧 Lease 后同名重建，使用旧 UID 和版本的删除提交失败。若重试命中缓存中尚未移除的旧 Lease，可返回上一轮结果，且该重试不启动建箱。缓存观察到新 Lease 后，重试按新 UID 查询。
- 容量软上限假设为 10,000 时，Manager 可以接受第 10,001 个新 key，后台回收最老记录。人工删除同样只结束目标占用，之后同一个 key 可以取得新一轮占用。
