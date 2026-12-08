---
design_version: 2
design_status: review-pending
---

# E2B 已认领但未就绪沙箱的状态码 · 正式设计 v2

## 摘要

已认领、仍然存在、未标记为失败保留但尚未就绪的沙箱，不再在使用 `liveSandboxStates` 查找的 E2B 接口上返回 404。其中六个接口改为返回 409。`POST /sandboxes/{sandboxID}/timeout` 的上游契约没有声明冲突或不可用状态，因此它沿用该接口既有的“非 404 一律转 500”规则，返回 500。失败保留沙箱及其他所有结果保持现有状态码。

调用方因此不会再把“沙箱还在启动”判断成“沙箱已被删除”。E2B Python SDK 在 connect 上收到 404 时抛出 `SandboxNotFoundException`；收到 409 时抛出带 `status_code=409` 的 `SandboxException`。两者都在 `SandboxException` 体系内，现有宽泛的 `except SandboxException` 仍然有效。

## 背景

### 问题与影响

沙箱被暂停后通过 connect 或 resume 恢复时，控制器先把 `status.phase` 置为 `Running`，随后才在 Pod 就绪、运行时初始化、CSI 重新挂载和 resume 后置钩子全部完成后发布 `Ready=True`。在这个窗口内，沙箱属于调用方、仍然存在，但尚未就绪。`utils.GetSandboxState` 把这个状态报告为 `provisioning`。

E2B SDK 把 connect 上的 404 映射成 `SandboxNotFoundException("Paused sandbox <id> not found")`。调用方无法把它和“沙箱已删除”区分开，因此会按“已删除”处理一台仍然存活的沙箱。发起恢复的那条请求不受影响，因为 `NewSandboxResumeTask` 会等到 `Ready=True`。受影响的是窗口内到达的其他请求。

### 根因链

1. `pkg/servers/e2b/sandbox.go` 的 `liveSandboxStates` 只包含 `running` 和 `paused`，`provisioning` 被排除在外。
2. `SandboxManager.GetSandbox` 在实际状态不在期望集合内时返回 `ErrorBadRequest`，消息为 `sandbox <id> is not healthy (state <state>, reason <reason>)`。
3. `getSandboxErrorCode` 把除 `ErrorInternal` 之外的所有失败映射成 404。

### 为什么其他情形的 404 是正确的

同一条 `ErrorBadRequest` 分支还覆盖 404 确实正确的状态：`dead` 和 `expired` 实例已经不再服务，`ErrorNotAllowed` 有意映射为 404 以免泄露沙箱归属。真实的不存在走 `infra.ErrSandboxNotFound` → `ErrorNotFound` 的独立路径，同样保持 404。本次改动只影响未标记失败保留的 `provisioning`；失败保留沙箱继续沿 `ErrorBadRequest` 或既有标签检查返回 404。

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

### 状态判定的归属

`SandboxManager.GetSandbox` 负责把“沙箱存在、属于调用方、但当前状态不允许本次请求”按实际状态分类。归属校验保持不变。进入状态拒绝分支后，带有 `agents.kruise.io/reserved-failed-sandbox=true` 标签的对象继续返回 `ErrorBadRequest`；只有未标记失败保留且实际状态为 `provisioning` 时才返回 `ErrorConflict`，其他被拒绝的状态也继续返回 `ErrorBadRequest`。错误消息保持现有的 `sandbox <id> is not healthy (state <state>, reason <reason>)`，调用方和日志仍能读到状态与原因。

这个分类与协议无关，属于 Manager 层的错误分类；HTTP 状态映射仍由 API 层负责。失败保留优先级不改变 API 层已有的标签检查。期望集合里已经包含 `provisioning` 的调用方（Pause、Describe、Delete）不受影响，因为它们本来就不会走到这条分支。

`getSandboxErrorCode` 把 `ErrorInternal` 映射为 500、`ErrorConflict` 映射为 409，其余保持 404。

### 各接口的可观察结果

沙箱存在、属于调用方、未标记失败保留且观测到的状态为 `provisioning` 时：

| 接口 | 现在 | 改后 |
| --- | --- | --- |
| `POST /sandboxes/{sandboxID}/connect` | 404 | 409 |
| `POST /v2/sandboxes/{sandboxID}/connect` | 404 | 409 |
| `POST /sandboxes/{sandboxID}/resume` | 404 | 409 |
| `POST /sandboxes/{sandboxID}/snapshots` | 404 | 409 |
| `PUT /sandboxes/{sandboxID}/network` | 404 | 409 |
| `GET /browser/{sandboxID}/json/version` | 404 | 409 |
| `POST /sandboxes/{sandboxID}/timeout` | 404 | 500 |

原生路径和 `/kruise/api` 别名路径行为一致。`/timeout` 的 500 不是新增分支：该接口现有的规则就是把非 404 的错误码统一改成 500，改后自然继承。`/browser/{sandboxID}/json/version` 是 Kruise 扩展，上游规范没有对应条目。

### 保持不变的结果

以下结果的状态码、消息和响应体全部不变：

- 沙箱真实不存在：404。
- 沙箱属于其他团队或用户：404，继续隐藏归属。
- 状态为 `dead`、`expired`、`creating`、`available`：404。
- 保留失败的沙箱：所有接口保持现有结果。即使 `Running + Ready=False` 使其状态为 `provisioning`，connect 等查找失败的接口仍通过 `ErrorBadRequest` 返回 404，timeout 也仍返回 404。
- 鉴权中间件查不到沙箱路由：404。
- 读取结果不明或检测到 ID 冲突：500。
- Pause、Describe、Delete、List：全部不变，它们的期望状态集合本来就放行 `provisioning`。
- Delete 把 404 当作成功返回 204 的行为不变。失败保留且处于 `provisioning` 的对象仍由 API 层既有标签检查得到 404，随后由 Delete 返回 204。

### 响应体与时序

响应体字段不变，仍是 `code`、`headers`、`message`、`request_id`。不新增 `error_code` 字段：E2B SDK 只要在响应体里读到 `sandbox_snapshot_guest_agent_unresponsive` 就会把结果映射成 `GuestUnresponsiveException`，与状态码无关；保持现有字段可以避免误映射。

结果反映查找时刻观测到的状态。沙箱可以在响应发出前后转为就绪或终止，这与现有行为一致。

### 验收场景

- 暂停一台运行中的沙箱，用 connect 恢复它，并在恢复窗口内再发一次 connect。第二条请求得到 409，消息包含 `state provisioning`。发起恢复的那条请求仍等到就绪后返回。
- 同一窗口内调用 `POST /sandboxes/{sandboxID}/timeout`，得到 500 而不是 404。
- 对一台已认领、带有失败保留标签、`Running` 且 `Ready=False` 的沙箱，connect 和 timeout 都继续返回 404，消息与响应体保持基线；Describe 继续返回 404，Delete 继续返回 204。
- 对一台已过期或已删除的沙箱调用 connect，仍然得到 404，SDK 仍然抛出 `SandboxNotFoundException`。
- 用另一个团队的 API key 访问存在的沙箱，仍然得到 404，且响应不透露沙箱存在。
- 沙箱处于 `Paused` 或 `Resuming` 阶段时，connect 仍然按现有路径恢复并返回 201，因为这两个阶段的状态是 `paused`，在期望集合内。

### 非目标

- 不让 connect 或 resume 在服务端等待就绪。
- 不改变 `creating` 状态的可见性。Describe 和 List 也不放行 `creating`，这是仓库已有的决定。
- 不新增端点、响应字段或 SDK 提示。
- 不改动 Manager 的缓存读取、路由同步或生命周期编排。

### 已知限制与复审条件

- 快速的 pause→connect 循环仍然会失败，只是失败可以被区分。调用方需要自己重试；本设计的 409 响应不带 `Should-Retry`，默认重试集合不包含 409。
- `/timeout` 在上游契约内无法表达“暂时不可用”，只能返回 500。
- 旧 SDK（2.25.0 及更早）的异常没有 `status_code` 属性，调用方只能从消息文本判断。
- 未标记失败保留且长期卡在 `provisioning` 的沙箱（例如 Pod 崩溃或镜像拉取失败）现在返回 409 而不是 404。沙箱确实没有被删除，409 更接近事实。

复审条件：如果后续要求快速循环无需调用方重试就能成功，重新评估以下方案——让窗口内的 connect 和 resume 加入已有的 resume 等待；或返回 503；或返回 409 并附带 `Should-Retry: true`。

## 备选方案

**返回 503。** 上游规范在 connect、resume、snapshots 上声明了 503，在 `PUT /network` 和 `/timeout` 上没有声明，因此无法统一使用。E2B SDK 把 503 映射成 `ServiceBusyException`，它不是 `SandboxException` 的子类，会击穿现有宽泛的 `except SandboxException`。当前 SDK 默认重试 3 次，退避合计约 0.35–0.7 秒，覆盖不了数秒的恢复窗口。旧 SDK 不重试。

**返回 409 并附带 `Should-Retry: true`。** 当前 SDK 会因此重试任何状态码，但 `Should-Retry` 在上游规范中只声明在创建、快照和模板构建接口上，connect 和 resume 没有声明。收益同样受限于约 0.35–0.7 秒的重试窗口。

**让 connect 和 resume 在服务端等待就绪。** 窗口内的第二条请求会加入已有的 resume 等待并成功。代价是长期卡在 `provisioning` 的沙箱会让 connect 阻塞到请求超时，而不是快速失败，需要界定等待上限。该方案超出本次范围。

## 参考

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
