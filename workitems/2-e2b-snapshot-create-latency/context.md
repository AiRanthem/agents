# 当前进展

Codex 在 `worktrees/2-e2b-snapshot-create-latency` 实现修复。分支 `fix/e2b-snapshot-create-latency-261214` 从刷新后的 `upstream/master` 建立，基线为 `c4549dc98cd13c66638fbce3bf1535223af9167b`。源码以本地未提交差异交付，`git diff --binary HEAD` 的 SHA-256 为 `358712f12041685a2c2750719711954c2c32ee61dbb3e16266ee0508341bce5a`。

创建入口现在用同一轮询窗口查找模板与快照。它在请求的命名空间中读取已有 informer 索引。模板的单次读取模式由创建入口显式选择，原有模板查询仍使用默认的等待模式。

## 验证

- 修复前运行 `TestCreateSandboxWaitsForEitherSource`，已可见的快照与 250 毫秒后可见的快照均在第 5 秒才进入克隆分支，两个用例按预期失败。
- 修复后，已可见来源在首次读取选定。模板和快照推迟到 250 毫秒可见时，两者都在第 300 毫秒的检查进入各自分支。回归还覆盖同名、最后一轮观察、缺失、读取错误和请求期限。
- E2B 定向测试及缓存测试通过。涉及共同等待窗口、读取错误和缓存等待的测试重复通过五次 Go 竞态检测。源码交付、独立评审、人工验收和实际集群验证待进行。

```sh
go test ./pkg/servers/e2b -run '^(TestCreateSandboxWaitsForEitherSource|TestCreateSandbox_TopLevelLookupErrors|TestCloneSandbox|TestE2BNetworkLegacyRejectsWildcardAllowOut|TestCreateSandboxMemoryPersistence|TestDeleteTemplate|TestGetTemplate)$' -count=1
go test ./pkg/cache ./pkg/cache/cachetest -run '^(TestPickSandboxSetWait|TestPickSandboxSetIndependentCalls|TestSandboxSetLookupDoesNotWait)$' -count=1
go test -race ./pkg/servers/e2b ./pkg/cache -run '^(TestCreateSandboxWaitsForEitherSource|TestCreateSandbox_TopLevelLookupErrors|TestPickSandboxSetWait|TestPickSandboxSetIndependentCalls)$' -count=5
```
