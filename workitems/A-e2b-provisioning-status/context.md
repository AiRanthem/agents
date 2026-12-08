# 工作项 A 上下文

2026-12-08，用户先批准设计 v1，随后按独立评审意见指示修订为[正式设计 v2](spec.md)。v2 只把未标记失败保留的 `provisioning` 改为 409／500；失败保留对象继续返回 404，Delete 的既有 204 转换不变，两项上游文档表述也已修正。[决定](decision.md)记录 v1 批准和 v2 修订来源。新独立只读评审者 `item_a_v2_review` 完成 [v2 复审](records/design-review-v2.md)，结论为 `passed`，未发现阻塞或新的低优先级问题；[v1 评审](records/design-review-v1.md)的 `changes-required` 仅对应 v1。复审未修改设计正文或指纹。

2026-12-08，用户指示实现需求 A 并授权独立实现评审，设计登记为 `implementable`，源码实现已在隔离 worktree 完成（见下文「实现」）。人工验收未开始，源码未推送。

## 实现（2026-12-08）

基线为上游 `master` 的 `3008a6bf83a25f255930c85fe49e0641a8ee5295`，本次刷新核验后仍是最新，与设计 v2 核查基线一致，无需变基。

- 仓库／分支／worktree：`agents` ／ `fix/e2b-provisioning-status-261208` ／ `worktrees/A-e2b-provisioning-status`。改动未提交，源码未推送。
- `pkg/sandbox-manager/infra/interface.go`：`Sandbox` 接口新增中性能力 `IsReservedAfterFailure() bool`。
- `pkg/sandbox-manager/infra/sandboxcr/sandbox.go`：用既有 `utils.IsReservedFailedSandbox` 实现该能力，标签语义留在 `sandboxcr`。
- `pkg/sandbox-manager/api.go`：状态拒绝分支中，未保留失败且实际状态为 `provisioning` 时返回 `ErrorConflict`，其余仍返回 `ErrorBadRequest`；错误消息、归属校验顺序和期望集合放行逻辑不变。Manager 未新增 import。
- `pkg/servers/e2b/sandbox.go`：`getSandboxErrorCode` 把 `ErrorConflict` 映射为 409，`ErrorInternal` 仍为 500，其余仍为 404，文档注释同步更新。
- 测试：`TestConnectSandboxProvisioningClaimedSandbox` 与 `TestResumeSandbox` 的 `running not-ready sandbox` 改为期望 409；`TestSetTimeout` 新增 `ready` 字段和 `provisioning` 用例（期望 500）；新增 `TestReservedFailedProvisioningSandboxKeepsNotFound` 覆盖失败保留组合的 connect／timeout／Describe 404 与 Delete 204；`TestSandboxManager_GetSandbox` 的 `failed-pod` 改为期望 `ErrorConflict`，并新增带失败保留标签的夹具与用例期望 `ErrorBadRequest`。
- 验证（worktree 内实际执行）：`gofmt -l` 无输出；`go vet ./pkg/sandbox-manager/... ./pkg/servers/e2b/...` 通过；`go build ./...` 通过；`go test ./pkg/sandbox-manager/... -count=1` 与 `go test ./pkg/servers/e2b/... -count=1` 全部通过；`go test -race -p 1 ./pkg/sandbox-manager/... ./pkg/servers/e2b/... -count=1` 全部通过。变异验证：临时去掉 Manager 的失败保留判定后，新增测试的 timeout 断言由 404 变为 500 并失败，随后已恢复源码。
- 观察：API 层 `pkg/servers/e2b/sandbox.go` 中既有的失败保留标签读取（`utils.IsReservedFailedSandbox`）是先前行为，本次未改动，与新增的 Infra 能力并存。
- 未执行：集群验证、E2B SDK 运行时回放、独立实现评审（已授权，已安排，结果待登记）、人工验收。

## 设计依据

- 核查基线为上游 `master` 的 `3008a6bf83a25f255930c85fe49e0641a8ee5295`，于 2026-12-08 刷新取得。`liveSandboxStates` 只放行 `running` 和 `paused`；Manager 对其他状态返回 `ErrorBadRequest`；`getSandboxErrorCode` 把除 `ErrorInternal` 外的失败映射成 404。[状态集合与错误映射](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/servers/e2b/sandbox.go#L43-L104) · [Manager 状态校验](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/sandbox-manager/api.go#L226-L263)
- 恢复窗口的来源：`EnsureSandboxResumed` 先把 `status.phase` 置为 `Running` 并以 `syncReadyCondition=false` 同步状态，`Ready=True` 由 `EnsureSandboxUpdated` 在 Pod 就绪、运行时初始化、CSI 重新挂载和 resume 后置钩子之后发布。窗口内 `GetSandboxState` 报告 `provisioning`。[恢复阶段](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/controller/sandbox/core/common_control.go#L310-L321) · [状态推导](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/utils/utils.go#L269-L307)
- 发起恢复的请求不受影响，因为 `NewSandboxResumeTask` 等到 `Ready=True`。`Paused` 和 `Resuming` 阶段的状态是 `paused`，在期望集合内。[恢复等待任务](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/cache/tasks.go#L87-L107)
- 仓库指令 `pkg/servers/e2b/AGENTS.md` 要求改动状态码前查阅上游 E2B OpenAPI 规范。按 `e2b-dev/E2B` 的 `spec/openapi.yml`，409 在 connect、resume、snapshots、network 上都有声明，在 `/timeout` 上没有；503 在 network 和 `/timeout` 上都没有声明。[E2B OpenAPI 规范](https://github.com/e2b-dev/E2B/blob/main/spec/openapi.yml)
- E2B Python SDK：`RETRYABLE_STATUSES` 为 429、502、503、504，默认重试 3 次，退避合计约 0.35–0.7 秒；不带 `Should-Retry` 的 409 不走默认重试。404 在 connect 上映射成 `SandboxNotFoundException`；409 映射成带 `status_code` 的 `SandboxException`；503 映射成 `ServiceBusyException`，后者不是 `SandboxException` 子类。旧 SDK（2.25.0 及更早）没有重试，异常也没有 `status_code`。[重试策略](https://github.com/e2b-dev/E2B/blob/main/packages/python-sdk/e2b/retry.py) · [异常映射](https://github.com/e2b-dev/E2B/blob/main/packages/python-sdk/e2b/api/__init__.py) · [异常层级](https://github.com/e2b-dev/E2B/blob/main/packages/python-sdk/e2b/exceptions.py)
- Issue 原文称“SDK 也不会重试 409 或 503”。这对 2.25.0 成立，对当前 SDK 不成立。当前 SDK 会重试 503，但重试窗口覆盖不了数秒的恢复窗口。
- 现有测试锁定当前行为，实现时需要更新：`pkg/servers/e2b/services_test.go` 的 `TestConnectSandboxProvisioningClaimedSandbox`，以及 `pkg/servers/e2b/pause_resume_test.go` 的 `TestResumeSandbox` 中 `running not-ready sandbox` 用例。v2 验收还增加失败保留、`Running`、`Ready=False` 组合，覆盖 connect 和 timeout 的 404、Describe 的 404 及 Delete 的 204。
- 仓库 E2E 使用 SDK 2.7.0、2.9.0、2.10.0 和 latest。旧版本不重试，因此 E2E 不会因本次改动获得自动重试。
