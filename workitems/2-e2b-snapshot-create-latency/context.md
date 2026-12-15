# 当前进展

2026-12-15，用户确认「已经合入，工作项2完成」。[PR #1390](https://github.com/openkruise/agents/pull/1390) 已合入 `openkruise/agents:master`，[Issue #1386](https://github.com/openkruise/agents/issues/1386) 已关闭。工作项已验收并结项。

## 2026-12-15 评审修正

- furykerry 的两轮评审指出同名约束未被强制执行，以及查找预算耗尽时返回 400 的含义。用户确认保留接口层的 400 兜底，并要求说明 E2B 可以在 Infra 查询仍运行时结束等待。已在代码内分别说明末次读取与预算到期行为，并将两处同名约束文档对齐到实际查找。 [第一轮评审](https://github.com/openkruise/agents/pull/1390#pullrequestreview-6342991196) · [第二轮评审](https://github.com/openkruise/agents/pull/1390#pullrequestreview-6343062774)
- 独立 Codex 会话按仓库 `code-review` 技能对照合并基线审查完整 18 文件差异，结论为 pass，严重问题和警告均为零。评审差异 SHA-256 为 `368877a24196aacb97a5b1ee57651e010825ece49d9d823471d596ac9b2422cc`，与已推送提交一致。
- Cache、E2B、SandboxCR Infra、Manager 四包定向竞态测试通过，`TestCacheLookupWait` 和 `TestCreateSandboxWaitsForEitherSource` 在最终版本重复五次通过。`gofmt`、`goimports`、`git diff --check` 通过。对最新上游 `master` `cd45be7b8470128931b30e1375f1579b9e2a65c2` 的本地合并预检通过。

## 初始交付的源码身份

- 工作树：`worktrees/2-e2b-snapshot-create-latency`。
- 分支：`fix/e2b-snapshot-create-latency-261214`。
- 基线为 `c4549dc98cd13c66638fbce3bf1535223af9167b`，源码提交为 `dc9efbf96fc86bf5847b4e5c21cd98bf0dc76710`。沿用原有隔离工作树，保留终审基线。
- 终审目标为 18 个已暂存文件，新增 599 行、删除 359 行，无其他未暂存或未跟踪源码。`git diff --binary HEAD` 的 SHA-256 为 `62755a7ae2fde55749c4d514305d2c1b212f49a1b29d76daca5d0a120e2117fe`。

## 初始实现独立终审

Codex 未参与实现或修复，按 [2026-12-14 批准的需求与决定](requirement.md) 对照基线审查全部差异。并行选择、独立取消、缓存末次观察、读取失败、命名空间与 selector、授权、配额、业务重试和删除清理均已核对。沿用同一范围内两类标识不重名的前提。

**唯一兼容性问题已关闭**。原终审记录 `955dab9` 将 clone 再查缺失从 500 变为 400 列为待确认项。用户明确认可该变化。Codex 核验源码指纹未变，复核 `pkg/sandbox-manager/infra/sandboxcr/clone.go:289-290` 的 `ErrorNotFound` 分类和 `pkg/servers/e2b/create.go:352-355,66-67` 的 HTTP 映射，确认符合更新后的约定。复用同一版本的检查结果，无需修改实现。

`pkg/sandbox-manager/api_test.go:1397` 已改为期待新分类。Manager 测试与 HTTP 映射测试分别验证了两段行为，未在同一请求中模拟并发删除。建议补充首次命中、二次缺失的 HTTP 回归，区分首次双未命中的 400。

终审在上述工作树使用 Go 1.26.3 执行以下定向检查，均通过。源码指纹在审查前后相同。未运行集群 E2E。

```sh
go test -mod=readonly -race ./pkg/cache ./pkg/servers/e2b ./pkg/sandbox-manager/infra/sandboxcr ./pkg/sandbox-manager -run '^(TestCacheLookupWait|TestGetCheckpointIndependentCalls|TestPickSandboxSetIndependentCalls|TestCache_GetCheckpoint.*|TestCreateSandboxWaitsForEitherSource|TestCreateSandbox_TopLevelLookupErrors|TestInfra_HasCheckpoint.*|TestInfra_CloneSandboxTinyTimeoutStillAttempts|TestFindCheckpointAndTemplateById_NamespaceScoped|TestInfra_DeleteCheckpoint.*|TestSandboxManager_CloneSandbox|TestSandboxManager_DeleteCheckpoint|TestCloneSandbox|TestCreateSandboxMemoryPersistence|TestDeleteTemplate|TestGetTemplate|TestE2BNetworkLegacyRejectsWildcardAllowOut)$' -count=1
go test -mod=readonly -race ./pkg/cache ./pkg/servers/e2b ./pkg/sandbox-manager/infra/sandboxcr -run '^(TestCacheLookupWait|TestGetCheckpointIndependentCalls|TestPickSandboxSetIndependentCalls|TestCreateSandboxWaitsForEitherSource|TestCreateSandbox_TopLevelLookupErrors|TestInfra_HasCheckpointWait|TestInfra_CloneSandboxTinyTimeoutStillAttempts|TestInfra_DeleteCheckpoint_MissingTemplateDeletesCheckpoint)$' -count=5
go test -mod=readonly ./pkg/servers/e2b ./pkg/sandbox-manager/infra/sandboxcr ./pkg/lifecycle/claim -run '^(TestMapInfraErrorToApiError|TestCreateSandbox_MemoryOverridePropagatedToClaimedSandbox|TestInfra_CloneSandbox|TestInfra_CloneSandboxRetriesWaitReadyFailure|TestInfra_CloneSandboxDoesNotRetry.*|TestInfra_ClaimSandboxWithNamespace|TestCloneSandbox_AdmissionQuotaExceededIsTerminalBeforeCreate|TestCloneSandbox_CleansFailedCreatedSandbox|TestClaimCreationOutcomes|TestNewSandboxFromSandboxSet_TemplateRef|TestPickAnAvailableSandbox_.*)$' -count=1
git diff HEAD --check
git diff --name-only HEAD -- '*.go' | xargs gofmt -l
```

## 实际行为与决定

E2B 经 Manager 并行、各一次查询模板和 checkpoint。任一命中即选择对应创建方式，并取消另一条查找；创建阶段保留原请求 context。两条查询各发送一次结果，容量为 2 的结果通道允许请求结束后发送，不会阻塞。E2B 不导入 cache 轮询工具或传入读取控制开关。

`cache.GetCheckpoint` 和 `PickSandboxSet` 都调用私有 `pollUntilVisible`。首次立即读取，仅未命中时每 100 毫秒重查，最多等待 5 秒；窗口结束作最后一次观察。读取错误或父 context 结束立即退出。checkpoint 查询不再使用 singleflight，各调用者独立计时和取消。Infra 的 `HasTemplate` 和 `HasCheckpoint` 仅委托 cache 并转换未命中，接口未扩展。

核对发现 `SkipWaitCheckpoint` 没有生产赋值，仅两个测试设置。已删除该字段、clone 和删除路径的 checkpoint 查询重试、专用删除 backoff，以及已无人使用的 `utils.CacheBackoff`。两条路径只发起一次 cache 查询，不形成嵌套等待；实例创建、就绪、配额和清理的业务重试未改。用户已接受原较长 clone 查询等待和原较短删除查询等待统一为最多 5 秒，读取错误立即返回。

E2B 独立兜底仍为 6 秒，避免与底层 5 秒窗口同时截止而丢掉末次观察；正常持续未命中仍在约 5 秒返回。有读取错误且没有可用来源时返回 500，正常未命中和无已观察读取错误的兜底结束保持 400。父请求取消或超时不转换成未找到。删除的正常缺失仍映射为 204，关联 SandboxTemplate 缺失不阻止 checkpoint 删除。

并行选择以同一查询范围内两类标识不重名为前提。当前查找没有跨类型重名校验，两路都命中时使用最先收到的匹配结果。有限等待提供预算内的缓存可见性，未命中只反映本次选择的结果。

## 实现阶段验证

原实现记录对应 15 文件、530 行新增、288 行删除的旧快照 `9315d487edf19137b3c4da07d2a66e721eed5a3ba12348bf99ba232623ebbbf3`。以下命令使用 `go1.26.3 darwin/arm64`，仅保留为该快照的记录，终审使用上方重新执行的检查。

```sh
go test -mod=readonly ./pkg/cache ./pkg/servers/e2b ./pkg/sandbox-manager/infra/sandboxcr -run '^(TestCacheLookupWait|TestGetCheckpointIndependentCalls|TestPickSandboxSetIndependentCalls|TestCreateSandboxWaitsForEitherSource|TestInfra_HasCheckpointWait|TestInfra_HasCheckpointIndependentCalls|TestInfra_CloneSandboxTinyTimeoutStillAttempts|TestInfra_DeleteCheckpoint_MissingTemplateDeletesCheckpoint)$' -count=1
go test -mod=readonly -race ./pkg/cache ./pkg/servers/e2b ./pkg/sandbox-manager/infra/sandboxcr -run '^(TestCacheLookupWait|TestGetCheckpointIndependentCalls|TestPickSandboxSetIndependentCalls|TestCreateSandboxWaitsForEitherSource|TestCreateSandbox_TopLevelLookupErrors|TestInfra_HasCheckpointWait|TestInfra_HasCheckpointIndependentCalls|TestInfra_CloneSandboxTinyTimeoutStillAttempts|TestFindCheckpointAndTemplateById_NamespaceScoped|TestInfra_DeleteCheckpoint_MissingTemplateDeletesCheckpoint)$' -count=5
go test -mod=readonly ./pkg/cache ./pkg/cache/cachetest -count=1
go test -mod=readonly ./pkg/servers/e2b -run '^(TestCloneSandbox|TestCreateSandboxMemoryPersistence|TestDeleteTemplate|TestGetTemplate|TestE2BNetworkLegacyRejectsWildcardAllowOut)$' -count=1
go test -mod=readonly ./pkg/sandbox-manager/infra/sandboxcr -run '^(TestInfra_CloneSandbox.*|TestInfra_DeleteCheckpoint.*|TestInfra_ClaimSandboxWithNamespace|TestInfra_HasCheckpointLookupErrors|TestFindCheckpointAndTemplateById_NamespaceScoped)$' -count=1
go test -mod=readonly ./pkg/lifecycle/claim -run '^(TestClaimCreationOutcomes|TestNewSandboxFromSandboxSet_TemplateRef|TestPickAnAvailableSandbox_.*)$' -count=1
go vet ./pkg/cache ./pkg/sandbox-manager/infra/sandboxcr ./pkg/servers/e2b
```

`gofmt` 和 `git diff --check` 通过。统一的缓存表驱动测试覆盖模板和 checkpoint 的已有及延迟可见、末次观察、完整窗口未命中、读取错误和取消。短期限 clone 测试验证实际执行一次查找并按 context 结束，不依赖跳过等待开关；删除测试通过真实延迟发布 checkpoint 验证缓存等待和缺失模板行为，不再模拟接口连续返回未命中。

## 验收与交付

- 用户的完成确认覆盖最终 PR 源提交 `95a59ec32355127c487579bb4b1b86da105abc3f`。Qoder 完成初始实现，Codex 完成评审修正并快进推送至 `AiRanthem/agents:fix/e2b-snapshot-create-latency-261214`，已回读源分支。
- GitHub 记录 PR 于 `2026-12-15T03:24:59Z` 合入上游 `master`，合并提交 `9bf6415eeeefb1e1d8bc006285c4511f8333d9a8` 的文件树与最终源提交的本地合并预检结果一致。已核验上游 `master` 包含该提交，关联 Issue 状态为已完成关闭。[合并提交](https://github.com/openkruise/agents/commit/9bf6415eeeefb1e1d8bc006285c4511f8333d9a8)
- 初次交付相对终审版本仅增加两行注释，说明快照可能在初查与 clone 之间消失，此时仍归类为 `NotFound`。初次交付差异的 SHA-256 为 `25cd0fbaa98d95fb39d253e657bd2d535268256d7411bb36332081c032263581`。
- 集群部署及现场验证无登记结果。

## 本地清理与恢复

2026-12-15 按用户要求，移除 `worktrees/2-e2b-snapshot-create-latency` 和本地 `refs/heads/fix/e2b-snapshot-create-latency-261214`。清理前核对工作树没有未提交源码或未完成的 Git 操作，清理后确认工作树路径、Git 注册与本地分支均已移除。

`AiRanthem/agents` 的 `refs/heads/fix/e2b-snapshot-create-latency-261214` 保留，清理后回读仍指向 `95a59ec32355127c487579bb4b1b86da105abc3f`。在 Agents 源码仓库中执行 `git fetch airanthem refs/heads/fix/e2b-snapshot-create-latency-261214` 可取回该提交。
