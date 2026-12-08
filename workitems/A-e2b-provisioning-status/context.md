# 工作项 A 上下文

2026-12-08，用户先批准设计 v1，随后按独立评审意见指示修订为设计 v2。独立只读评审者 `item_a_v2_review` 完成 [v2 复审](records/design-review-v2.md)，结论为 `passed`；[v1 评审](records/design-review-v1.md)的 `changes-required` 仅对应 v1。

2026-12-08，用户指示实现需求 A 并授权独立实现评审，源码实现已在隔离 worktree 完成（见下文「实现」）。

2026-12-08，用户指示"一开始的设计有偏差，以实现为准"。设计因此更新为[正式设计 v3](spec.md)，按已敲定实现编写；v2 的方案被实现取代。v3 未经过独立设计评审。[决定](decision.md)记录 v1 批准、v2 修订和以实现为准的来源。

## 实现（2026-12-08）

基线为上游 `master` 的 `3008a6bf83a25f255930c85fe49e0641a8ee5295`，刷新核验后仍是最新，与设计核查基线一致，无需变基。

- 仓库／分支／worktree：`agents` ／ `fix/e2b-provisioning-status-261208` ／ `worktrees/A-e2b-provisioning-status`。改动未提交，源码未推送。
- 改动规模：10 个文件，+204 / −26。diff 指纹（`git diff HEAD | shasum -a 256`）：`07f0ecef340f64a832f609381bb494c6b7380c3703aafd846dd1288b42f33a72`。
- `pkg/sandbox-manager/infra/sandboxcr/infra.go`：新增 `errSandboxReservedFailed`。`readClaimedSandbox` 在缓存命中后检查失败保留标签，命中则返回该错误；`lookupSandbox` 把它当作确定性结果，不再轮询缓存传播；`wrapGetSandboxError` 把它映射为 `infra.ErrSandboxNotFound`；`getSandboxFromAPIReader` 在回退读到带标签对象时返回 `cache.ErrSandboxNotFound`。
- `pkg/sandbox-manager/infra/sandboxcr/route_source.go`：`handleObjectEvent` 对带失败保留标签的对象发出 `SandboxRouteEvent{Delete: ...}`，携带对象 `resourceVersion`，不再发布沙箱路由。
- `pkg/sandbox-manager/api.go`：状态拒绝分支中，实际状态为 `provisioning` 时返回 `ErrorConflict`，其余仍返回 `ErrorBadRequest`；错误消息、归属校验顺序和期望集合放行逻辑不变。Manager 未新增 import，不读标签。
- `pkg/servers/e2b/sandbox.go`：删除 `getSandboxOfUser` 中的失败保留标签检查和 `pkg/utils` import；`getSandboxErrorCode` 改为 `switch`，`ErrorInternal` 映射 500、`ErrorConflict` 映射 409、其余映射 404，文档注释同步更新。
- 测试：
  - `TestConnectSandboxProvisioningClaimedSandbox` 与 `TestResumeSandbox` 的 `running not-ready sandbox` 改为期望 409。
  - `TestSetTimeout` 新增 `ready`、`expectMessage` 字段和 `provisioning` 用例，期望 500 且消息含 `is not healthy`。
  - 新增 `TestReservedFailedProvisioningSandboxKeepsNotFound`：失败保留沙箱的 connect／timeout／Describe 返回 404 且消息含 `not found`，Manager 返回 `ErrorNotFound`，Delete 返回 204 且不删除对象。
  - `TestSandboxManager_GetSandbox` 的 `failed-pod` 用例改名为 `Get failed pod should return conflict` 并期望 `ErrorConflict`；新增带失败保留标签的夹具和 `Get reserved failed pod should return not found` 用例，期望 `ErrorNotFound`。
  - `TestInfra_GetSandbox` 新增 `expectNotFound` 字段和 `reserved failed sandbox is a definitive miss` 用例，断言错误是 `infra.ErrSandboxNotFound`。
  - `TestSandboxRouteSourceSubscribe` 新增断言：带失败保留标签的更新事件产生一条携带 `resourceVersion` 的删除事件。
- 验证（2026-12-08 在 worktree 内实际执行）：`gofmt -l`（10 个改动文件）无输出；`go vet ./pkg/sandbox-manager/... ./pkg/servers/e2b/...` 通过；`go build ./...` 通过；`go test ./pkg/sandbox-manager/... ./pkg/servers/e2b/... -count=1 -p 1` 全部通过。本次复核未运行 `-race`，也未运行全仓 `pkg/...`、`make test` 或 `make lint`。
- 与设计 v2 的差异见 [spec.md](spec.md#相对-v2-与基线的行为变化)。本文早先记录的 Infra 中性能力 `Sandbox.IsReservedAfterFailure()` 在最终实现中不存在。
- 未执行：集群验证、E2B SDK 运行时回放、人工验收、源码推送。
- 独立实现评审：[`records/implementation-review.md`](records/implementation-review.md) 的 `pass` 结论覆盖评审时的 8 文件改动（`+137 / −9`，指纹 `3c844e4d…`）及其后的 8 文件修正（`+148 / −10`，指纹 `453377cc…`）。最终实现为 10 个文件，最终状态未经独立评审。

## 设计依据

- 核查基线为上游 `master` 的 `3008a6bf83a25f255930c85fe49e0641a8ee5295`，于 2026-12-08 刷新取得。`liveSandboxStates` 只放行 `running` 和 `paused`；Manager 对其他状态返回 `ErrorBadRequest`；`getSandboxErrorCode` 把除 `ErrorInternal` 外的失败映射成 404。[状态集合与错误映射](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/servers/e2b/sandbox.go#L43-L104) · [Manager 状态校验](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/sandbox-manager/api.go#L226-L263)
- 恢复窗口的来源：`EnsureSandboxResumed` 先把 `status.phase` 置为 `Running` 并以 `syncReadyCondition=false` 同步状态，`Ready=True` 由 `EnsureSandboxUpdated` 在 Pod 就绪、运行时初始化、CSI 重新挂载和 resume 后置钩子之后发布。窗口内 `GetSandboxState` 报告 `provisioning`。[恢复阶段](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/controller/sandbox/core/common_control.go#L310-L321) · [状态推导](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/utils/utils.go#L269-L307)
- 发起恢复的请求不受影响，因为 `NewSandboxResumeTask` 等到 `Ready=True`。`Paused` 和 `Resuming` 阶段的状态是 `paused`，在期望集合内。[恢复等待任务](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/cache/tasks.go#L87-L107)
- 仓库指令 `pkg/servers/e2b/AGENTS.md` 要求改动状态码前查阅上游 E2B OpenAPI 规范。按 `e2b-dev/E2B` 的 `spec/openapi.yml`，409 在 connect、resume、snapshots、network 上都有声明，在 `/timeout` 上没有；503 在 network 和 `/timeout` 上都没有声明。[E2B OpenAPI 规范](https://github.com/e2b-dev/E2B/blob/main/spec/openapi.yml)
- E2B Python SDK：`RETRYABLE_STATUSES` 为 429、502、503、504，默认重试 3 次，退避合计约 0.35–0.7 秒；不带 `Should-Retry` 的 409 不走默认重试。404 在 connect 上映射成 `SandboxNotFoundException`；409 映射成带 `status_code` 的 `SandboxException`；503 映射成 `ServiceBusyException`，后者不是 `SandboxException` 子类。旧 SDK（2.25.0 及更早）没有重试，异常也没有 `status_code`。[重试策略](https://github.com/e2b-dev/E2B/blob/main/packages/python-sdk/e2b/retry.py) · [异常映射](https://github.com/e2b-dev/E2B/blob/main/packages/python-sdk/e2b/api/__init__.py) · [异常层级](https://github.com/e2b-dev/E2B/blob/main/packages/python-sdk/e2b/exceptions.py)
- Issue 原文称"SDK 也不会重试 409 或 503"。这对 2.25.0 成立，对当前 SDK 不成立。当前 SDK 会重试 503，但重试窗口覆盖不了数秒的恢复窗口。
- 基线的失败保留隐藏只在 `pkg/servers/e2b/sandbox.go` 的 `getSandboxOfUser` 中做，`cache.ListSandboxes` 和 `cache.CountActiveSandboxes` 另有过滤。实现把查找层的隐藏移到 `sandboxcr`，因此覆盖全部 Manager 和 Infra 查找调用方，包括 traffic token 签发。
- 仓库 E2E 使用 SDK 2.7.0、2.9.0、2.10.0 和 latest。旧版本不重试，因此 E2E 不会因本次改动获得自动重试。
