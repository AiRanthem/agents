---
design_version: 5
design_status: review-pending
---

# E2B Sandbox 创建幂等 · 正式设计 v5

## 目标

当客户端收不到创建响应时，同一身份可以用原 key 继续查询，在一轮占用期间最多启动一轮同步 Claim 或 Clone。新交付的 Sandbox 在初始化、挂载和请求要求的网络策略资源创建等必要步骤成功后统一发布。幂等重试、List 和 Connect 使用同一份交付完成记录。

## 入口与分层

`POST /v2/sandboxes`、`POST /sandboxes` 及其 `/kruise/api` 别名共用创建 key 空间。E2B 沿用就绪检查和鉴权。可选的 `Idempotency-Key` Header 必须只有一个值，由 1～255 个小写 ASCII 字母、数字或连字符组成。空值、多值或非法格式返回 400。普通团队可以使用该 Header。admin、归入 admin 的旧凭据及关闭鉴权时的匿名身份携带该 Header 返回 403。省略 Header 时直接走同一套交付流程。

| 边界 | 职责 |
| --- | --- |
| E2B API | 解释 Header、调用方和创建参数，将规范团队名作为 `group`，映射 Manager 结果及重试提示。 |
| Manager | 以协议无关的 `group` 和 key 裁决占用，编排创建及交付，管理 Lease 和待交付实例的回收。 |
| Infra | 在原有绑定或创建写入中登记待交付信息，按指定的 Sandbox 身份记录完成、读取关联结果并执行有删除前提的回收。对上暴露协议无关的结果。 |
| Sandbox Controller | 按 Sandbox 生命周期契约调谐 Pod 和生命周期状态。 |

Manager 的创建成功边界包含请求要求的网络策略资源创建。现有 E2B 路径在 Manager 返回后还会创建 `TrafficPolicy`，失败时清理 Sandbox。将这段编排移到 Manager 单独交付，并作为启用本设计交付标记和可见性规则的前置条件。完成记录以策略资源成功创建为准，网关及网络控制面仍按各自的同步机制处理实际流量。 [现有网络策略后处理](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/create.go#L217-L234) · [策略资源写入](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/infra/sandboxcr/network.go#L169-L199)

## Lease 占用

承接同一部署创建流量的 Manager 副本都执行这套占用规则，并共享一个 Kubernetes 集群及专用命名空间。每个 `(group, key)` 对应一条内置 `coordination.k8s.io/v1` Lease，名称由无歧义编码后的二元组计算完整 SHA‑256 得出。Annotations 保存 group、key 原文、原调用方的 API key ID、参数摘要和创建时生效的保留时长。`metadata.uid` 是本轮标识，`metadata.creationTimestamp` 是占用时间。Lease 使用专用名称前缀及用途标签，新增删除权限限定在该命名空间。运维以专用命名空间的读取权限核对原文，对外响应和 API、代理日志对幂等记录信息脱敏。正常情况下每轮一次 Create，回收时一次 Delete。 [Kubernetes Lease API](https://kubernetes.io/docs/reference/kubernetes-api/coordination/lease-v1/)

Manager 先查 informer。缓存中的原文相符且记录有效时，处理该记录。未命中、已到期或原文不同则尝试一次同名 Create。只有确认 Create 成功的一方可以启动建箱。写入结果不明时返回服务错误，若 Lease 已写入则按正常期限保留。

仅在 Create 返回 `AlreadyExists` 时，才通过 `APIReader.Get` 按名读取当前 Lease。读取失败、对象已回收或必要字段缺失时返回普通 503。当前对象已到期并等待回收时，返回可重试的 503。确认当前有效的同名 Lease 保存了不同的 group 或 key 原文时，返回碰撞专用的 503 和 `Should-Retry: false`，提示本次请求尚未启动建箱，可以换另一个 key。原 Lease 继续保护其对应请求。假定摘要均匀分布，同时持有 1 万个不同二元组时，任意两组完整 SHA‑256 撞名的概率约为 4.3 × 10⁻⁷⁰。对外文档说明该估算及恢复方式。

原文相符时，先检查原调用方，再比较参数摘要。摘要涵盖创建接口识别且影响创建的参数，包括来源和创建扩展。路由别名、等价 JSON 的字段顺序、追踪 ID 和本次生成的服务端值按同一请求处理。校验通过后按当前轮次查询结果，首次所用模板或检查点后来消失时仍可查询。

## Sandbox 交付完成

Manager 发起新交付时计算本次创建的待交付截止时间，同时遵守调用方取消及更短的显式创建超时。现有绑定或创建写入一并标记待交付并保存截止时间，带 key 时附上本轮 Lease UID。所有新 Claim 和 Clone 都用这个边界，包括不带 key 的请求。已交付的存量实例沿用原有识别规则。Sandbox Controller 的生命周期状态仍用于判断当前运行健康。

启用 `--sandbox-label-selector` 时，Claim 和 Clone 写入后的待交付和已交付实例都必须匹配本部署的筛选条件。若最终标签不匹配，在配额准入和 Sandbox 绑定或创建写入前返回 400，不放宽缓存隔离。带 key 时仍沿用原有 Lease 占用规则。

**升级影响**　此限制也适用于无 key 请求。升级前需核对旧调用的标签。例如部署只管理 `env=prod` 时，热领取不得把标签改为 `env=dev`。Clone 不自动继承来源的普通标签，若缺少该标签，需在创建请求的 metadata 中提供 `"label:env": "prod"`。未启用筛选的部署不增加这一限制。

同一轮沿用现有的分配、配额准入、内部重试和失败清理。只有最终成功交付的 Sandbox 才写完成记录。Manager 等所有必要步骤成功后，由 sandboxcr 在同一个 Sandbox 上追加一次有身份前提的写入，将待交付改为已交付，并保留原 Lease UID。该写入须匹配同一个 Sandbox UID 和本次待交付状态，且对象尚未进入删除。只有确认完成记录已提交，首次请求才能返回 201。失败的内部尝试 A 即使已就绪或保留作诊断，也缺少完成记录。成功交付 B 后，同 key 重试才能按 B 重建结果。 [Claim 后处理](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/lifecycle/claim/engine.go#L415-L519) · [内部重试用例](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/infra/sandboxcr/claim_test.go#L2474-L2496)

这次写入让其他副本在重启后或首次响应丢失时仍可判断哪一台 Sandbox 已交付。打开流量鉴权时，重试还要按现有签发条件成功取得 Gateway JWT 才能返回完整的 201。标记提交后，两个 HTTP 响应各自发送，因此客户端可能先收到重试的 201。两个成功响应都晚于创建步骤完成并指向同一实例。 [JWT 签发条件](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/traffic_token.go#L258-L273) · [HTTP 写响应](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/web/framework.go#L162-L172)

E2B 对新交付的 Sandbox 使用完成标记作为 List、Describe 和 Connect 的交付门槛。待交付的实例从 List 中过滤，Describe 和 Connect 按现有不可见实例口径处理，Connect 此时也不会修改其超时。只有已交付且当前确实处于 Running 的新实例才在 List 中呈现为 `running`。这消掉原先把 Provisioning 呈现为 `running`、以及运行时仍在初始化或挂载的窗口。连接仍按实例的当前生命周期、路由和鉴权来判断。原有 Delete 和内部清理路径可匹配待交付资源。 [当前 List 过滤](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/list.go#L184-L205) · [当前 Connect](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/pause_resume.go#L303-L351)

每个成功的新交付增加一次 Sandbox PATCH 和一次在首次成功响应前的 API Server 往返。同 key 重试按缓存查询。按单 Pod、自然到期的业务对象写入算例，计入 Sandbox Controller、Pod 回收和 Lease 的创建及回收，带 key 的冷启动或 Clone 从 9 次增至 10 次，增幅 11.1%。热领取计入池内预热，从 11 次增至 12 次，增幅 9.1%。无 key 的新交付同样增加 1 次，分母各少 2 次 Lease 写入。实际状态更新、watch 扇出、事件和 Pod 生命周期写入随部署和用法而变，百分比是源码场景估算。 [Sandbox 哈希和状态写入](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/controller/sandbox/sandbox_controller.go#L713-L739) · [Pod 创建](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/controller/sandbox/core/common_control.go#L127-L158) · [Kubernetes watch 扇出](https://kubernetes.io/docs/concepts/cluster-administration/flow-control/#execution-time-tweaks-for-watch-requests)

## 匹配重试的响应

| 观察到的事实 | 调用方得到的结果 |
| --- | --- |
| 同 group 其他 API key ID 命中 | 403，保护原请求参数、实例和令牌。 |
| 原调用方使用不同参数 | 409，`idempotency_request_mismatch`，`Should-Retry: false`。 |
| 找到本轮已交付且当前可返回的 Sandbox | 201，按当前信息重建响应。按现有方式读取 envd token；需要流量鉴权时先按现有规则签发 JWT。 |
| 本轮暂无可返回的交付结果，距 Lease 创建不足 75 秒 | 409，`idempotency_in_progress`，`Should-Retry: true`。 |
| 本轮暂无可返回的交付结果，距 Lease 创建已满 75 秒 | 422，`idempotency_outcome_unknown`，`Should-Retry: false`。若后来查到有效的已交付结果，可以返回 201。 |
| 查询后端暂不可用 | 503，保留占用。 |

各副本统一按本轮 Lease 的创建时间划分 409 和 422。创建仍在执行、等待就绪、实例未完成交付、暂时无法返回或已经删除均适用该规则。无需判断原请求是否活跃。75 秒不终止首次创建，不释放占用，也不改变鉴权、参数不一致或后端不可用的响应。相同 key 在保留期内只查询该轮结果。首次请求仍按实际业务结果返回。完成记录写入失败或提交结果不明时，首次请求返回服务错误，带 key 的创建保留原占用。若写入实际已提交，其他副本观察到后可以返回 201。

本设计提供请求去重和基于已交付实例当前状态的响应。上游同时要求原始状态码和响应体的重放，以及安全失败后用原 key 再尝试，这两项列为兼容性差异。 [E2B OpenAPI](https://github.com/e2b-dev/E2B/blob/main/spec/openapi.yml#L5084-L5098)

## 到期与回收

Manager 复用现有主副本选举运行回收循环。失去主身份时停止发起回收。Config Secret 热加载 Lease 保留时长和待交付期限，使用创建时记录的值判断各对象，热更新后的值应用于新轮次及新交付。配置变更期间，同一个对象始终按其记录的截止时间处理。 [Manager 选主](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/leader.go#L124-L164) · [Config Secret 热加载](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/core.go#L200-L225)

- **Lease 保留期默认 24 小时。** 重试使用原期限。各副本从缓存中的创建时间和保留时长判断是否到期。主副本在到期后留出覆盖正常副本间时钟偏差的缓冲，再用 UID 和 `resourceVersion` 前提删除。逻辑到期到物理删除之间，若 API Server 确认旧 Lease 仍在，返回可重试的 503。物理删除后，只有确认同名 Create 成功的请求可以启动新一轮。容量压力按集群容量规划处理，自动回收按自然到期执行。
- **待交付期限默认 30 分钟。** 从 Manager 开始本次创建流程起算，所有内部尝试共用该截止时间。到期后，未完成的原请求按创建超时处理。主副本回收同一个 UID 下仍待交付的实例，删除带 UID 和 `resourceVersion` 前提，并沿用 Sandbox 的路由与配额清理语义。完成标记与删除发生竞态时，只对当前对象有效的操作可生效。原本按明确失败保留诊断实例的路径沿用既有保留约定。待交付期限覆盖进程退出遗留的实例，包括请求指定 `neverTimeout` 的情况。已交付实例按自身生命周期管理。
- **紧急删除 key。** 运维按规范 group 和 key 计算 Lease 名称，核对 annotations 中的两项原文，再使用读到的 UID 和 `resourceVersion` 作删除前提。人工提前删除时，缓存滞后的副本仍可能暂时返回上一轮已交付结果。这个路径只有查询权限。自然到期防御依赖部署的时钟偏差处于删除缓冲内。实际发生率尚未测量。Lease 回收结束该轮占用，Sandbox 的交付和删除由自身生命周期决定。未来直接读写 Redis 主节点时，本地 informer 的这类窗口可作为后端选型比较项。 [Kubernetes 删除前提](https://kubernetes.io/docs/reference/kubernetes-api/definitions/preconditions-v1-meta/)

## 验收场景

- 启用标签筛选后，热领取覆盖筛选标签和 Clone 缺少必需标签均在写入 Sandbox 前返回 400，包括不带 key 的请求。匹配筛选条件的创建仍能按轮次找回，未交付实例仍可到期回收。
- 两个副本同时收到同 group、同 key 的请求，只启动一轮创建。重试经过别名仍能查到同一轮。不同 group 可独立使用相同 key；同 group 换 API key ID 得到 403，原调用方换创建参数得到 409。
- 暂停首次请求的就绪等待、初始化、挂载或网络策略创建。在原副本和其他副本使用同 key 重试，未满 75 秒得到 409，达到 75 秒仍无可返回结果时得到 422，即使原请求仍在运行。List 尚无这台新 Sandbox，已知 ID 的 Connect 尚未成功且未更改超时。放行后两次请求返回同一个已交付 Sandbox。首个 HTTP 响应延迟时，重试可先收到这一成功结果。
- A 清理或保留时，B 尚未完成，重试得到 409 或 422。B 完成且取得所需凭据后应得到完整 201。B 随后被删除时，再次用原 key 查询仍得到 409 或 422。
- 对无 key 创建模拟 Manager 在标记完成前退出，待交付对象到期后可被回收。完成写入已提交但响应丢失时，删除前提保护已交付对象，后续查询可认出完成结果。
- 模拟同名 Lease 撞名及旧缓存。只有确认当前有效对象的原文不同才返回撞名专用 503。自然到期后，即使旧缓存尚未收到删除事件，也停止用旧结果。使用旧 UID 或版本的删除提交失败。热改保留时长或待交付期限后，已写入对象仍按自身记录判断。
