---
design_version: 4
design_status: implemented
---

# E2B 已认领但未就绪沙箱的状态码 · 正式设计 v4

v3 按已敲定的实现编写。用户在 2026-12-08 指示"一开始的设计有偏差，以实现为准"，因此 v3 描述实现实际行为，v2 的差异在[相对 v2 与基线的行为变化](#相对-v2-与基线的行为变化)列出。

v4 依据 2026-12-09 的代码评审修订文档表述，不改实现：用户接受失败保留沙箱的 Delete 返回 404，并要求按评审更新 spec。v3 与 v4 都未经过独立设计评审。

## 摘要

已认领、仍然存在、尚未就绪的沙箱，不再在使用 `liveSandboxStates` 查找的六个 E2B 接口上返回 404，改为返回 409。`POST /sandboxes/{sandboxID}/timeout` 的上游契约没有声明冲突或不可用状态，因此它沿用该接口既有的"非 404 一律转 500"规则，返回 500。

失败保留沙箱的隐藏从 API 层移到 Infra 查找层。`sandboxcr` 在查找命中带 `agents.kruise.io/reserved-failed-sandbox=true` 的对象时直接返回未命中，Manager 得到 `ErrorNotFound`，所有查找接口继续返回 404。API 层不再读取该标签。

数据面同时不再路由失败保留沙箱：manager 删除本地路由记录，gateway 删除注册表记录，`RouteFromSandbox` 把带标签对象投影为 `Dead`，sandbox controller 在状态更新时把该路由推送给 peer。基线没有这些处理，失败保留沙箱在数据面仍按正常状态路由。

路由记录被删除后，带 `sandboxID` 的请求通常在 `CheckApiKey` 中间件就被拦下并返回 404。因此失败保留沙箱的 Delete 不再把 404 转成 204，直接返回 404。

调用方因此不会再把"沙箱还在启动"判断成"沙箱已被删除"。E2B Python SDK 在 connect 上收到 404 时抛出 `SandboxNotFoundException`；收到 409 时抛出带 `status_code=409` 的 `SandboxException`。两者都在 `SandboxException` 体系内，现有宽泛的 `except SandboxException` 仍然有效。

## 背景

### 问题与影响

沙箱被暂停后通过 connect 或 resume 恢复时，控制器先把 `status.phase` 置为 `Running`，随后才在 Pod 就绪、运行时初始化、CSI 重新挂载和 resume 后置钩子全部完成后发布 `Ready=True`。在这个窗口内，沙箱属于调用方、仍然存在，但尚未就绪。`utils.GetSandboxState` 把这个状态报告为 `provisioning`。

E2B SDK 把 connect 上的 404 映射成 `SandboxNotFoundException("Paused sandbox <id> not found")`。调用方无法把它和"沙箱已删除"区分开，因此会按"已删除"处理一台仍然存活的沙箱。发起恢复的那条请求不受影响，因为 `NewSandboxResumeTask` 会等到 `Ready=True`。受影响的是窗口内到达的其他请求。

### 根因链

1. `pkg/servers/e2b/sandbox.go` 的 `liveSandboxStates` 只包含 `running` 和 `paused`，`provisioning` 被排除在外。
2. `SandboxManager.GetSandbox` 在实际状态不在期望集合内时返回 `ErrorBadRequest`，消息为 `sandbox <id> is not healthy (state <state>, reason <reason>)`。
3. `getSandboxErrorCode` 把除 `ErrorInternal` 之外的所有失败映射成 404。
4. 失败保留沙箱只在 API 层 `getSandboxOfUser` 里被隐藏。其他查找调用方仍能看到它，标签写入前发布的路由也不会被撤销。

### 为什么其他情形的 404 是正确的

`ErrorBadRequest` 分支还覆盖 404 确实正确的状态：`dead` 和 `expired` 实例已经不再服务，`ErrorNotAllowed` 有意映射为 404 以免泄露沙箱归属。真实的不存在走 `infra.ErrSandboxNotFound` → `ErrorNotFound` 的独立路径，同样是 404。失败保留沙箱现在也走这条未命中路径。本次改动只把未标记失败保留的 `provisioning` 从 404 改为 409。

### 上游契约依据

仓库指令 `pkg/servers/e2b/AGENTS.md` 要求改动状态码前先查阅上游 E2B OpenAPI 规范。按 `e2b-dev/E2B` 的 `spec/openapi.yml`：

| 接口 | 规范声明的状态码 |
| --- | --- |
| `POST /sandboxes/{sandboxID}/connect` | 200、201、400、401、404、409、429、500、503、504 |
| `POST /v2/sandboxes/{sandboxID}/connect` | 200、201、400、401、404、409、429、500、503、504 |
| `POST /sandboxes/{sandboxID}/resume` | 201、400、401、404、409、429、500、503、504 |
| `POST /sandboxes/{sandboxID}/snapshots` | 201、400、401、404、409、422、429、500、503 |
| `PUT /sandboxes/{sandboxID}/network` | 204、401、404、409、429、500 |
| `POST /sandboxes/{sandboxID}/timeout` | 204、401、404、429、500 |

上游通用 409 响应表示 `Conflict`，响应体采用既有 `Error` 结构。409 在 connect、v2 connect、resume、snapshots 和 network 上都在契约内，在 `/timeout` 上不在。

## 设计终态

### 分层与归属

| 层 | 职责 |
| --- | --- |
| Infra `sandboxcr` | 判定失败保留标签。查找命中带标签对象时返回确定性未命中；APIReader 回退读到带标签对象时同样返回未命中；路由源对带标签对象发出权威删除事件。 |
| Manager | `infra.ErrSandboxNotFound` 映射为 `ErrorNotFound`，发生在归属校验之前。归属校验后，状态不在期望集合时：`provisioning` 返回 `ErrorConflict`，其他状态返回 `ErrorBadRequest`。错误消息、期望集合放行逻辑不变。Manager 不读标签。 |
| API `pkg/servers/e2b` | `getSandboxErrorCode` 把 `ErrorInternal` 映射为 500、`ErrorConflict` 映射为 409、其余映射为 404。API 层不再读取失败保留标签。 |
| 数据面 `pkg/sandboxroute`、gateway、sandbox controller | `RouteFromSandbox` 把带标签对象投影为 `Dead`；gateway 路由源删除注册表记录；sandbox controller 在状态更新时推送该路由，让 peer 收敛到删除。 |

Infra 层的具体判定点：

- `readClaimedSandbox` 在缓存命中后检查标签，命中则返回 `errSandboxReservedFailed`。
- `lookupSandbox` 把该错误与 ID 冲突一样当作确定性结果，不再轮询缓存传播。
- `wrapGetSandboxError` 把该错误映射为 `infra.ErrSandboxNotFound`。
- `getSandboxFromAPIReader` 在回退读到带标签对象时返回 `cache.ErrSandboxNotFound`。
- `sandboxRouteSource.handleObjectEvent` 对带标签对象发出 `SandboxRouteEvent{Delete: ...}`，携带对象的 `resourceVersion`。这会撤销标签写入前发布的路由，并在 10 分钟保留期内屏蔽更早的观测。

Manager 的状态分类与协议无关。期望集合里已经包含 `provisioning` 的调用方（Pause、Describe、Delete）不受影响，因为它们本来就不会走到状态拒绝分支。

### 各接口的可观察结果

沙箱存在、属于调用方、未标记失败保留且观测到的状态为 `provisioning` 时：

| 接口 | 基线 | 现在 |
| --- | --- | --- |
| `POST /sandboxes/{sandboxID}/connect` | 404 | 409 |
| `POST /v2/sandboxes/{sandboxID}/connect` | 404 | 409 |
| `POST /sandboxes/{sandboxID}/resume` | 404 | 409 |
| `POST /sandboxes/{sandboxID}/snapshots` | 404 | 409 |
| `PUT /sandboxes/{sandboxID}/network` | 404 | 409 |
| `GET /browser/{sandboxID}/json/version` | 404 | 409 |
| `POST /sandboxes/{sandboxID}/timeout` | 404 | 500 |

原生路径和 `/kruise/api` 别名路径行为一致。`/timeout` 的 500 不是新增分支：该接口现有的规则就是把非 404 的错误码统一改成 500，改后自然继承。`/browser/{sandboxID}/json/version` 是 Kruise 扩展，上游规范没有对应条目。

### 失败保留沙箱

带 `agents.kruise.io/reserved-failed-sandbox=true` 的已认领沙箱，对所有 Manager 和 Infra 查找都是未命中，结果与沙箱真实不存在相同：

| 接口 | 结果 |
| --- | --- |
| connect、v2 connect、resume、snapshots、network、browser `json/version`、Describe、Pause | 404 |
| `POST /sandboxes/{sandboxID}/timeout` | 404，该接口只把非 404 转成 500 |
| Delete | 404，不删除对象，不再转成 204 |
| `POST /api/sandboxes/{sandboxID}/traffic-access-token` | 404，不再签发令牌 |
| List | 基线已在 `cache.ListSandboxes` 过滤，不变 |

线上请求通常先在 `CheckApiKey` 中间件被拦下：路由记录被删除后 `GetOwnerOfSandbox` 查不到路由，中间件返回 404，消息为 `Sandbox route not found, maybe it is crashed or killed: <id>`，处理函数不执行。标签写入到路由删除事件生效之间到达的请求会进入处理函数，由 Infra 未命中得到 404。

Delete 在这两个阶段的结果不同：路由删除事件生效前，处理函数把 404 转成 204；生效后，中间件直接返回 404。2026-12-09 用户接受 Delete 返回 404。

### 失败保留沙箱的 404 消息与来源

状态码与基线相同，消息和来源发生变化：

| 路径 | 基线 | 现在 |
| --- | --- | --- |
| 中间件（路由记录已删除） | 不适用，基线保留路由记录 | `Sandbox route not found, maybe it is crashed or killed: <id>` |
| 处理函数（Infra 未命中） | `Cannot get sandbox <id>: sandbox not found` | `Cannot get sandbox <id>: NotFound: sandbox <id> not found` |

处理函数消息的前缀来自 `managererrors.Error.Error()`，它把错误码加在消息前。E2B SDK 只按状态码映射异常，不解析这些消息。

### 保持不变的结果

以下结果的状态码、消息和响应体全部不变：

- 沙箱真实不存在：404。
- 沙箱属于其他团队或用户：404，继续隐藏归属。
- 状态为 `dead`、`expired`、`creating`、`available`：404。
- 读取结果不明或检测到 ID 冲突：500。
- Pause、Describe、Delete、List 的期望状态集合不变。
- Delete 把处理函数层的 404 当作成功返回 204 的行为不变。失败保留沙箱的请求在中间件层就返回 404，处理函数不执行，因此它们得到 404 而不是 204。
- 响应体字段不变，仍是 `code`、`headers`、`message`、`request_id`。不新增 `error_code` 字段：E2B SDK 只要在响应体里读到 `sandbox_snapshot_guest_agent_unresponsive` 就会把结果映射成 `GuestUnresponsiveException`，与状态码无关；保持现有字段可以避免误映射。
- 错误消息格式不变。`managererrors.Error.Error()` 在消息前加错误码前缀，409 响应的 `message` 由 `BadRequest:` 变为 `Conflict:`，`sandbox <id> is not healthy (state <state>, reason <reason>)` 子串完整保留。

### 相对 v2 与基线的行为变化

1. 失败保留判定从 API 层移到 Infra 查找层。`getSandboxOfUser` 中的标签检查已删除，`pkg/servers/e2b/sandbox.go` 不再导入 `pkg/utils`。
2. 失败保留沙箱现在对所有 Manager 和 Infra 查找调用方不可见，包括 traffic token 签发。基线在带标签沙箱处于 `running` 或 `paused` 且启用 traffic auth 时会签发令牌（`validateTrafficTokenSandbox` 只校验归属、状态和 `RequireTrafficAuth`）。
3. 失败保留沙箱的查找不再等待缓存传播，直接返回未命中。
4. 数据面不再路由失败保留沙箱，共四处：
   - manager 路由源对带标签对象发出权威删除事件，本地不再保留路由记录。
   - gateway 路由源对带标签对象删除注册表记录；基线只在 `DeletionTimestamp` 非空时删除。
   - `RouteFromSandbox` 把带标签对象投影为 `Dead`，因此 `CanRouteTraffic()` 为假，peer 的 `refresh` 处理器把它转成删除。
   - sandbox controller 在状态更新时对带标签对象推送路由；基线只在可路由性或 IP 变化且状态非 `Dead` 时推送。
   基线没有这些处理，失败保留沙箱按正常状态投影，在 manager、gateway 和 peer 上仍可路由。
5. Manager 的状态分类不再区分标签：`provisioning` 一律返回 `ErrorConflict`。失败保留对象不会走到这里。
6. 失败保留沙箱的 Manager 错误码由 `ErrorBadRequest` 变为 `ErrorNotFound`。E2B 状态码仍是 404。
7. v2 描述的 Infra 中性能力 `Sandbox.IsReservedAfterFailure()` 在实现中不存在，标签判定完全留在 `sandboxcr` 内部。
8. 失败保留沙箱的 Delete 由 204 变为 404。路由记录删除后，中间件先返回 404，处理函数的 404→204 转换不再生效。对象仍不会被删除，配额也不释放，与基线一致。
9. 失败保留沙箱的 404 消息与来源变化，见[失败保留沙箱的 404 消息与来源](#失败保留沙箱的-404-消息与来源)。

### 响应体与时序

结果反映查找时刻观测到的状态。沙箱可以在响应发出前后转为就绪或终止，这与现有行为一致。

### 验收场景

- 暂停一台运行中的沙箱，用 connect 恢复它，并在恢复窗口内再发一次 connect。第二条请求得到 409，消息包含 `state provisioning`。发起恢复的那条请求仍等到就绪后返回。
- 同一窗口内调用 `POST /sandboxes/{sandboxID}/timeout`，得到 500 而不是 404，消息包含 `is not healthy`。
- 对一台已认领、带有失败保留标签、`Running` 且 `Ready=False` 的沙箱，connect、timeout、Describe 都返回 404；Delete 返回 404 且不删除对象；traffic-access-token 返回 404。
- 同一台沙箱在路由删除事件生效前，Delete 仍由处理函数把 404 转成 204；生效后由中间件返回 404。
- 带失败保留标签的沙箱不再保留 manager 本地路由记录：路由源对它的更新事件产生一条删除事件，携带对象的 `resourceVersion`。
- 对一台已过期或已删除的沙箱调用 connect，仍然得到 404，SDK 仍然抛出 `SandboxNotFoundException`。
- 用另一个团队的 API key 访问存在的沙箱，仍然得到 404，且响应不透露沙箱存在。
- 沙箱处于 `Paused` 或 `Resuming` 阶段时，connect 仍然按现有路径恢复并返回 201，因为这两个阶段的状态是 `paused`，在期望集合内。

### 非目标

- 不让 connect 或 resume 在服务端等待就绪。
- 不改变 `creating` 状态的可见性。Describe 和 List 也不放行 `creating`，这是仓库已有的决定。
- 不新增端点、响应字段或 SDK 提示。
- 不改动 Manager 的缓存读取、路由同步或生命周期编排。
- 不改动 claim 引擎写入失败保留标签的时机，也不改动 `cache.ListSandboxes` 的过滤。

### 已知限制与复审条件

- 快速的 pause→connect 循环仍然会失败，只是失败可以被区分。调用方需要自己重试；本设计的 409 响应不带 `Should-Retry`，默认重试集合不包含 409。
- `/timeout` 在上游契约内无法表达"暂时不可用"，只能返回 500。
- 旧 SDK（2.25.0 及更早）的异常没有 `status_code` 属性，调用方只能从消息文本判断。
- 未标记失败保留且长期卡在 `provisioning` 的沙箱（例如 Pod 崩溃或镜像拉取失败）现在返回 409 而不是 404。沙箱确实没有被删除，409 更接近事实。
- 失败保留沙箱不再保留 manager 本地路由记录，也不再被 gateway 路由，也不签发 traffic token。基线按正常状态投影并路由它们。依赖已发布路由或已签发令牌访问保留对象的调试手段会失效，保留对象只能通过 Kubernetes API 访问。
- 失败保留沙箱的 Delete 返回 404。依赖"删除幂等返回 204"的调用方会收到 `SandboxNotFoundException`，需要在删除前判断对象是否仍可操作。
- 路由删除建立的删除栅栏只保留 10 分钟（`deletionFenceRetention`），后续删除只推进 `resourceVersion`，不刷新期限。当前实现中所有生产者都不会为带标签对象写入可路由记录：manager 与 gateway 的路由源发删除事件，`RouteFromSandbox` 投影为 `Dead`，`refresh` 处理器把 `Dead` 或空状态转成删除，sandbox controller 推送的也是 `Dead` 路由，标签也没有移除路径。因此栅栏过期后没有已知路径能复活路由。

复审条件：如果后续要求快速循环无需调用方重试就能成功，重新评估以下方案——让窗口内的 connect 和 resume 加入已有的 resume 等待；或返回 503；或返回 409 并附带 `Should-Retry: true`。如果后续要求保留失败沙箱仍可路由、仍可签发令牌或 Delete 仍返回 204，重新评估 Infra 层未命中和路由删除事件的范围。如果出现不经过 `RouteFromSandbox` 的路由生产者，重新评估 10 分钟删除栅栏是否足够。

## 备选方案

**返回 503。** 上游规范在 connect、resume、snapshots 上声明了 503，在 `PUT /network` 和 `/timeout` 上没有声明，因此无法统一使用。E2B SDK 把 503 映射成 `ServiceBusyException`，它不是 `SandboxException` 的子类，会击穿现有宽泛的 `except SandboxException`。当前 SDK 默认重试 3 次，退避合计约 0.35–0.7 秒，覆盖不了数秒的恢复窗口。旧 SDK 不重试。

**返回 409 并附带 `Should-Retry: true`。** 当前 SDK 会因此重试任何状态码，但 `Should-Retry` 在上游规范中只声明在创建、快照和模板构建接口上，connect 和 resume 没有声明。收益同样受限于约 0.35–0.7 秒的重试窗口。

**让 connect 和 resume 在服务端等待就绪。** 窗口内的第二条请求会加入已有的 resume 等待并成功。代价是长期卡在 `provisioning` 的沙箱会让 connect 阻塞到请求超时，而不是快速失败，需要界定等待上限。该方案超出本次范围。

**在 Manager 层用中性能力判断失败保留。** v2 采用该方案，实现放弃它。原因是失败保留沙箱需要对所有查找调用方隐藏，而不只是 E2B 查找接口；把判定放在 Infra 查找层可以一次覆盖全部调用方，并让路由源使用同一判定。

## 参考

基线源码（上游 `master` 的 `3008a6bf83a25f255930c85fe49e0641a8ee5295`）：

- [状态集合与错误映射](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/servers/e2b/sandbox.go#L43-L104)
- [Manager 状态校验](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/sandbox-manager/api.go#L226-L263)
- [失败保留标签写入](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/lifecycle/claim/engine.go#L526-L583)
- [状态推导](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/utils/utils.go#L269-L307)
- [恢复阶段先置 Running](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/controller/sandbox/core/common_control.go#L310-L321)
- [恢复等待任务](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/cache/tasks.go#L87-L107)
- [timeout 接口的非 404 转 500](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/servers/e2b/timeout.go#L35-L47)
- [E2B OpenAPI 规范](https://github.com/e2b-dev/E2B/blob/main/spec/openapi.yml)
- [E2B Python SDK 重试策略](https://github.com/e2b-dev/E2B/blob/main/packages/python-sdk/e2b/retry.py)
- [E2B Python SDK 异常映射](https://github.com/e2b-dev/E2B/blob/main/packages/python-sdk/e2b/api/__init__.py)
- [Issue #296](https://github.com/openkruise/agents/issues/296)

实现位于 `worktrees/A-e2b-provisioning-status` 的分支 `fix/e2b-provisioning-status-261208`，改动未提交。实际改动文件与验证结果见[上下文](context.md#实现2026-12-08)。
