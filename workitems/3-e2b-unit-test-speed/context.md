# E2B 单测提速调查与进展

## 实现交接

Codex 于 2026-12-15 实现用户批准的[设计 v1](spec.md)。[独立实现评审](#独立实现评审)指出的问题已修复，[独立实现复审通过](#独立实现复审)。独立设计评审和人工验收均未进行。源码已提交至 [PR #1398](https://github.com/openkruise/agents/pull/1398)。

- 源码为 OpenKruise Agents，开发树 `worktrees/3-e2b-unit-test-speed`，分支 `test/e2b-unit-test-speed-261215`。刷新 `upstream/master` 后核验基线与 HEAD 均为 `f6a88387a2ec5ae6f9c65c4b619ad1d3e35318ea`。相较设计调查使用的基线，`pkg/cache`、`pkg/servers/e2b` 和 `pkg/sandbox-manager/infra/sandboxcr` 没有上游差异。
- 变更覆盖 E2B 测试与 `pkg/cache/cachetest`。Clone 使用本地 Runtime 完成挂载，并从已创建的 Sandbox 读取鉴权注解。生命周期模拟成功写入 Sandbox 状态后通知对应等待方，等待条件由现有实现判断。同步可见的 fake cache 结果直接检查。
- 提交前的 10 个跟踪文件差异 SHA-256 为 `2bb71078a92d67563552792235749a2a8d571e9ba5c223bc5d4fb2558ccc44b4`，无未跟踪源码文件。提交相对基线的差异指纹与复审一致。

## 源码交付

2026-12-15，按用户要求将源码提交 `7ed437b9928bcb35c274ab1183e89c60f7dfa418` 推送到 `AiRanthem/agents:test/e2b-unit-test-speed-261215`，创建指向 `openkruise/agents:master` 的普通 [PR #1398](https://github.com/openkruise/agents/pull/1398)。已回读远端分支和 PR，提交 SHA 一致，PR 开放，CI 正在运行。人工验收待确认。

## 评审修复

2026-12-15，用户要求修复评审发现的问题。Codex 仅在 `CreateCheckpointAndTemplateInNamespace` 为直接查询设置 1 秒超时，生产缓存未改动。用临时 Go overlay 只将查询 ID 换为不存在的值，`TestListSnapshotsNamespaceIsolationWithSameCheckpointID` 修复前耗时 5.06 秒，修复后耗时 1.06 秒，均按预期报错。移除故障后定向测试通过。

按下方主包计时命令连续三次通过，耗时 13.863、13.946、13.961 秒，中位数 **13.946 秒**。`go test -mod=readonly -race -count=1 -timeout=2m ./pkg/servers/e2b ./pkg/cache/cachetest` 通过。

## 独立实现复审

2026-12-15，Codex 独立主审 `review`（GPT-6.2 Sol，xhigh）按用户指定的单 agent 模式，在未参与实现或修复、未接收旧评审结论的新会话中，依据需求及设计 v1 审查[实现交接](#实现交接)所列基线 `f6a88387a` 和完整未提交差异 `2bb71078…`。复核前后 10 个文件的差异指纹一致。结论为 **pass**。

Checkpoint 测试查询保留 1 秒上限。Clone 成功分支要求创建成功并回读实例，失败分支保留 400、500 及错误内容断言。模拟器沿用真实等待条件，覆盖通知先后顺序、未就绪、冲突、多个等待方、对象隔离、取消与超时，并保留并发延长期限和协程回收检查。未发现生产行为、安全或测试覆盖方面的阻塞问题。

**低 · 非阻塞。** `pkg/cache/cachetest/cachetest.go:101–110` 在状态更新返回成功后向等待方传递入参。controller-runtime v0.25.3 的 fake client 对 `DryRunAll` 返回成功却不保存状态，传入 `WithSubResourceBody` 时还可能写入另一对象。因此等待方可能误判已就绪或错过实际状态。当前 E2B 用例均使用普通更新。此项根据源码确认，未运行这两种特殊选项的复现。建议让等待方收到通知后重读已保存的状态。

复审在开发树使用 Go 1.26.3、darwin/arm64 重新验证。

- 构建缓存预热后按[实现验证](#实现验证)的主包命令连续三次通过，耗时 13.719、13.896、14.032 秒，中位数 **13.896 秒**。
- `go test -mod=readonly -race -count=1 -timeout=120s ./pkg/servers/e2b/... ./pkg/cache/cachetest` 通过。状态通知、暂停后并发 Connect、Resume 防止过期 Connect 缩短期限三个用例另以 `-race -count=20` 通过。
- 另 9 个直接调用包按[独立实现评审](#独立实现评审)所列范围使用 `go test -mod=readonly -p=1 -count=1 -timeout=180s` 通过。变更文件的 `gofmt -l` 和 `git diff --check HEAD` 均无输出。

## 实现验证

以下为修复前差异 `701bb9ba0675ed82ca8b30180f7dbceff4f8baa2e9c9172833a5ac8f41409c15` 的验证。

本机 Go 1.26.3、darwin/arm64。预热 Go 构建缓存后，在开发树分别执行三次 `go test -mod=readonly -count=1 -json -timeout=75s ./pkg/servers/e2b`，均通过，包耗时为 13.909、13.940、15.343 秒，中位数 **13.940 秒**。同一上游基线通过一次完整主包测试，包耗时 103.279 秒。Clone 鉴权由 60.02 秒降到约 0.02 秒。

- `go test -mod=readonly -race -count=1 -timeout=2m ./pkg/servers/e2b/... ./pkg/cache/cachetest` 全部通过。并发连接期限、手动暂停保留、恢复期限以及状态通知四组场景另以 `-race -count=20` 通过。
- 共享测试设施的调用包以 `go test -mod=readonly -count=1 -timeout=3m` 回归，范围为 `pkg/cache/...`、`pkg/controller/sandboxclaim` 及其 `core`、`pkg/lifecycle/claim`、`pkg/sandbox-gateway/{filter,wake}`、`pkg/sandbox-manager` 及其 `infra/sandboxcr`、`pkg/utils/csiutils`。Manager 与 E2B 并发执行时共用 7789 端口，Manager 单独重跑通过，其余包均在首轮通过。
- 状态通知回归覆盖状态先写入、等待先开始、写入冲突、恢复未就绪、同名对象隔离、同对象多个等待方及取消与超时。用临时 Go overlay 去掉通知后，该用例因活跃等待方超时而失败。最终源码通过 `gofmt` 和 `git diff --check`。

## 独立实现评审

2026-12-15，Codex 在未参与实现或修复的独立会话中按用户指定的单 agent 模式审查设计 v1 对应的全部 10 个文件。评审基线为 `f6a88387a`，对象为[实现验证](#实现验证)中的修复前差异。结论为 **changes-required**。

**中等 · Checkpoint 查找失败时的等待上限变长。** 基线的 `CreateCheckpointAndTemplateInNamespace` 用 `require.Eventually` 将检查限制在 1 秒。修复前 `pkg/servers/e2b/core_test.go:958` 直接传入 `t.Context()`。如果写入的 Checkpoint 无法按 ID 查到，`pkg/cache/cache.go:375–416` 的 `GetCheckpoint` 会轮询 5 秒才返回未找到。每次失败会多等约 4 秒，未保留[设计要求的失败等待上限](spec.md#其余等待)。建议只给这次测试查询设置 1 秒的 context 超时，保留直接检查和生产缓存行为。修正后按单 agent 模式复审。

静态对照了调用链和基线。另以 `go test -mod=readonly -count=1 -race -v -run '^TestCacheLookupWait$/^checkpoint$' ./pkg/cache` 验证了已有虚拟时间断言，立即可见、延迟可见和持续不可见三个场景均通过，持续不可见时为 5 秒。未修改 E2B 夹具来制造索引故障。

本轮在开发树使用 Go 1.26.3 重新验证。Clone 通过真实创建结果检查鉴权注解，保留 400 和 500 错误断言。状态通知沿用现有等待条件和版本检查，取消、冲突、跨命名空间隔离、模拟协程回收及并发延长期限未发现其他阻塞问题。变更限于测试和测试设施。

- 按[实现验证](#实现验证)的主包计时命令连续运行三次，均通过，耗时 13.511、13.521、13.413 秒，中位数 **13.511 秒**。
- `go test -mod=readonly -race -count=1 -timeout=2m ./pkg/servers/e2b/... ./pkg/cache/cachetest` 通过。状态通知、暂停后并发连接、Connect 和 Resume 的期限下限及占位值测试各以 `-race -count=20` 通过。
- 另外 9 个直接调用包用 `go test -mod=readonly -count=1 -timeout=3m` 通过，范围同上文调用方清单，其中缓存包只跑 `pkg/cache`。变更文件的 `gofmt -l` 和 `git diff --check HEAD` 均无输出。

## 计时证据

- 本机 Go 1.26.3，已有工作树 `A-e2b-provisioning-status` 的 `b71a4009e`，运行 `go test -mod=readonly -count=1 -json ./pkg/servers/e2b/...`。主包耗时 104.051 秒，子包均通过。主包的 `TestReadyBeforeConfig` 和 `TestControllerStartupWaitsForInitialSandboxRoutes` 首次失败，定向复跑均通过，原因未确定。这次采样只用于定位耗时。
- 上游 `9bf6415e` 的 [CI 单测](https://github.com/openkruise/agents/actions/runs/49454804640/job/152237010350)通过，E2B 主包耗时 125.558 秒。CI 启用竞态检测和全仓覆盖统计，不能与本机样本直接计算提速比例。
- 调查时上游 master 为 `eeb8f2ac1eb20ee2661b60a563029496f58c2a3a`。与 `9bf6415e` 相比，E2B 包没有变化，共享测试 Runtime 的初始化处理有更新。后续开发按项目基线规则重新核验上游。

## 主要证据

| 本机样本 | 耗时 | 核对结果 |
| --- | ---: | --- |
| `TestCreateSandboxWithClone_StorageAuthHook` | 60.02 秒 | [鉴权用例](https://github.com/openkruise/agents/blob/eeb8f2ac1eb20ee2661b60a563029496f58c2a3a/pkg/servers/e2b/create_test.go#L2315-L2460)与本机测试函数相同。两个子例在捕获注解后继续挂载，未指定本地 Runtime，忽略 Clone 返回错误。[CSI 调用](https://github.com/openkruise/agents/blob/eeb8f2ac1eb20ee2661b60a563029496f58c2a3a/pkg/utils/runtime/csi.go#L52-L78)超时为 30 秒。相邻 `TestCloneSandboxWithCSIMountFromCheckpointAnnotation` 已使用本地 Runtime。 |
| 暂停、恢复、连接等 13 项生命周期测试 | 合计 26.78 秒 | [模拟控制器](https://github.com/openkruise/agents/blob/eeb8f2ac1eb20ee2661b60a563029496f58c2a3a/pkg/cache/controllers/test_helpers.go#L244-L286)每 500 毫秒处理一次注册对象。[等待逻辑](https://github.com/openkruise/agents/blob/eeb8f2ac1eb20ee2661b60a563029496f58c2a3a/pkg/cache/utils/wait.go#L173-L207)会注册等待方并读取当前状态。合计包含实际处理时间。 |
| `TestListSandboxes` | 2.43 秒 | [用例循环](https://github.com/openkruise/agents/blob/eeb8f2ac1eb20ee2661b60a563029496f58c2a3a/pkg/servers/e2b/list_test.go#L181-L223)中即使未创建实例也休眠 200 毫秒，随后还会检查状态。耗时与暂停等待存在交叠。 |
| `TestDeleteTemplate` | 4.97 秒 | 本机旧分支存在真实重试，上游[已使用虚拟时间](https://github.com/openkruise/agents/blob/eeb8f2ac1eb20ee2661b60a563029496f58c2a3a/pkg/servers/e2b/templates_test.go#L220)，不计入预期新增收益。 |

当前依赖 testify v1.12.1 的 `Eventually` 首次立即检查。建池检查的 100 毫秒轮询间隔不能直接算作每次固定开销。
