# 当前进展

Qoder 已按用户于 2026-12-14 确认的修订设计完成本地实现和验证，替换 Codex 的旧共享 cache 轮询方案。独立评审、人工验收、源码提交、推送、PR 和实际集群验证均未进行。

## 源码身份

- 工作树：`worktrees/2-e2b-snapshot-create-latency`。
- 分支：`fix/e2b-snapshot-create-latency-261214`。
- 基线和当前 HEAD：`c4549dc98cd13c66638fbce3bf1535223af9167b`。该工作树由原实现从成功刷新的 `upstream/master` 建立，本轮沿用，未另建分支或变基。
- 源码为本地未提交差异。`git diff --binary HEAD` 的 SHA-256：`0cc485e68a9a1776f484f984c9c7be677a3b3ac5073a848c081b43917a8443a1`。
- 相对基线共 12 文件，366 行新增、68 行删除，含两份用户要求修改的 harness。原测试 cache 文件恢复至基线，没有保留旧 `SkipWait` 修改。

## 实际行为

E2B 经 Manager 并行、各一次查询模板和 checkpoint。任一命中即选择对应创建方式，并取消另一条查找；创建阶段保留原请求 context。两条查询各发送一次结果，容量为 2 的结果通道允许请求结束后发送，不会阻塞。E2B 不再导入 cache 轮询工具或传入缓存读取开关。

`HasTemplate` 保留原有底层等待。具体 `sandboxcr.Infra.HasCheckpoint` 首次立即读取，仅未命中时每 100 毫秒重查，最多等待 5 秒；窗口结束作最后一次观察。读取错误或父 context 结束立即退出。`cache.GetCheckpoint` 去掉该查询的 singleflight，保留单次读取和原命名空间索引，避免请求继承另一个调用者的 context 或等待；已有 clone、删除的重试未增加嵌套等待。

首轮测试发现 E2B 与底层都在第 5 秒截止时会丢失末次命中。E2B 独立兜底设为 6 秒，底层仍只等待 5 秒；正常持续未命中仍在第 5 秒返回。没有可用来源且观察到读取错误时返回 500，正常未命中和无已观察读取错误的兜底结束保持 400。父请求取消或超时保留其错误，不转换成未找到。

用户明确由具体 Infra 保证同一查询范围内模板名与 checkpoint ID 不重名，E2B 不增加冲突处理或优先级。该约束分别写入 `pkg/servers/e2b/AGENTS.md` 和 `pkg/sandbox-manager/infra/AGENTS.md`。有限等待不保证任意传播延迟下成功，也不证明资源在权威存储中不存在。

## 验证

命令均在上述源码工作树执行，工具链 `go1.26.3 darwin/arm64`。最终源码的以下验证实际通过；首次 5 秒 API 兜底丢失末次快照的测试失败已由最终实现修复。

```sh
go test -mod=readonly ./pkg/cache ./pkg/servers/e2b ./pkg/sandbox-manager/infra/sandboxcr -run '^(TestGetCheckpointIndependentCalls|TestPickSandboxSetWait|TestPickSandboxSetIndependentCalls|TestCreateSandboxWaitsForEitherSource|TestInfra_HasCheckpointWait|TestInfra_HasCheckpointIndependentCalls)$' -count=1
go test -mod=readonly -race ./pkg/cache ./pkg/servers/e2b ./pkg/sandbox-manager/infra/sandboxcr -run '^(TestGetCheckpointIndependentCalls|TestPickSandboxSetWait|TestPickSandboxSetIndependentCalls|TestCreateSandboxWaitsForEitherSource|TestCreateSandbox_TopLevelLookupErrors|TestInfra_HasCheckpointWait|TestInfra_HasCheckpointIndependentCalls)$' -count=5
go test -mod=readonly ./pkg/cache ./pkg/cache/cachetest -count=1
go test -mod=readonly ./pkg/servers/e2b -run '^(TestCloneSandbox|TestCreateSandboxMemoryPersistence|TestDeleteTemplate|TestGetTemplate|TestE2BNetworkLegacyRejectsWildcardAllowOut)$' -count=1
go test -mod=readonly ./pkg/sandbox-manager/infra/sandboxcr -run '^(TestInfra_CloneSandbox|TestInfra_DeleteCheckpoint.*|TestInfra_ClaimSandboxWithNamespace)$' -count=1
go test -mod=readonly ./pkg/sandbox-manager/infra/sandboxcr -run '^TestInfra_HasCheckpointLookupErrors$' -count=1
go vet ./pkg/cache ./pkg/sandbox-manager/infra/sandboxcr ./pkg/servers/e2b
```

`gofmt` 和 `git diff --check` 通过。新增或修订的测试覆盖已有及延迟可见的来源、末次观察、另一分支读取错误不阻止成功、持续未命中、父请求期限、6 秒 API 兜底、原创建 context 保留，以及底层并发查询的独立等待和取消。删除仅针对同名优先级的旧方案用例；原 clone 缺失用例由来源选择的持续未命中用例覆盖。

## 交付边界

发布范围仅限项目管理记录。源码工作树和分支保留供后续评审与交付，未提交或推送源码，未创建 PR，未清理资源。测试通过不代替独立评审、人工验收或真实 informer 与集群验证。
