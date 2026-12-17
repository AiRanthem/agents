# 工作项上下文

## v27 完整实现交接

完整开发树由 Codex 按 v27 实现。保留暂存、未暂存和未跟踪内容，含同步后的源码提案及用户要求写入的三份 `AGENTS.md`。位置、基线和内容指纹见[元数据](metadata.yaml)。在源码工作树执行下列命令核对指纹：

```sh
{ git diff --name-only -z HEAD; git ls-files --others --exclude-standard -z; } |
  LC_ALL=C sort -zu | xargs -0 shasum -a 256 | shasum -a 256
```

当前登记快照通过 17 个 Go 包回归、Controller 与 Manager 构建、六个包的三轮定向竞态、固定 Python 和 JavaScript SDK 的四组本机 HTTP 回放。Kubernetes 后端为 fake client。完整 v27 的独立实现评审、真实集群与 Envoy 长连接验收仍待完成。[验证、日志和回放入口](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/8-e2b-paused-retention/context.md#2026-12-08-v27-完整差异收缩) · [既往实现评审](records/implementation-review.md)

精简前的 v27 内容指纹为 `a2bd8c90d0aa0278b10c082cf198116a0d0b4bbe10b7d2a9de4fb92a750f54f4`，恢复备份为 `/private/tmp/wi8-v27-trim.viesze5Y`，包含源码补丁、原暂存补丁和原未跟踪文件归档。

## 首片交付交接

首片工作树为 `worktrees/issue-1299-retention-readback`，从上游基线 `dab5540213dc646aded0bcef4e3c0abc04d6442a` 发布至 `AiRanthem/agents:fix/e2b-paused-retention-readback-261204`。发布提交通过 Codex 独立实现评审、Go 回归与定向竞态、Controller 构建、生成检查和已发布 SDK 的本机读回。用户于 2026-12-08 审阅的定稿为 `88e29f15e59b99e9e98916cd37f85f1cf0f0981e`（`refs/pr-slices/issue-1299-retention-readback/reviewed-20261208`）。首片的普通恢复行为已回写并对齐完整树，快照 `15f016c4babd5242147b9822fdfd54b648ed8725`（`refs/pr-slices/issue-1299-retention-readback/backwrite-20261208`）。[首片发布证据](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/8-e2b-paused-retention/context.md#2026-12-08-第一片发布--pr-1341)

## 2026-12-09 撤下第 2 片，等待首片合入

用户确认首片合入上游 `master` 后重提第 2 片。旧工作树 `worktrees/issue-1299-scheduled-resume` 已移除，该片未发布、未进入人工审阅。届时刷新并核验 `upstream/master`，从完整开发树重新提取，结合实际合入内容核对差异和单片验收范围。

保留本地分支 `fix/e2b-scheduled-resume-deadline-261208` 及原基线 `3008a6bf83a25f255930c85fe49e0641a8ee5295`。恢复备份 `worktrees/.recovery/issue-1299-scheduled-resume-20261209` 含原暂存补丁、完整已跟踪文件补丁和本地文件归档。以下快照均位于 `refs/pr-slices/issue-1299-scheduled-resume/`：

| 引用 | 提交 |
| --- | --- |
| `prerequisite`，组合基线 | `bdebb3c282a96a4b7220e7ca2740316006e99e34` |
| `source`，提取来源 | `f79aab5432d8acf504545d5c07753159cd21797f` |
| `initial`，提取快照 | `91fd27896281018a3680946c58c4bff356601a28` |

比较 `prerequisite` 和 `initial` 可看单片差异。原切片通过 Go 回归、定向竞态及 Controller 构建。[提取与验证证据](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/8-e2b-paused-retention/context.md#2026-12-08-第-2-片--controller-定时唤醒与发送前期限检查)

## 2026-12-08 v27 切片计划

按用户要求使用七片方案。提取和验收遵循[切片特别要求](requirement.md#切片特别要求)。

| 片 | 范围 | 前置 | 单片验收 |
| --- | --- | --- | --- |
| 1 | **E2B 读回与 Controller 到期仲裁**。 | 已合入的 [#1330](https://github.com/openkruise/agents/pull/1330) | 详情与列表读回，删除校验 UID 和资源版本，普通恢复到 Running 后才执行已到期的暂停。首片审阅时核对 v27 的字段边界，两个保留字段用于详情和列表，`lifecycle` 用于详情。 |
| 2 | **Controller 定时唤醒与发送前期限检查**。共享 `sandboxwrite` 随 Controller 的生产接线交付。 | 1 | 提前唤醒从任务时刻起算，迟到唤醒从准备写入时起算。同版本重发沿用截止，旧暂停期限已到则拒绝重发。 |
| 3 | **Gateway 运行中流量续期**。路由绑定交付与 Pod，按阈值和实际流量续期。 | 2 | 预置 Running 沙箱验证阈值、SSE、双向 WebSocket、空闲连接、本地回复和并发到期。 |
| 4 | **Gateway 冷唤醒**。按交付策略设置唤醒窗口，并把恢复后的流量接入续期。 | 2、3 | 预置已暂停沙箱，验证两类运行期限、到期拒绝、交付身份及恢复后的续期。 |
| 5 | **临时升级保留原暂停截止**。包含 Controller、SandboxUpdateOps 和对应 E2B 读回。 | 2 | 验证升级中到期、取消、无模板变化及临时 Pod 消失后继续使用原截止。 |
| 6 | **手动暂停、显式恢复、Connect 和超时调整**。合并原第 6＋7 片，共用条件写入和新旧格式分支。 | 4 | 验证手动暂停、恢复与运行期限调整的完整转换，新格式原子写入、旧请求头、旧 SDK 和既有幂等行为均有独立用例。 |
| 7 | **新格式交付与标准保留期 PUT**。合并原第 8＋9 片。 | 2～6 | 由真实 Claim 或 Clone 创建新格式沙箱，在准备提交时计算运行截止。验收运行中设置、暂停后续期、移除和读回。逆序 PUT 以最后成功提交为准，稳定的旧格式对象返回 409。 |

优先推进 1 → 2 → 3 → 4，第 5 片在第 2 片后可与第 3、4 片并行。第 6 片若提取后难以一次审清，按手动暂停与显式恢复及超时调整拆回两片，全计划回到八片。第 5 片核对 [#1167](https://github.com/openkruise/agents/pull/1167)、[#1266](https://github.com/openkruise/agents/pull/1266) 的重叠，第 7 片核对 [#1251](https://github.com/openkruise/agents/pull/1251)、[#1291](https://github.com/openkruise/agents/pull/1291) 的重叠。

上线先由新版 Controller 接管，再升级所有承载相关流量的 Gateway，最后部署包含第 7 片的 Manager 开始交付新格式。整体通过真实 Envoy 流量和固定 Python、JavaScript SDK 验收。[滚动升级约定](spec.md#存量与升级)

- <a id="2026-12-04-v25-定向复核后的补正"></a>[v25 定向复核后的补正原文](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/8-e2b-paused-retention/context.md#2026-12-04-v25-定向复核后的补正)
- <a id="2026-12-04-v25-续修及受影响路径复核"></a>[v25 续修及受影响路径复核原文](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/8-e2b-paused-retention/context.md#2026-12-04-v25-续修及受影响路径复核)
- <a id="2026-12-04-v25-第四轮修复"></a>[v25 第四轮修复原文](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/8-e2b-paused-retention/context.md#2026-12-04-v25-第四轮修复)
- <a id="2026-12-04-v25-第三轮修复"></a>[v25 第三轮修复原文](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/8-e2b-paused-retention/context.md#2026-12-04-v25-第三轮修复)
- <a id="2026-12-04-v25-第二轮修复"></a>[v25 第二轮修复原文](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/8-e2b-paused-retention/context.md#2026-12-04-v25-第二轮修复)
- <a id="2026-12-04-v25-实现审查修复"></a>[v25 实现审查修复原文](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/8-e2b-paused-retention/context.md#2026-12-04-v25-实现审查修复)
