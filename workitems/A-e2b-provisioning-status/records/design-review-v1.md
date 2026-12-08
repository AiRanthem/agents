# 工作项 A 正式设计 v1 独立评审

2026-12-08，评审者 Qoder 在本次独立只读会话中审查，未参与 v1 的设计编写或实质修订。用户授权本次评审及项目结果登记。本报告不声明跨模型评审。

**结论为 Design changes required（需要修订）。** 一项高优先级问题使当前设计无法满足已批准的“保留失败的沙箱继续返回 404”约定。其余已核查的主要行为、上游状态码和 SDK 映射可以落实。修订及其受影响范围需要独立复审。

## 阻塞发现

### 高｜失败保留的 provisioning 沙箱会从 404 变成 409／500

v1 约定，实际状态为 `provisioning` 且不在期望集合内时，`SandboxManager.GetSandbox` 返回 `ErrorConflict`；同时明确要求“保留失败的沙箱：404”不变。[状态分类](https://github.com/AiRanthem/agents/blob/e0b9280e5a4ac6447236a057239fbc455055b489/workitems/A-e2b-provisioning-status/spec.md#状态判定的归属) · [保持不变的结果](https://github.com/AiRanthem/agents/blob/e0b9280e5a4ac6447236a057239fbc455055b489/workitems/A-e2b-provisioning-status/spec.md#保持不变的结果)

这两条规则在一个现有状态组合上冲突：失败保留路径只添加 `agents.kruise.io/reserved-failed-sandbox=true` 标签及可选回收期限，不把 Sandbox 改为终态。[失败保留写入](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/lifecycle/claim/engine.go#L526-L583) 因此，已认领对象可以同时具有该标签、`status.phase=Running` 和 `Ready=False`；状态推导会得到 `provisioning`。[状态推导](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/utils/utils.go#L289-L306)

在此对象上调用 connect 时，Manager 先执行状态过滤并返回错误，API 的失败保留标签检查只在 Manager 成功后才执行。[Manager 状态过滤](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/sandbox-manager/api.go#L248-L263) · [API 标签检查](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/servers/e2b/sandbox.go#L69-L85) 按 v1 实施会得到 `ErrorConflict`，connect 返回 409；`/timeout` 再把非 404 转成 500。[lookup 映射](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/servers/e2b/sandbox.go#L91-L104) · [timeout 映射](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/servers/e2b/timeout.go#L35-L47) 基线在相同场景由 `ErrorBadRequest` 得到 404，所以这是本设计引入的回归，也违反其明确的兼容保证。

修订须保证失败保留标签优先于 `provisioning` 的冲突分类，或以等效路径让这类对象继续返回 404；Delete 对 404 的既有 204 处理也须保持不变。验收至少增加“已认领、失败保留、Running、Ready=False”的 connect 和 timeout 用例。若改为允许 409／500，则属于变更用户已批准的约定，需要用户另行决定。

## 非阻塞发现

- **低｜409 的规范示例缺少可核验依据。** 设计称规范示例包括 `Sandbox "sandboxid" is being paused` 和 `Sandbox "sandboxid" is being killed`。本次核对的 E2B `9577e02e` 及既有固定版本 `4811446c` 均未包含这两段示例；409 的通用响应只写明 `Conflict`。五个接口声明 409 的事实仍成立，不影响所选状态码。修订时删除该例证或换成实际存在的过渡状态依据。[设计表述](https://github.com/AiRanthem/agents/blob/e0b9280e5a4ac6447236a057239fbc455055b489/workitems/A-e2b-provisioning-status/spec.md#上游契约依据) · [当前通用 409 响应](https://github.com/e2b-dev/E2B/blob/9577e02ec2bd0ef5f438a151f812a7d04bbc36e3/spec/openapi.yml#L388-L418)
- **低｜“任何 SDK 版本都不会重试 409”表述过宽。** 当前 Python SDK 默认只重试 429、502、503、504，但收到 `Should-Retry: true` 时可重试包括 409 在内的其他状态；设计备选方案也已承认这一点。本设计不新增该响应头，因此行为结论不变。已知限制可收窄为“本设计的 409 不带 `Should-Retry`，默认重试集合不包含 409”。[已知限制](https://github.com/AiRanthem/agents/blob/e0b9280e5a4ac6447236a057239fbc455055b489/workitems/A-e2b-provisioning-status/spec.md#已知限制与复审条件) · [重试实现](https://github.com/e2b-dev/E2B/blob/9577e02ec2bd0ef5f438a151f812a7d04bbc36e3/packages/python-sdk/e2b/retry.py#L63-L83)

## 覆盖与验证

- 枚举了基线中 `Manager.GetSandbox` 的生产调用方。带状态过滤的调用都经过 `getSandboxOfUser`；流量令牌调用传空状态集合，不受新分类影响。继续枚举 `getSandboxOfUser` 后，影响面覆盖 Pause、Describe、Delete、Resume、v1/v2 Connect、Timeout、Snapshot、Network 和 Browser；v1/v2 Connect 共用处理函数，原生及 `/kruise/api` 别名共用注册入口。[lookup 入口](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/servers/e2b/sandbox.go#L57-L88) · [路由](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/servers/e2b/routes.go#L48-L94)
- 核查了真实不存在、他人拥有、dead、expired、creating、available、读取失败和 ID 冲突路径。除上述失败保留反例外，新的 `ErrorConflict` 分支不改变这些结果。Pause、Describe、Delete 的期望集合包含 `provisioning`，List 不走该 Manager 查询。
- 核对了恢复窗口和首发请求。Running 且未 Ready 推导为 `provisioning`；Paused 和 Resuming 推导为 `paused`；恢复任务等待 `Ready=True`。设计不改变首发恢复请求的等待路径。[恢复阶段](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/controller/sandbox/core/common_control.go#L310-L321) · [恢复等待](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/cache/tasks.go#L87-L107)
- 核对了固定 E2B 提交 `9577e02e` 的 OpenAPI 和 Python SDK。connect、v2 connect、resume、snapshots、network 声明 409；timeout 声明 500 但未声明 409。SDK 对 connect 的 404 特判为 `SandboxNotFoundException`，409 经通用路径成为带 `status_code=409` 的 `SandboxException`；503 的 `ServiceBusyException` 不属于 `SandboxException`。不新增 `error_code` 可避免 `GuestUnresponsiveException` 误映射。[connect 映射](https://github.com/e2b-dev/E2B/blob/9577e02ec2bd0ef5f438a151f812a7d04bbc36e3/packages/python-sdk/e2b/sandbox_sync/sandbox_api.py#L368-L404) · [通用异常映射](https://github.com/e2b-dev/E2B/blob/9577e02ec2bd0ef5f438a151f812a7d04bbc36e3/packages/python-sdk/e2b/api/__init__.py#L156-L219) · [异常层级](https://github.com/e2b-dev/E2B/blob/9577e02ec2bd0ef5f438a151f812a7d04bbc36e3/packages/python-sdk/e2b/exceptions.py#L45-L60)
- 现有 `TestConnectSandboxProvisioningClaimedSandbox` 和 `TestResumeSandbox/running not-ready sandbox` 锁定旧 404，实现时需要更新。Manager 的新错误分类、其余状态不变及上述失败保留组合也需要直接覆盖。

本次依据原始 Issue #296、项目约定、固定源码和上游文件做静态核查，未修改源码，未运行 Go 测试、SDK 回放或集群实验。结论只覆盖设计 v1，不代表实现审查、人工验收或实施授权。

| 审查对象 | 核验标识 |
| --- | --- |
| 项目候选提交 | `e0b9280e5a4ac6447236a057239fbc455055b489` |
| `requirement.md` SHA-256 | `80e42130ec20c9e73c64f6594bcca943e64a64e892c03c91c57b12fff784cbc6` |
| `spec.md` v1 SHA-256 | `2606a3629a9c8e5b39e229e2620daf847e3de0526daff90a1c6c316b73ebcb43` |
| Agents 源码基线 | `3008a6bf83a25f255930c85fe49e0641a8ee5295` |
| E2B OpenAPI 与 Python SDK 核对版本 | `9577e02ec2bd0ef5f438a151f812a7d04bbc36e3` |
