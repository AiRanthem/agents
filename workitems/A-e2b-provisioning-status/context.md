# 工作项 A 上下文

2026-12-08，用户批准[正式设计 v1](spec.md)，范围限定为修正错误的状态码。[决定](decision.md)记录批准来源与范围选择。Qoder 在独立只读会话中完成[设计评审](records/design-review-v1.md)，结论为 `changes-required`：失败保留且处于 `provisioning` 的沙箱会从约定的 404 变成 409／500，须修订该例外并独立复审。设计状态保持 `review-pending`，源码实现、集群验证和人工验收均未开始。

## 设计依据

- 核查基线为上游 `master` 的 `3008a6bf83a25f255930c85fe49e0641a8ee5295`，于 2026-12-08 刷新取得。`liveSandboxStates` 只放行 `running` 和 `paused`；Manager 对其他状态返回 `ErrorBadRequest`；`getSandboxErrorCode` 把除 `ErrorInternal` 外的失败映射成 404。[状态集合与错误映射](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/servers/e2b/sandbox.go#L43-L104) · [Manager 状态校验](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/sandbox-manager/api.go#L226-L263)
- 恢复窗口的来源：`EnsureSandboxResumed` 先把 `status.phase` 置为 `Running` 并以 `syncReadyCondition=false` 同步状态，`Ready=True` 由 `EnsureSandboxUpdated` 在 Pod 就绪、运行时初始化、CSI 重新挂载和 resume 后置钩子之后发布。窗口内 `GetSandboxState` 报告 `provisioning`。[恢复阶段](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/controller/sandbox/core/common_control.go#L310-L321) · [状态推导](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/utils/utils.go#L269-L307)
- 发起恢复的请求不受影响，因为 `NewSandboxResumeTask` 等到 `Ready=True`。`Paused` 和 `Resuming` 阶段的状态是 `paused`，在期望集合内。[恢复等待任务](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/cache/tasks.go#L87-L107)
- 仓库指令 `pkg/servers/e2b/AGENTS.md` 要求改动状态码前查阅上游 E2B OpenAPI 规范。按 `e2b-dev/E2B` 的 `spec/openapi.yml`，409 在 connect、resume、snapshots、network 上都有声明，在 `/timeout` 上没有；503 在 network 和 `/timeout` 上都没有声明。[E2B OpenAPI 规范](https://github.com/e2b-dev/E2B/blob/main/spec/openapi.yml)
- E2B Python SDK：`RETRYABLE_STATUSES` 为 429、502、503、504，默认重试 3 次，退避合计约 0.35–0.7 秒；409 不重试。404 在 connect 上映射成 `SandboxNotFoundException`；409 映射成带 `status_code` 的 `SandboxException`；503 映射成 `ServiceBusyException`，后者不是 `SandboxException` 子类。旧 SDK（2.25.0 及更早）没有重试，异常也没有 `status_code`。[重试策略](https://github.com/e2b-dev/E2B/blob/main/packages/python-sdk/e2b/retry.py) · [异常映射](https://github.com/e2b-dev/E2B/blob/main/packages/python-sdk/e2b/api/__init__.py) · [异常层级](https://github.com/e2b-dev/E2B/blob/main/packages/python-sdk/e2b/exceptions.py)
- Issue 原文称“SDK 也不会重试 409 或 503”。这对 2.25.0 成立，对当前 SDK 不成立。当前 SDK 会重试 503，但重试窗口覆盖不了数秒的恢复窗口。
- 现有测试锁定当前行为，实现时需要更新：`pkg/servers/e2b/services_test.go` 的 `TestConnectSandboxProvisioningClaimedSandbox`，以及 `pkg/servers/e2b/pause_resume_test.go` 的 `TestResumeSandbox` 中 `running not-ready sandbox` 用例。
- 仓库 E2E 使用 SDK 2.7.0、2.9.0、2.10.0 和 latest。旧版本不重试，因此 E2E 不会因本次改动获得自动重试。
