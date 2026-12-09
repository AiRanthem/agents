# 工作项 A 上下文

2026-12-08，用户先批准设计 v1，随后按独立评审意见指示修订为设计 v2。独立只读评审者 `item_a_v2_review` 完成 [v2 复审](records/design-review-v2.md)，结论为 `passed`；[v1 评审](records/design-review-v1.md)的 `changes-required` 仅对应 v1。

2026-12-08，用户指示实现需求 A 并授权独立实现评审，源码实现已在隔离 worktree 完成（见下文「实现」）。

2026-12-08，用户指示"一开始的设计有偏差，以实现为准"。设计因此更新为正式设计 v3，按已敲定实现编写；v2 的方案被实现取代。[决定](decision.md)记录 v1 批准、v2 修订和以实现为准的来源。

2026-12-09，Qoder 在本会话完成最终实现的完整代码评审（见下文「代码评审」）。用户接受失败保留沙箱的 Delete 返回 404，并要求按评审更新 spec；设计因此更新为[正式设计 v4](spec.md)，只修订文档表述，不改实现。v3 与 v4 都未经过独立设计评审。

2026-12-09，用户指示提交 PR 并说明本改动修复 Issue #296。源码已提交、变基到最新上游 `master` 并推送，PR 已创建（见下文「PR 提交」）。该指示覆盖 2026-12-08「仅本地实现、不创建 PR」的授权范围。

## 实现（2026-12-08）

本节描述 2026-12-08 完成并在 2026-12-09 评审时的 10 文件状态。评审期间实现发生并发变更，当前工作树为 16 个文件（见「代码评审」），本节未逐条更新。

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
  - 新增 `TestReservedFailedProvisioningSandboxKeepsNotFound`：失败保留沙箱的 connect／timeout／Describe 返回 404 且消息含 `not found`，Manager 返回 `ErrorNotFound`，Delete 返回 204 且不删除对象。该用例直接调用处理函数，绕过 `CheckApiKey` 中间件，因此它的 204 断言不覆盖线上路径。
  - `TestSandboxManager_GetSandbox` 的 `failed-pod` 用例改名为 `Get failed pod should return conflict` 并期望 `ErrorConflict`；新增带失败保留标签的夹具和 `Get reserved failed pod should return not found` 用例，期望 `ErrorNotFound`。
  - `TestInfra_GetSandbox` 新增 `expectNotFound` 字段和 `reserved failed sandbox is a definitive miss` 用例，断言错误是 `infra.ErrSandboxNotFound`。
  - `TestSandboxRouteSourceSubscribe` 新增断言：带失败保留标签的更新事件产生一条携带 `resourceVersion` 的删除事件。
- 验证（2026-12-08 在 worktree 内实际执行）：`gofmt -l`（10 个改动文件）无输出；`go vet ./pkg/sandbox-manager/... ./pkg/servers/e2b/...` 通过；`go build ./...` 通过；`go test ./pkg/sandbox-manager/... ./pkg/servers/e2b/... -count=1 -p 1` 全部通过。本次复核未运行 `-race`，也未运行全仓 `pkg/...`、`make test` 或 `make lint`。
- 与设计 v2 的差异见 [spec.md](spec.md#相对-v2-与基线的行为变化)。本文早先记录的 Infra 中性能力 `Sandbox.IsReservedAfterFailure()` 在最终实现中不存在。
- 未执行：集群验证、E2B SDK 运行时回放、人工验收、源码推送。
- 独立实现评审：[`records/implementation-review.md`](records/implementation-review.md) 的 `pass` 结论覆盖评审时的 8 文件改动（`+137 / −9`，指纹 `3c844e4d…`）及其后的 8 文件修正（`+148 / −10`，指纹 `453377cc…`）。最终实现为 10 个文件，最终状态未经独立评审。

## 代码评审（2026-12-09）

Qoder 在本会话对实现做只读代码评审，未修改任何文件。评审者未参与实现，因此本次评审不是独立实现评审。

**评审期间实现发生并发变更。** 评审开始时工作树为 10 个文件、`+204 / −26`、指纹 `07f0ecef…`；评审结束后工作树为 16 个文件、`+241 / −56`、指纹 `94681d58…`，其中 2 个测试文件还有未暂存的删除。本次评审的结论对应 10 文件状态，16 文件状态只做了基线核对，未做完整评审。

评审者更正一处基线误判：`pkg/sandboxroute/route.go`、`pkg/sandbox-gateway/controller/gateway_controller.go`、`pkg/controller/sandbox/sandbox_controller.go` 在基线 `3008a6bf8` 中没有失败保留处理，相关代码属于当前未提交改动。基线按正常状态投影失败保留沙箱，它们在 manager、gateway 和 peer 上仍可路由。

发现 1 项高、2 项中、4 项低级别问题，结论与用户决定如下：

- **高｜失败保留沙箱的 Delete 从 204 退化为 404。** 路由记录删除后，`CheckApiKey` 中间件先返回 404，处理函数的 404→204 转换不再生效。现有测试直接调用处理函数，绕过中间件，因此看不到。**用户决定接受 404**，v4 已记录。该发现在 16 文件状态下仍然成立。
- **中｜删除栅栏从无限期变为 10 分钟。** 机制成立；核实后当前不可达：16 文件实现中所有生产者都不会为带标签对象写入可路由记录。**不改代码**，v4 在已知限制中记录边界与复审条件。
- **中｜失败保留沙箱的 404 消息与来源变化。** 状态码不变。**用户要求更新 spec**，v4 已记录。
- **低｜4 项测试覆盖缺口。** `lookupSandbox` 的"不轮询"早退无测试锁定；`route_source` 的 Add 事件分支无测试；带标签沙箱每次 informer 更新都产生一条删除日志；`getSandboxFromAPIReader` 的失败保留分支在 10 文件状态下无测试，16 文件状态已补用例。
- **新增行为｜数据面不再路由失败保留沙箱。** 16 文件实现新增 `RouteFromSandbox` 的 `Dead` 投影、gateway 注册表删除和 sandbox controller 的 peer 推送。v4 已记录，尚未做完整评审。

评审未运行 `-race`、`make test`、`make lint`、E2E。高级别发现为静态推导，未在 HTTP 层实际复现。评审未产生代码改动。

## PR 提交（2026-12-09）

用户于 2026-12-09 指示提交 PR 并说明本改动修复 Issue #296，据此完成以下交付动作。

- 提交：`9861c3ee2`，16 个文件、`+241 / −56`，带 sign-off。提交前工作树已全部暂存，无未暂存改动，此前记录的「2 个测试文件有未暂存删除」不再成立。
- 变基：`git fetch upstream master` 后变基到 `08a9f63c994e7ffd931cb3aada5c480a3dbad3e7`，无冲突；原基线 `3008a6bf83a25f255930c85fe49e0641a8ee5295` 落后上游 4 个提交。变基后提交为 `b71a4009e48bb1ba48ea49990118d1569ce624e9`，文件集合与增删行数不变。
- 变基后验证：`gofmt -l` 无输出；`go vet` 覆盖 `pkg/sandbox-manager/...`、`pkg/servers/e2b/...`、`pkg/sandboxroute/...`、`pkg/sandbox-gateway/...`、`pkg/controller/sandbox/...` 通过；`go build ./...` 通过；`go test` 覆盖 `pkg/sandbox-manager/...`、`pkg/servers/e2b/...`、`pkg/sandboxroute/...`、`pkg/sandbox-gateway/controller/...`、`pkg/controller/sandbox/...`（`-count=1 -p 1`）全部通过。
- 变基前完整范围测试中，`pkg/sandbox-gateway/server` 的 `TestStartPeerTLSWrapsListenerThenFailsMemberlist` 因端口 `49557` 被占用失败；该包不在本次改动范围内，单独复跑通过。变基后的验证范围不含该包。
- 推送：分支 `fix/e2b-provisioning-status-261208` 推送到 `airanthem`（`git@github.com:AiRanthem/agents.git`），提交 `b71a4009e`。
- PR：[openkruise/agents#1346](https://github.com/openkruise/agents/pull/1346)，目标分支 `master`，标题 `fix(e2b): report a provisioning sandbox as 409 instead of 404`，正文按仓库模板填写并写明 `fixes #296`，同时披露 Delete 由 204 变为 404 的行为变化与「只修状态码」的范围。
- 未执行：集群验证、E2B SDK 运行时回放、`-race`、`make test`、`make lint`、人工验收。上游评审与 GitHub 检查待跟进。

## 设计依据

- 核查基线为上游 `master` 的 `3008a6bf83a25f255930c85fe49e0641a8ee5295`，于 2026-12-08 刷新取得。`liveSandboxStates` 只放行 `running` 和 `paused`；Manager 对其他状态返回 `ErrorBadRequest`；`getSandboxErrorCode` 把除 `ErrorInternal` 外的失败映射成 404。[状态集合与错误映射](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/servers/e2b/sandbox.go#L43-L104) · [Manager 状态校验](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/sandbox-manager/api.go#L226-L263)
- 恢复窗口的来源：`EnsureSandboxResumed` 先把 `status.phase` 置为 `Running` 并以 `syncReadyCondition=false` 同步状态，`Ready=True` 由 `EnsureSandboxUpdated` 在 Pod 就绪、运行时初始化、CSI 重新挂载和 resume 后置钩子之后发布。窗口内 `GetSandboxState` 报告 `provisioning`。[恢复阶段](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/controller/sandbox/core/common_control.go#L310-L321) · [状态推导](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/utils/utils.go#L269-L307)
- 发起恢复的请求不受影响，因为 `NewSandboxResumeTask` 等到 `Ready=True`。`Paused` 和 `Resuming` 阶段的状态是 `paused`，在期望集合内。[恢复等待任务](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/cache/tasks.go#L87-L107)
- 仓库指令 `pkg/servers/e2b/AGENTS.md` 要求改动状态码前查阅上游 E2B OpenAPI 规范。按 `e2b-dev/E2B` 的 `spec/openapi.yml`，409 在 connect、resume、snapshots、network 上都有声明，在 `/timeout` 上没有；503 在 network 和 `/timeout` 上都没有声明。[E2B OpenAPI 规范](https://github.com/e2b-dev/E2B/blob/main/spec/openapi.yml)
- E2B Python SDK：`RETRYABLE_STATUSES` 为 429、502、503、504，默认重试 3 次，退避合计约 0.35–0.7 秒；不带 `Should-Retry` 的 409 不走默认重试。404 在 connect 上映射成 `SandboxNotFoundException`；409 映射成带 `status_code` 的 `SandboxException`；503 映射成 `ServiceBusyException`，后者不是 `SandboxException` 子类。旧 SDK（2.25.0 及更早）没有重试，异常也没有 `status_code`。[重试策略](https://github.com/e2b-dev/E2B/blob/main/packages/python-sdk/e2b/retry.py) · [异常映射](https://github.com/e2b-dev/E2B/blob/main/packages/python-sdk/e2b/api/__init__.py) · [异常层级](https://github.com/e2b-dev/E2B/blob/main/packages/python-sdk/e2b/exceptions.py)
- Issue 原文称"SDK 也不会重试 409 或 503"。这对 2.25.0 成立，对当前 SDK 不成立。当前 SDK 会重试 503，但重试窗口覆盖不了数秒的恢复窗口。
- 基线的失败保留隐藏只在 `pkg/servers/e2b/sandbox.go` 的 `getSandboxOfUser` 中做，`cache.ListSandboxes` 和 `cache.CountActiveSandboxes` 另有过滤。实现把查找层的隐藏移到 `sandboxcr`，因此覆盖全部 Manager 和 Infra 查找调用方，包括 traffic token 签发。
- 仓库 E2E 使用 SDK 2.7.0、2.9.0、2.10.0 和 latest。旧版本不重试，因此 E2E 不会因本次改动获得自动重试。
