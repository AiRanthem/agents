# E2B 单测提速调查与进展

2026-12-15 已批准[设计 v1](spec.md)。待独立设计评审授权。尚未创建开发分支或工作树，20 秒目标尚未验证。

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
