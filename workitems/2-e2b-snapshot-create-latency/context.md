# 当前进展

Qoder 已按用户“进行彻底重构”的授权完成本地实现和验证。模板与 checkpoint 的有限等待完全位于 cache，E2B 只经 Manager 并行选择来源，Infra 不再维护查询等待。独立评审、人工验收、源码提交、推送、PR 和实际集群验证均未进行。

## 源码身份

- 工作树：`worktrees/2-e2b-snapshot-create-latency`。
- 分支：`fix/e2b-snapshot-create-latency-261214`。
- 基线和当前 HEAD：`c4549dc98cd13c66638fbce3bf1535223af9167b`。沿用原有隔离工作树，本轮未另建分支或变基。
- 源码为本地未提交差异。`git diff --binary HEAD` 的 SHA-256：`c51ebc492134be9869bf3985cb3323ee25ef62270a590e536fcab24e47ff67f9`。
- 相对基线共 15 文件，536 行新增、284 行删除，含两份保留的 harness 改动。原测试 cache 文件和具体 Infra 文件均恢复至基线；没有保留旧 `SkipWait` 或 Infra 轮询实现。

## 实际行为与决定

E2B 经 Manager 并行、各一次查询模板和 checkpoint。任一命中即选择对应创建方式，并取消另一条查找；创建阶段保留原请求 context。两条查询各发送一次结果，容量为 2 的结果通道允许请求结束后发送，不会阻塞。E2B 不导入 cache 轮询工具或传入读取控制开关。

`cache.GetCheckpoint` 和 `PickSandboxSet` 都调用私有 `pollUntilVisible`。首次立即读取，仅未命中时每 100 毫秒重查，最多等待 5 秒；窗口结束作最后一次观察。读取错误或父 context 结束立即退出。checkpoint 查询不再使用 singleflight，各调用者独立计时和取消。Infra 的 `HasTemplate` 和 `HasCheckpoint` 仅委托 cache 并转换未命中，接口未扩展。

核对发现 `SkipWaitCheckpoint` 没有生产赋值，仅两个测试设置。已删除该字段、clone 和删除路径的 checkpoint 查询重试、专用删除 backoff，以及已无人使用的 `utils.CacheBackoff`。两条路径只发起一次 cache 查询，不形成嵌套等待；实例创建、就绪、配额和清理的业务重试未改。用户已接受原较长 clone 查询等待和原较短删除查询等待统一为最多 5 秒，读取错误立即返回。

E2B 独立兜底仍为 6 秒，避免与底层 5 秒窗口同时截止而丢掉末次观察；正常持续未命中仍在约 5 秒返回。有读取错误且没有可用来源时返回 500，正常未命中和无已观察读取错误的兜底结束保持 400。父请求取消或超时不转换成未找到。删除的正常缺失仍映射为 204，关联 SandboxTemplate 缺失不阻止 checkpoint 删除。

保留现有 E2B 和 Infra harness：同一查询范围内两类标识不重名，由具体 Infra 保证，E2B 不处理冲突或优先级。测试后两份 harness 的文字调整未改变 Go 源码或上述行为，不使 Go 验证结果失效。本轮未增加冲突防御机制。有限等待不保证任意传播延迟下成功，也不证明资源在权威存储中不存在。

## 验证

命令均在上述源码工作树执行，工具链 `go1.26.3 darwin/arm64`。以下检查实际通过，绑定上述最终源码差异。

```sh
go test -mod=readonly ./pkg/cache ./pkg/servers/e2b ./pkg/sandbox-manager/infra/sandboxcr -run '^(TestCacheLookupWait|TestGetCheckpointIndependentCalls|TestPickSandboxSetIndependentCalls|TestCreateSandboxWaitsForEitherSource|TestInfra_HasCheckpointWait|TestInfra_HasCheckpointIndependentCalls|TestInfra_CloneSandboxTinyTimeoutStillAttempts|TestFindCheckpointAndTemplateById_NamespaceScoped|TestInfra_DeleteCheckpoint_MissingTemplateDeletesCheckpoint)$' -count=1
go test -mod=readonly -race ./pkg/cache ./pkg/servers/e2b ./pkg/sandbox-manager/infra/sandboxcr -run '^(TestCacheLookupWait|TestGetCheckpointIndependentCalls|TestPickSandboxSetIndependentCalls|TestCreateSandboxWaitsForEitherSource|TestCreateSandbox_TopLevelLookupErrors|TestInfra_HasCheckpointWait|TestInfra_HasCheckpointIndependentCalls|TestInfra_CloneSandboxTinyTimeoutStillAttempts|TestFindCheckpointAndTemplateById_NamespaceScoped|TestInfra_DeleteCheckpoint_MissingTemplateDeletesCheckpoint)$' -count=5
go test -mod=readonly ./pkg/cache ./pkg/cache/cachetest -count=1
go test -mod=readonly ./pkg/servers/e2b -run '^(TestCloneSandbox|TestCreateSandboxMemoryPersistence|TestDeleteTemplate|TestGetTemplate|TestE2BNetworkLegacyRejectsWildcardAllowOut)$' -count=1
go test -mod=readonly ./pkg/sandbox-manager/infra/sandboxcr -run '^(TestInfra_CloneSandbox.*|TestInfra_DeleteCheckpoint.*|TestInfra_ClaimSandboxWithNamespace|TestInfra_HasCheckpointLookupErrors|TestFindCheckpointAndTemplateById_NamespaceScoped)$' -count=1
go test -mod=readonly ./pkg/lifecycle/claim -run '^(TestClaimCreationOutcomes|TestNewSandboxFromSandboxSet_TemplateRef|TestPickAnAvailableSandbox_.*)$' -count=1
go vet ./pkg/cache ./pkg/sandbox-manager/infra/sandboxcr ./pkg/servers/e2b
```

`gofmt` 和 `git diff --check` 通过。统一的缓存表驱动测试覆盖模板和 checkpoint 的已有及延迟可见、末次观察、完整窗口未命中、读取错误和取消。短期限 clone 测试验证实际执行一次查找并按 context 结束，不依赖跳过等待开关；删除测试通过真实延迟发布 checkpoint 验证缓存等待和缺失模板行为，不再模拟接口连续返回未命中。

## 交付边界

发布范围仅限项目管理记录。源码工作树和分支保留供后续评审与交付，未提交或推送源码，未创建 PR，未清理资源。测试通过不代替独立评审、人工验收或真实 informer 与集群验证。
