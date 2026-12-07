# 需求 92 实施记录

2026-12-07，用户要求为指定 CI 故障登记需求 92 并实施空值兼容。四个失败任务均在 `SandboxDetail.from_dict` 读取缺失的 `pausedRetentionSeconds` 时抛出 `KeyError`。[CI 运行](https://github.com/openkruise/agents/actions/runs/47733857992)

在现有共享沙箱响应模型中增加两个可空字段，序列化时保留键。详情、列表及复用此模型的创建和连接成功响应均会附带这两个空值。真实保留期读回见[需求 8 首片](../8-e2b-paused-retention/context.md)。

已刷新并核验 `upstream/master` 为 `a513de8c965b316ffa28cb5786894996abdcfec5`，与失败 CI 的提交一致。从该提交建立本地分支 `fix/e2b-sdk-paused-retention-261207`，工作树为 `worktrees/92-e2b-sdk-paused-retention`。

## 验证

- 源码差异仅在 `pkg/servers/e2b/models/sandbox.go`，新增 3 行。`git diff upstream/master...HEAD` 的 SHA-256 为 `c3580926890e417cbe1f4fd5a2eb5c79d91a9b69bfa427f2062801d131cca0d8`，与本地验证时一致。
- 在源码工作树运行 `go test ./pkg/servers/e2b -run '^(TestDescribeSandbox.*|TestListSandboxes|TestConvertToE2BSandbox.*|TestCreateSandboxRetentionSemantics)$' -count=1`，通过。
- 用 Go 的 `encoding/json` 序列化实际响应模型，再由 CI 同版本 Python SDK `e2b==2.67.1` 的 `SandboxDetail` 和 `ListedSandbox` 解析。两个模型均成功读取显式 `null`。分别移除任一字段时，两个模型都抛出对应的 `KeyError`。

2026-12-07，用户要求创建 PR。已签署并推送源码提交 `5eff011b5283608dfaeca104dc468307af2bed36` 至 `AiRanthem/agents:fix/e2b-sdk-paused-retention-261207`，并核对 [PR #1330](https://github.com/openkruise/agents/pull/1330) 的提交、文件和目标分支 `openkruise/agents:master`。PR 已开放，GitHub 检查排队或运行中。独立评审、人工验收和合并尚待完成。
