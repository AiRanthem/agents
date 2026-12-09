# 工作项上下文

## 2026-12-09 撤下第 2 片，等待首片合入

用户确认第 2 片应在首片合入后重新提取，并要求先清理当前切片。核验 [PR #1341](https://github.com/openkruise/agents/pull/1341) 仍开放后，移除了第 2 片工作树 `worktrees/issue-1299-scheduled-resume`，已确认目录和 Git 工作树登记均已移除。该片未发布、未进入人工审阅。

切片内容与原审阅快照 `91fd27896281018a3680946c58c4bff356601a28` 一致。保留 `refs/pr-slices/issue-1299-scheduled-resume/` 三个快照引用和本地分支 `fix/e2b-scheduled-resume-deadline-261208`。本地备份 `worktrees/.recovery/issue-1299-scheduled-resume-20261209` 保存原暂存补丁、完整已跟踪文件补丁、未跟踪文件和忽略文件归档。已核验旧基线 `3008a6bf83a25f255930c85fe49e0641a8ee5295` 是移除时上游 `refs/heads/master`（`08a9f63c994e7ffd931cb3aada5c480a3dbad3e7`）的祖先。

待 #1341 合入上游 `master` 后，刷新并核验上游基线，从完整开发树 `worktrees/issue-1299-paused-retention-v18` 重新提取第 2 片，按实际合入内容核对差异和独立验收范围。

## 2026-12-08 v27 完整差异收缩

用户要求完整开发树与 [v27 设计](spec.md) 对齐，并删除多余改动。Codex 在原开发树逐项核对相对 `c75ce7dfc2a50ac56198213d93bf5acdcfff34de` 的生产代码、测试、提案和暂存内容。完整差异从 84 个文件、增加 7,346 行、删除 1,653 行，收缩至 82 个文件、增加 7,078 行、删除 1,717 行，含 14 个未跟踪文件。相对开工快照净少 332 行，比较基线下的增删总量少 204 行。

- 按上游协议缩小 E2B 响应范围。详情和列表继续返回两个可空保留期字段，只有详情根据有效策略返回 `lifecycle`。创建和 Connect 恢复原有响应字段，旧 metadata 和暂停请求头复用保留时长解析。[上游响应结构](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/spec/openapi.yml#L1061-L1304)
- 撤回无关的诊断原因集中重构，删掉普通恢复中不可达的再次暂停路径、重复期限检查及两份仅用于转发的源码文件。老对象的 API 到期比较和旧恢复幂等行为对齐基线。新格式的无期限对象在 provisioning 阶段处理 connect 时保持无计时写入。
- 临时升级在第二阶段没有改变模板时回到原暂停周期。流量唤醒后只为身份已确认的同一交付和新 Pod 开启续期。覆盖这些边界的回归、真实 HTTP/2 重发检查和发送前到期检查均保留。

开工快照为 `a2bd8c90d0aa0278b10c082cf198116a0d0b4bbe10b7d2a9de4fb92a750f54f4`，完成快照为 `522534ad86abd3d1c7d769cfb63bd108d21f4cd02a17c07318dca30df50a726f`。本地可恢复备份为 `/private/tmp/wi8-v27-trim.viesze5Y`，保存改动补丁、原暂存补丁和原未跟踪文件归档。已有暂存提案同步至 v27，三份经用户要求写入的源码仓库 `AGENTS.md` 保留。完整开发树继续用于后续切片，已发布的 [PR #1341](https://github.com/openkruise/agents/pull/1341) 使用当时的源码快照。

在完整开发树以 `GOCACHE=/private/tmp/oka-v25-gocache` 验证。17 个 Go 包的回归、Controller 和 Manager 构建均通过。Controller 的 1,258 项依赖未包含 Manager 或 E2B API 层。六个相关包的三轮定向 `-race` 通过，覆盖创建和唤醒重发、暂停保留写入冲突、升级期间的回收和流量续期。固定 E2B 提交 `4811446c` 的 Python 和 JS SDK 分别通过原生、Kruise 前缀路由四组本机 HTTP 回放，48 次旧格式保留期 PUT 返回 409，且 CR 和资源版本保持原值。HTTP 服务使用真实代码，Kubernetes 后端使用 fake client。

回放命令为 `go test -overlay=/private/tmp/wi8-v27-trim.viesze5Y/overlay.json -count=1 -v -run '^TestPinnedSDKPausedRetentionAgainstHTTP$' ./pkg/servers/e2b`。本地日志为 `/private/tmp/wi8-v27-trim-go.log`、`/private/tmp/wi8-v27-trim-race.log`、`/private/tmp/wi8-v27-trim-sdk-replay.log` 和 `/private/tmp/wi8-v27-trim-controller-deps.log`。真实集群与 Envoy 长连接、独立实现评审和人工验收仍待完成。

## 2026-12-08 v27 开发树实现与验证

Codex 在 Agents 完整开发树 `worktrees/issue-1299-paused-retention-v18`（`feat/e2b-paused-retention-261202`）实现 [v27](spec.md)。HEAD 与比较基线均为 `c75ce7dfc2a50ac56198213d93bf5acdcfff34de`。按下文 v22 的命令核验，开工时完整树指纹为 `d5e63000aa8e6f02e77d9be55cb7d7afa653e606781a3450c441460ffc94d145`，与历史 v26 记录不同。本轮在现场内容上修改了 16 个文件，完成后的完整树指纹为 `a2bd8c90d0aa0278b10c082cf198116a0d0b4bbe10b7d2a9de4fb92a750f54f4`。原暂存区指纹前后一致。公开首片 [PR #1341](https://github.com/openkruise/agents/pull/1341) 仍按其交付记录追踪。

- 冷认领、热认领、克隆及流量或定时唤醒在准备写入时固定运行截止。客户端限流、等待和重发消耗运行窗口。同一版本的重发沿用已计算的截止，流量唤醒遇到版本冲突时按最新对象重新准备。提前定时唤醒仍从任务时刻起算。
- Kubernetes 传输层保留每次发送和读请求体前的资格检查，覆盖由客户端重发的请求。若重发前原暂停保留期限已到，唤醒和保留期更新均被拒绝。
- 先用更新后的测试运行旧实现，冷、热认领、克隆、流量唤醒和定时唤醒的起算断言均如预期失败。调整后对应测试通过，并验证流量唤醒冲突后重读新版本、使用新运行策略和重新起算。

在完整开发树使用 `GOCACHE=/private/tmp/oka-v25-gocache` 执行以下验证。12 个 Go 包的回归、6 个包的三轮定向竞态测试及两个二进制入口构建均通过。

```sh
go test -count=1 ./pkg/lifecycle/claim ./pkg/lifecycle/policy ./pkg/lifecycle/sandboxwrite ./pkg/controller/sandbox ./pkg/controller/sandbox/core ./pkg/controller/sandboxupdateops ./pkg/sandbox-manager/infra/sandboxcr ./pkg/servers/e2b ./pkg/sandbox-gateway/controller ./pkg/sandbox-gateway/filter ./pkg/sandbox-gateway/renewal ./pkg/sandbox-gateway/wake ./cmd/agent-sandbox-controller
go test -race -count=3 -run 'Test(ClaimDeadlineOnKubernetesWrite|CloneDeadlineOnKubernetesWrite|ScheduledResumeRuntime|ScheduledResumeHTTPRetry|Sandbox_LifecycleWriteHTTPDeadline|TransportRejectsRewoundBodyAtDeadline|GatewayManagerChecksSandboxWrites|TrafficRenewalWriterChecksHTTP2Replay)$' ./pkg/lifecycle/claim ./pkg/lifecycle/sandboxwrite ./pkg/controller/sandbox ./pkg/sandbox-manager/infra/sandboxcr ./pkg/sandbox-gateway/controller ./pkg/sandbox-gateway/renewal
go build ./cmd/agent-sandbox-controller ./cmd/sandbox-manager
```

日志为 `/private/tmp/wi8-v27-before.log`、`/private/tmp/wi8-v27-go.log`、`/private/tmp/wi8-v27-race.log` 和 `/private/tmp/wi8-v27-build.log`。v27 源码以本地完整开发树交接。固定 SDK 回放、真实集群及 Envoy 长连接、独立实现评审和人工验收仍待核验。

## 2026-12-08 v27 设计批准

用户批准将 Gateway 流量续期与 E2B 暂停保留期留在工作项 8，并简化新运行窗口的起点。认领、克隆和自动唤醒在准备提交 Sandbox 写入时计算新运行截止。Kubernetes 客户端的等待及重发计入运行窗口。发送与重发仍检查原有有效期限。[v27 设计](spec.md) · [批准记录](decision.md#v27-设计批准)

v27 已通过独立设计评审，并按[用户授权](decision.md#v27-设计批准)登记为 `implementable`。[PR #1341](https://github.com/openkruise/agents/pull/1341) 为已向上游提交的首片。后续按 v27 的七片计划提取并验收。

## 2026-12-08 v27 设计可实现

用户批准的 v27（`0523e14`）已通过独立设计评审，主审为 Qoder（Ultimate）独立评审会话，未发现阻塞项。评审确认准备提交时取时、同版本重发沿用截止、到期重发被拒绝以及其余契约与批准版本一致。用户随后要求登记评审结果并将设计状态更新为 `implementable`。评审时本地完整开发树对应 v26，交付写入在每次发送时刷新截止。见[评审记录](records/design-review.md#工作项-8-设计-v27-独立评审)。

## 2026-12-08 v27 切片计划

用户要求按 v27 更新规划并创建第 2 片。计划从九片收缩为七片，合并原第 6＋7 片、原第 8＋9 片。规划依据为完整开发树 `worktrees/issue-1299-paused-retention-v18`、基线 `c75ce7df`、内容指纹 `522534ad86abd3d1c7d769cfb63bd108d21f4cd02a17c07318dca30df50a726f`。相对基线的 8,795 行包含首片及未跟踪文件。各片规模按实际提取后的增删行数核验。[v27 设计](spec.md) · [切片特别要求](requirement.md#切片特别要求) · [原九片方案](https://github.com/AiRanthem/agents/blob/7799d681d4c442f0b552c3c206df8a4000d41ef1/workitems/8-e2b-paused-retention/context.md#2026-12-08-v26-切片计划)

| 片 | 范围 | 前置 | 单片验收 |
| --- | --- | --- | --- |
| 1 | **E2B 读回与 Controller 到期仲裁**。[PR #1341](https://github.com/openkruise/agents/pull/1341) 开放，提交 `351e7b7`，实际 1,698 行。 | 已合入的 [#1330](https://github.com/openkruise/agents/pull/1330) | 详情与列表读回，删除校验 UID 和资源版本，普通恢复到 Running 后才执行已到期的暂停。首片审阅时核对 v27 的字段边界，两个保留字段用于详情和列表，`lifecycle` 用于详情。 |
| 2 | **Controller 定时唤醒与发送前期限检查**。共享 `sandboxwrite` 随 Controller 的生产接线交付。 | 1 | 提前唤醒从任务时刻起算，迟到唤醒从准备写入时起算。同版本重发沿用截止，旧暂停期限已到则拒绝重发。 |
| 3 | **Gateway 运行中流量续期**。路由绑定交付与 Pod，按阈值和实际流量续期。 | 2 | 预置 Running 沙箱验证阈值、SSE、双向 WebSocket、空闲连接、本地回复和并发到期。 |
| 4 | **Gateway 冷唤醒**。按交付策略设置唤醒窗口，并把恢复后的流量接入续期。 | 2、3 | 预置已暂停沙箱，验证两类运行期限、到期拒绝、交付身份及恢复后的续期。 |
| 5 | **临时升级保留原暂停截止**。包含 Controller、SandboxUpdateOps 和对应 E2B 读回。 | 2 | 验证升级中到期、取消、无模板变化及临时 Pod 消失后继续使用原截止。 |
| 6 | **手动暂停、显式恢复、Connect 和超时调整**。合并原第 6＋7 片，共用条件写入和新旧格式分支。 | 4 | 验证手动暂停、恢复与运行期限调整的完整转换，新格式原子写入、旧请求头、旧 SDK 和既有幂等行为均有独立用例。 |
| 7 | **新格式交付与标准保留期 PUT**。合并原第 8＋9 片。 | 2～6 | 由真实 Claim 或 Clone 创建新格式沙箱，在准备提交时计算运行截止。验收运行中设置、暂停后续期、移除和读回。逆序 PUT 以最后成功提交为准，稳定的旧格式对象返回 409。 |

优先推进 1 → 2 → 3 → 4，第 5 片在第 2 片后可与第 3、4 片并行。第 6 片若提取后难以一次审清，按手动暂停与显式恢复及超时调整拆回两片，全计划回到八片。第 5 片核对 [#1167](https://github.com/openkruise/agents/pull/1167)、[#1266](https://github.com/openkruise/agents/pull/1266) 的重叠，第 7 片核对 [#1251](https://github.com/openkruise/agents/pull/1251)、[#1291](https://github.com/openkruise/agents/pull/1291) 的重叠。

上线先由新版 Controller 接管，再升级所有承载相关流量的 Gateway，最后部署包含第 7 片的 Manager 开始交付新格式。整体通过真实 Envoy 流量和固定 Python、JavaScript SDK 验收。[滚动升级约定](spec.md#存量与升级)

## 2026-12-08 第 2 片 · Controller 定时唤醒与发送前期限检查

第 2 片已提取至 `worktrees/issue-1299-scheduled-resume`，分支 `fix/e2b-scheduled-resume-deadline-261208`。核验刷新后的官方 `upstream/master` 与该分支初始 HEAD 均为 `3008a6bf83a25f255930c85fe49e0641a8ee5295`。首片 [PR #1341](https://github.com/openkruise/agents/pull/1341) 仍开放，已将其头 `351e7b7` 干净地合入本地组合快照 `bdebb3c282a96a4b7220e7ca2740316006e99e34`。审阅树以未提交内容包含该前置，单独合入第 2 片仍依赖首片进入上游。

提取源快照为 `f79aab5432d8acf504545d5c07753159cd21797f`，审阅快照为 `91fd27896281018a3680946c58c4bff356601a28`。三份快照保存在 `refs/pr-slices/issue-1299-scheduled-resume/` 下。第 2 片相对组合基线为 8 个文件、增加 549 行、删除 7 行。工作树相对官方基线含首片，共 20 个文件、增加 1,935 行、删除 311 行。

```sh
git diff refs/pr-slices/issue-1299-scheduled-resume/prerequisite refs/pr-slices/issue-1299-scheduled-resume/initial
```

本片让 Controller 定时唤醒在准备写入时固定运行截止。预热仍从任务时刻计时，迟到从准备写入时计时。同版本重发保留最初计算的截止，旧暂停期限到达后拒绝重发。共享传输检查也保护 Controller 发起的新版自动暂停，避免原删除截止已到时再改写。为保持首片和现有上游入口可用，切片保留旧格式的 pause 写法、旧版最小恢复时长辅助函数，以及首片已用的测试。共享运行窗口函数本片仅接受定时唤醒所需输入。

以 `GOCACHE=/private/tmp/oka-v25-gocache` 运行 Controller、生命周期策略、发送守卫和超时包的 Go 回归通过。定向 `-race -count=3` 验证首发限流计入窗口、同版本和相同内容重发、跨原暂停期限拒绝重发、自动暂停跨过删除时刻后拒绝重发，以及旧格式唤醒保持两个原截止。Controller 构建及依赖边界检查通过。日志为 `/private/tmp/wi8-slice2-go.log`、`/private/tmp/wi8-slice2-race.log` 和 `/private/tmp/wi8-slice2-controller-deps.log`。

## 2026-12-08 v26 开发树实现与验证

Codex 在 Agents 完整开发树 `worktrees/issue-1299-paused-retention-v18`（`feat/e2b-paused-retention-261202`）实现 v26。HEAD 和比较基线均为 `c75ce7dfc2a50ac56198213d93bf5acdcfff34de`，完整树内容指纹为 `420fbaec00c671ecea2d6b9c3c3072e10dd7541063fada465234cf73591f642b`。基于首片回写快照 `15f016c` 更新了 Controller、共享期限规则、Sandbox CR Infra、回归测试及源码提案，共 11 个文件。源码改动保留在工作树，原暂存内容已核对。

- 当业务仍为暂停时，临时升级保留原 `Paused=True` 完成时刻及已有的 PUT 截止。详情、列表、Manager 资格检查和 Controller 到期回收按同一有效截止判断，较早的独立 `ShutdownTime` 照常生效。升级成功先持久化结果，再清理临时 Pod。即使清理后 Sandbox 状态写回失败，Controller 也会沿用原截止重试收尾。
- 普通恢复已对齐 [PR #1341](https://github.com/openkruise/agents/pull/1341) 定稿，Pod 仍为 Pending 时会继续恢复，进入 Running 后再执行已到期的 `PauseTime`。恢复过程中仍检查独立的 `ShutdownTime`。
- 并发保留期 PUT 沿用各自的 Infra 接收时刻。新增逆序提交回归验证，较早请求在冲突后最后提交时，其策略和较早的截止生效。原有的并发恢复和新暂停周期回归一并通过。[E2B 接口约定](https://raw.githubusercontent.com/e2b-dev/E2B/4811446c551f7d6f860043a3a079d70adb5a0301/spec/openapi.yml#L5861-L5869)

首片远端分支复核为 `351e7b7`，PR 仍开放。普通恢复与首片保持一致。临时升级的截止保留及读回、标准 PUT 逆序提交用例随完整树保留，后续按首片定稿选片，先交付依赖的 Controller 和读回规则，再启用 Manager 的新格式写入。

在完整开发树使用 `GOCACHE=/private/tmp/oka-v25-gocache` 执行以下验证。常规 Go 回归中发现 SandboxUpdateOps 的交接用例仍断言 v25 的升级截止行为，更新为 v26 后该包复跑通过。用回写快照的旧 Controller 文件做临时 overlay，`TestSandboxReconciler_ResumeBeforeNextPause` 如预期失败，开发树新实现通过。

```sh
go test -count=1 ./pkg/controller/sandbox ./pkg/controller/sandbox/core ./pkg/controller/sandboxupdateops ./pkg/lifecycle/policy ./pkg/sandbox-manager/infra/sandboxcr ./pkg/servers/e2b ./pkg/sandbox-gateway/controller ./pkg/sandbox-gateway/filter ./pkg/sandbox-gateway/renewal ./pkg/sandbox-gateway/wake ./pkg/utils ./cmd/agent-sandbox-controller
go test -count=1 ./pkg/controller/sandboxupdateops
go test -race -count=3 -run 'TestSandboxReconciler_(UpgradePauseRetention|ResumeBeforeNextPause|ShutdownUsesObservedSandboxVersion)$|TestPausedRetentionReadback$|TestSandbox_UpdatePausedRetention(LastSuccessfulWriteWins|AfterConflict)$' ./pkg/controller/sandbox ./pkg/sandbox-manager/infra/sandboxcr ./pkg/servers/e2b
```

日志分别为 `/private/tmp/wi8-v26-go.log`、`/private/tmp/wi8-v26-updateops.log`、`/private/tmp/wi8-v26-race.log` 和 `/private/tmp/wi8-v26-resume-control.log`。v26 独立实现审查、真实集群验证及人工验收待完成。

## 2026-12-08 v26 设计可实现

用户批准的 v26（`573889b`）已通过独立设计评审，并按[用户授权](decision.md#v26-设计批准)登记为 `implementable`。临时升级沿用原暂停截止；普通恢复等到 `Running` 后才执行已到期的 `PauseTime`；并发保留期 PUT 以最后一次成功提交为准。

独立设计评审要求验证升级期间的回收与读回、普通恢复时 Pod 仍为 `Pending` 的行为，以及升级收尾删除临时 Pod 后状态写回失败的重试路径。见[评审证据与验收场景](records/design-review.md#工作项-8-设计-v26-独立评审)。

## 2026-12-08 第一片发布 · PR #1341

用户确认首片审核完成并要求创建 PR。定稿保存在 `88e29f15e59b99e9e98916cd37f85f1cf0f0981e`，本地引用 `refs/pr-slices/issue-1299-retention-readback/reviewed-20261208`。定稿简化了暂停期限仲裁与 E2B 超时动作映射。新格式沙箱在恢复期间保留独立删除截止，恢复到 Running 后再执行已到期的 `PauseTime`。本片在暂停决策时检查独立截止，传输层检查随其使用路径交付。Manager 继续写旧格式，测试通过预置新格式 CR 验证新规则。

上游最新基线 `dab5540213dc646aded0bcef4e3c0abc04d6442a` 已包含 #1330 的可空字段声明。合并时保留了上游注释以及定稿字段类型和 JSON 标签。定稿涉及的其余源码保持一致。发布提交 `351e7b7b7f0c114909f4ed267ee4c783a1b96727` 推送至 `AiRanthem/agents:fix/e2b-paused-retention-readback-261204`，上游差异为 15 文件、增加 1390 行、删除 308 行。源工作树为 `worktrees/issue-1299-retention-readback`。PR #1341 已开放，GitHub 检查已启动。Issue #1299 继续跟踪其余切片。[PR #1341](https://github.com/openkruise/agents/pull/1341) · [PR #1330](https://github.com/openkruise/agents/pull/1330)

Codex 独立会话 `pr_review` 依据源码仓库的 `code-review` 技能审查了基线至发布提交的完整差异，无 Critical Issues 或 Warnings。发布提交的 11 个 Go 包回归、Controller 命令编译、Controller 与 E2B 读回定向竞态通过。审核快照对应的 Controller、sandboxcr 整包竞态通过。发布提交在独立临时目录执行 `make generate manifests` 成功，API、生成代码及 CRD 无差异。日志为 `/private/tmp/wi8-publish-upstream-go.log`、`/private/tmp/wi8-publish-upstream-race.log`、`/private/tmp/wi8-first-slice-final-race.log` 和 `/private/tmp/wi8-publish-upstream-generate.log`。

在发布提交上使用 PyPI 和 npm 的官方 E2B Python、JavaScript SDK 2.66.0 重放原生及 Kruise 两套路由。四组均能解析详情和列表，HTTP JSON 的保留时长与截止也逐字段核对通过。发行包的公开对象缺少旧夹具预期的保留期访问字段，这次通过 HTTP 响应直接验证相关数值。日志为 `/private/tmp/wi8-first-slice-351e7b7-sdk-replay.log`。

已将 E2B 读回、共享期限计算和旧格式双期限仲裁的审核修改回写完整开发树。回写前快照沿用 `c7846bcb19b6bc9b711a00257fbc26b626ddb85c`，净回写保存为 `15f016c4babd5242147b9822fdfd54b648ed8725`，本地引用 `refs/pr-slices/issue-1299-retention-readback/backwrite-20261208`。原开发分支 HEAD 和原暂存文件内容已核对。回写涉及的 Go 回归及竞态通过，Controller、core、SandboxUpdateOps、Gateway、Manager 与 E2B 相关检查均有本地结果。日志为 `/private/tmp/wi8-first-slice-backwrite-go.log`、`/private/tmp/wi8-first-slice-backwrite-retry.log` 和 `/private/tmp/wi8-first-slice-backwrite-race.log`。

发布首片时，完整开发树还保留 v25 的 Pending 期间按期暂停行为。这一差异已在 v26 开发树实现中对齐。完整树的发送前检查继续覆盖已有后续写入路径。[v26 批准记录](decision.md#v26-设计批准)

## 2026-12-04 第一片 · E2B 暂停保留期读回与 Controller 到期仲裁

第一片交付 [Issue #1299](https://github.com/openkruise/agents/issues/1299) 的详情和列表响应兼容。原生和 Kruise 前缀的 `GET /sandboxes/{sandboxID}`、`GET /v2/sandboxes` 通过现有响应转换填充 `pausedRetentionSeconds` 与 `expiresAt`。能确认的值按字段返回，默认 `forever` 返回两个 JSON `null`。显式 100 年仍返回秒数，旧扩展的非整秒时长向上取整，旧格式已完成暂停的回收截止沿用实际 `ShutdownTime`。固定版本 SDK 可直接读取当前部署交付的旧格式沙箱。

从 v25 的 `GetLifecycle` 提取旧格式观察分支，使用上游已有的保留时长解析器、暂停完成状态和升级唤醒标志。E2B 层保留现有 `ParseTimeout` 和 `endAt` 映射。已对照上游及开放 PR 的相关改动块，详情元数据过滤和列表筛选等变更与本片的保留期读回独立。

按用户要求扩大首片，加入 Sandbox Controller 基于 UID 和 `resourceVersion` 的到期删除保护。普通计时器和终态清理均从 `Reconcile` 走现有的 `deleteExpiredSandbox`。期限更新先写入时，旧版本的删除发生冲突，下一轮调谐重新读期限。同名替换通过 UID 保护，期限仍已到达的对象可在重试时被删除。对照最新上游和开放 PR，复用已有的超时暂停版本检查及删除时的 NotFound 处理。相较完整 v25，首片把删除保护适配到现有 `ShutdownTime` 路径，冲突交给 controller-runtime 的限速重试。该保护也是后续标准保留期写入和流量续期的共同前置。

用户随后指定首片扩到约 1500 行。本版提取新格式的暂停期限计算、Controller 到期仲裁、定时器及探针发起暂停、恢复中的再次到期，以及 E2B 新格式读回。新格式暂停完成后，以该轮 `Paused=True` 的转换时刻加保留时长起算。已存显式暂停截止和独立 `shutdownTime` 按现有设计参与仲裁。恢复途中再次到期时，旧暂停的完成条件不会用于新一轮回收。API 的可见性与 Controller 使用同一删除期限，详情和列表保留亚秒精度。已对照最新上游与开放 PR 的涉及路径。适配时沿用切片已有的冲突重试，保留旧格式的双期限仲裁。传输层提取实际发送前和请求体重放时的版本快照期限检查，重写相对截止的部分随其生产调用方交付。

这是先合 Controller 和读路径的切片。以预置新格式 CR 验证本片能力，线上 Manager 继续写旧格式。启用新格式生产写入前，需完成定时唤醒、升级切换和 Gateway 读取与唤醒等路径。标准写入 API 和流量续期继续按工作项的切片优先级推进。

| 证据 | 位置或版本 |
| --- | --- |
| 切片工作树 | `worktrees/issue-1299-retention-readback` |
| 切片分支 | `fix/e2b-paused-retention-readback-261204` |
| 刷新并核验的 `upstream/master` | `e607a483c021fbb2ae4249743f13c07065a0a10f` |
| 原开发树 | `worktrees/issue-1299-paused-retention-v18`，`feat/e2b-paused-retention-261202`，HEAD `c75ce7dfc2a50ac56198213d93bf5acdcfff34de` |
| 原树内容快照 | 本地 `refs/pr-slices/issue-1299-retention-readback/source`，`c7846bcb19b6bc9b711a00257fbc26b626ddb85c`，含 81 个已修改或新增文件 |
| 原索引快照 | 本地 `refs/pr-slices/issue-1299-retention-readback/source-index`，`e316e28861f6b584976a8a990b0a645763cd396e` |
| 首次交接快照 | 本地 `refs/pr-slices/issue-1299-retention-readback/initial`，`d3e92dc3e294fd842c55a333ed0b17dad06f8e78`，6 文件，新增 279 行 |
| 上版交接快照 | 本地 `refs/pr-slices/issue-1299-retention-readback/expanded`，`acde675eb6ac4f476862f244adef366d489d0ce2`，8 文件，新增 389 行、删除 3 行 |
| 当前交接快照 | 本地 `refs/pr-slices/issue-1299-retention-readback/controller-first`，`0622e76ff33e3be74ca19aa0e167eb41dd5aafde` |
| 当前完整 diff | `git diff e607a483c021fbb2ae4249743f13c07065a0a10f refs/pr-slices/issue-1299-retention-readback/controller-first`，16 文件，新增 1439 行、删除 133 行 |

首次交接的本地 HTTP 回归通过 11 种持久化状态，覆盖两套路由的详情和列表。以基线响应重跑时，默认保留期用例因缺少字段失败。E2B Python 和 JavaScript SDK 2.66.0（`4811446c`）经两套路由的四组本机 HTTP 回放通过。`go test -count=1 ./pkg/servers/e2b/... ./pkg/sandbox-manager/infra/...` 的 7 个包全部通过。日志位于 `/private/tmp/wi8-readback-focused.log`、`/private/tmp/wi8-readback-baseline.log` 和 `/private/tmp/wi8-readback-go.log`。

上版 Controller 测试从 `Reconcile` 覆盖运行与暂停期限延期、同名替换，以及冲突后仍然到期的终态清理。上游原实现下四个场景均复现旧删除未收到冲突。修复后整包及到期路径三轮定向竞态通过。

当前快照通过 11 个 Go 包的回归和 Controller 命令编译，暂停中恢复、版本冲突、请求体重放、读回等定向竞态通过三轮。HTTP 回归覆盖 18 个新旧格式用例，其中新格式 `1h500ms` 读回 3601 秒并保留实际回收截止的 500 毫秒。固定版本 Python 和 JavaScript SDK 2.66.0 经原生及 Kruise 两套路由的四组回放均通过。生成检查通过，CRD 和生成代码无差异。原开发树内容及索引与来源快照一致。日志位于 `/private/tmp/wi8-first-slice-1500-go.log`、`/private/tmp/wi8-first-slice-1500-race.log`、`/private/tmp/wi8-first-slice-1500-sdk.log` 和 `/private/tmp/wi8-first-slice-1500-generate.log`。切片处于本地待阅读状态，尚无源码 PR。

## 2026-12-04 v25 定向复核后的补正

从 80 文件快照 `4cb2e9a844c52f7f222c151390db35a859091c8ee9a41f4f72f5eeab59bbc928` 继续修复三项定向发现。源码分支为 `feat/e2b-paused-retention-261202`，HEAD 仍为 `c75ce7dfc2a50ac56198213d93bf5acdcfff34de`。最终 81 个变更文件的内容指纹为 `95357401141da83e0a2df08c230bb483d812049903a8cdcffb9ed7594effae92`。

- `gateway_fix` 在运行中流量续期的独立客户端也装配了发送前检查。客户端因连接等待或 HTTP/2 流被拒绝而重发时，仍以本次流量的时刻计算候选截止，并按原版本检查当时的运行和独立删除期限。任一截止已到，就不会再发送有效写入。真实 HTTP/2 和延迟建立连接的测试覆盖了合格重发及过期拒绝。
- 新格式的流量唤醒按最终实际发送的时刻计算首个运行窗口。正暂停时长与删除动作均保有 300 秒下限；零暂停时长、无计时策略和旧格式沿用各自规则。显式恢复或 connect 继续以原请求到达时刻为起点。移除两处保护的对照重现了跨期续期及重发削短首窗。共享传输层、Gateway 和 Infra 的最终定向竞态输出为 `/private/tmp/wi8-r7-final-gateway-race.log`。
- `upgrade_fix` 处理了取消升级时可见终态、Pending 多容器 Pod 和已记录恢复后 Pod 消失三类情况。Controller 使用已记录的 Sandbox 恢复、Pod 就绪或成功终止、业务容器实际运行或终止记录判断上一轮暂停是否已结束；系统 sidecar 单独启动仍保留原暂停。协调者又按 Kubernetes 定义纠正了可选时间戳的处理：业务容器已经报告 Running 或明确成功完成时，即使省略 `startedAt` 也能证明曾运行。补正前的两个回归失败，最终的 Controller 及 core 三轮竞态通过。原始输出为 `/private/tmp/wi8-r7-optional-before.log` 和 `/private/tmp/wi8-r7-final-controller-race.log`。

如果临时 Pod 在 Controller 保存任何运行证据前消失，剩余记录与从未运行相同。当前实现沿用原暂停截止。此情形已单独提交用户决定。

综合回归通过 26 个 Go 包和 Controller 命令编译。Python、JavaScript SDK 2.66.0 经两种路由的四组本机 HTTP 回放通过，48 次老对象请求返回 409 且 CR 和资源版本保持一致。最后仅调整 Controller 对成功退出码的判断及对应测试，又在最终指纹上运行 Controller、core、SandboxUpdateOps 整包、命令编译和两包三轮定向竞态，全部通过。综合及 SDK 原始输出为 `/private/tmp/wi8-r7-final-integrated.log`、`/private/tmp/wi8-r7-final-sdk.log`，最终 Controller 输出为 `/private/tmp/wi8-r7-exitcode-controller.log`、`/private/tmp/wi8-r7-exitcode-controller-race.log`。工作树仍保留原来的 4 个暂存文件，源码未提交，真实集群、Envoy 长连接以及人工验收待完成。

## 2026-12-04 v25 续修及受影响路径复核

第四轮完整复审后，用户选定「继续修复新发现，并复核受影响路径」。此轮起始快照为 `3869a2535018aba4a7f4cf309254fc3440e65717ff31a5e9910ae2e229178974`，基线和 HEAD 仍为 `c75ce7dfc2a50ac56198213d93bf5acdcfff34de`。三项原发现及其后的两项新发现见[第四轮完整复审](records/implementation-review.md#2026-12-04-第四轮修复后的完整复审)。

- **实际发出写入时的资格和时间。** `infra_fix` 将发送前检查提取到中立的 `pkg/lifecycle/sandboxwrite`，Manager 和 Gateway 在各自的生产客户端装配。恢复、连接、手动暂停、运行调期和保留期修改都在相应的带版本写入上检查。已经过有效删除期限时阻止发送，仍合格的请求保留原有请求锚点。旧交付保留原有语义。协调者将同一传输层装到独立 Controller。定时唤醒以任务时刻和实际发送时刻的较晚者起算，自动暂停和升级唤醒也遵守它们在当前版本观察到的绝对删除截止。定时唤醒的本机真实 HTTP 对照中，去掉传输层后，已过期的 429 重发仍成功，另一对象成功恢复后的运行窗口提前约 2.47 秒；启用传输层后，两种场景及原有的计划任务提前唤醒均通过。Controller 的 Go 依赖闭包没有引入 Manager 或 API 包。输出为 `/private/tmp/wi8-r6-schedule-race.log`、`/private/tmp/wi8-r6-schedule-control.log`、`/private/tmp/wi8-r5-lifecycle-writes-check.log` 和 `/private/tmp/wi8-r6-controller-deps.log`。
- **取消升级时识别真实唤醒。** `upgrade_fix` 调整了新格式沙箱的顺序。Controller 先有条件地持久化 Upgrading 阶段，再启动临时 Pod。取消时，尚未唤醒的对象沿用原暂停截止；对已观察到运行的临时 Pod，原截止失效，随后按新一次暂停完成时间计算。取消与 Pending Pod 就绪同时发生时，Pod 的 UID 和资源版本保护删除。独立绝对删除时间继续优先。定向回归覆盖临时 Pod 就绪、Sandbox 状态连续写入失败、旧截止已过、取消、重新读取以及回到暂停后的实际截止。Controller 和 core 的回归经三轮竞态检查通过，输出为 `/private/tmp/oka-wi8-cancel-ready-go.log` 和 `/private/tmp/oka-wi8-cancel-ready-race.log`。

此轮 80 个变更文件的内容指纹为 `4cb2e9a844c52f7f222c151390db35a859091c8ee9a41f4f72f5eeab59bbc928`。中央验证通过 26 个 Go 包、Controller 命令编译和固定 SDK 的四组回放。48 次老对象 PUT 均返回 409 且 CR 与资源版本保持一致。原始输出为 `/private/tmp/wi8-r6-integrated.log` 及 `/private/tmp/wi8-r6-sdk.log`。独立定向复核确认原两个具体场景已修好，要求继续处理 Gateway 两种写入和取消升级时的其他可观察运行证据。[定向复核详情](records/implementation-review.md#2026-12-04-受影响路径第一次复核)

## 2026-12-04 v25 第四轮修复

用户授权继续处理第三轮复审的三项问题。起始源码位于 `worktrees/issue-1299-paused-retention-v18` 的 `feat/e2b-paused-retention-261202`，HEAD 为 `c75ce7dfc2a50ac56198213d93bf5acdcfff34de`，72 个文件内容指纹为 `8eb9a37342cf916a402e3c863121f27431bc135cf260c3ead66f8c27fd426fbb`。本轮开始时已有 4 个文件暂存，暂存差异指纹为 `9d4a1a6c825f2839447fe059ad8817198abf92a14495c953c04c1a9e1b964402`。

- **升级任务交接。** 清理旧 SandboxUpdateOps 时，Controller 以列表里观察到的沙箱资源版本为条件，删除该任务的归属标签、唤醒标志和已完成的升级策略。如果新任务已经接管，旧写入收到版本冲突。下次调谐重新按归属列举沙箱，旧任务可以正常完成清理。回归在旧任务读完列表后用生产升级入口转交沙箱，确认新任务的归属、唤醒标志和资源版本均保留，即使经过原暂停截止也不会因此触发删除。修前对照失败，修后三轮定向竞态测试通过。本机日志为 `/private/tmp/wi8-r5-ops-before.log` 和 `/private/tmp/wi8-r5-ops-race.log`。
- **暂停保留期 PUT。** Infra 将临写资格检查绑定到本次带资源版本前置条件的快照。真实 Kubernetes 客户端在限流、429 退避或等待建立连接后会在发送时再次检查到期条件。已过期的写入返回与既有语义相同的 NotFound，仍合格的重发保留原请求的计时起点。原有四参 `claim.RetryPatch` 调用方式保留。四个本机 HTTP 场景分别断言发送次数、错误类别或成功写入的实际截止及资源版本，均只读一次。定向及三轮竞态验证通过。输出为 `/private/tmp/wi8-r4-retention-after.log` 和 `/private/tmp/wi8-r4-retention-race.log`。
- **恢复中到期暂停。** 已到运行截止而 Controller 仍看到上一轮 Paused 时，先持久化 Resuming。定时器随后可在新 Pod 就绪前提交暂停；进入新暂停阶段时清除上一轮完成条件。只有本轮 Pod 删除完成后才重新计算保留截止。新格式沙箱接受到期暂停后，后到的恢复请求会收到已有的「正在暂停」结果。定向回归覆盖尚未创建 Pod、Pod 持续 Pending、状态写入失败、独立删除先到、再次恢复挂回原 PVC，以及已有 Checkpoint 的 ID 和状态。普通测试通过，相关竞态测试重复三次通过。输出为 `/private/tmp/oka-wi8-pending-timer-before.log`、`/private/tmp/oka-wi8-pending-timer-go.log`、`/private/tmp/oka-wi8-pending-timer-race.log`。

三项修复分别由 Codex 协调者、`infra_fix` 和 `upgrade_fix` 实现。修后完整源码共 75 个变更文件，冻结内容指纹为 `3869a2535018aba4a7f4cf309254fc3440e65717ff31a5e9910ae2e229178974`。该快照通过 25 个相关 Go 包的 `go test -count=1`，以及固定 Python 和 JavaScript SDK 2.66.0 经原生与 Kruise 路由的四组本机 HTTP 回放。48 次老对象 PUT 均返回 409，完整 CR 及资源版本保持一致。整包及 SDK 输出为 `/private/tmp/wi8-r5-integrated.log`、`/private/tmp/wi8-r5-sdk.log`。真实集群、Envoy 长连接及人工验收仍待完成。

## 2026-12-04 v25 第三轮修复

用户授权再修改一轮。Codex 协调者修复失败交付清理，`infra_fix` 修复认领和克隆的写入计时。源码仍位于 `worktrees/issue-1299-paused-retention-v18` 的 `feat/e2b-paused-retention-261202`；基线与 HEAD 均为 `c75ce7dfc2a50ac56198213d93bf5acdcfff34de`。修前 68 个文件的内容指纹为 `fc5f90e45bfa42ab52062a5079ca949521d53f645001eef634d906d718de7965`，修后 72 个文件为 `8eb9a37342cf916a402e3c863121f27431bc135cf260c3ead66f8c27fd426fbb`。本轮开始时源码暂存差异 SHA-256 为 `1b7cbdba1b3324000c587fc073fe63e8b56623a817a84d8a86756f5ce1fc9ee4`，复审期间观察到暂存区变为空。HEAD 与全部文件内容指纹复核一致，保留观察到的 Git 状态。

- **同名新沙箱的保护。** 交付后的刷新核对最新对象的 UID。删除请求携带原 UID 前置条件，删除前的追踪注解使用原资源版本作条件写入。发生删除冲突时，只有缓存中更新版本的不同 UID 能证明旧交付已经消失，才释放旧请求的配额。回归用例先复现了旧代码对立即删除、限期保留、永久保留三种模式的误删，再验证替换对象的内容和版本保持一致，以及陈旧观察不能提前释放配额。Kubernetes fake client 的 DELETE 不实现 UID 前置条件，测试拦截器模拟了该服务端行为。
- **首次交付计时。** 计时对象在成功发出的认领或克隆写入中携带本次期限。共享 Kubernetes 客户端在实际读取请求体时刷新对应的 `pauseTime` 或 `shutdownTime`；客户端限流、429 退避以及请求体重读后都使用当前尝试的时刻。同一次写入继续提交对象和交付策略。真实客户端经本机 HTTP 服务验证了冷认领 POST 限流、热认领 PUT 重发和生产 Manager 装配后的克隆 POST 重发。测试还检查了请求体重读后的期限、其他字段和大整数。

本轮在源码工作树运行 24 个相关 Go 包的 `go test -count=1`、两组定向 `-race -count=3` 和固定 Python、JavaScript SDK 2.66.0 的原生/Kruise 四组 HTTP 回放，均通过，48 次旧 PUT 均返回 409 且 CR 没有变化。使用临时 overlay 移除客户端的发送时计时，以相同回归用例对照，冷认领、热认领和克隆成功写入的截止均提前约 2 至 3 秒。本机输出为 `/private/tmp/wi8-r4-integrated.log`、`/private/tmp/wi8-r4-cleanup-race.log`、`/private/tmp/oka-wi8-v25-delivery-race.log`、`/private/tmp/wi8-r4-sdk.log` 及 `/private/tmp/wi8-r4-original-writer.log`。实际集群、Envoy 长连接与人工验收待完成。

完整 v25 复审仍要求修改。暂停续期的底层 PATCH 跨截止重发已通过本机 HTTP 实验复现。另两项涉及旧升级任务的清理，以及恢复 Pod 长期 Pending 时的到期暂停。三项的证据和触发条件见[本轮独立复审](records/implementation-review.md#2026-12-04-第三轮修复后的完整复审)。

## 2026-12-04 v25 第二轮修复

用户授权继续处理上一轮完整复审提出的三项问题。Codex 协调者及 `upgrade_fix`、`gateway_fix` 在 `feat/e2b-paused-retention-261202` 上完成修改。基线与 HEAD 仍为 `c75ce7dfc2a50ac56198213d93bf5acdcfff34de`。本轮开始时 66 个文件的指纹为 `805746a457164fbddceb25dd2621b44e50d50c0478971ace3ac8433ee92d4e6a`，修订后 68 个文件的指纹为 `fc5f90e45bfa42ab52062a5079ca949521d53f645001eef634d906d718de7965`。源码留在原工作树，原暂存内容保留。

- **恢复与下一轮暂停。** 对新格式对象，Controller 先执行绝对删除截止检查。若恢复意图已提交而 status 仍处于 Paused 或 Resuming，Controller 先处理恢复并写回状态。待旧暂停条件清除后，到期的运行定时器才能发起下一轮暂停。真实调谐入口的回归覆盖就绪延迟、恢复状态写失败、探针清理及独立删除期限。旧实现会在第一次调谐时直接将 spec.paused 写回 true。
- **调期后的 Gateway 续期。** informer 裁剪模板前核验该版本的模板是否与 Controller 已观察到的版本一致。缓存将结果绑定到当前 resourceVersion。普通 set-timeout 后的一次合格流量即可触发续期，待处理的真实模板升级仍跳过。测试经过两次缓存裁剪，核验实际发出的 HTTP 条件 PATCH 只含期限与 resourceVersion。修复前同一用例未收到 PATCH。
- **v2 创建保留期。** 精确名称 `pausedRetentionSeconds` 决定保留期，其他创建字段保留既有解码行为。测试覆盖原生和 Kruise 前缀，包含错误大小写字段单独出现、覆盖有效一小时、掩盖低于下限值和与旧 metadata 同时出现。旧实现会令合法的一小时回落到默认保留期；修订后非法标准值在分配前返回 400。

24 个相关 Go 包通过 `go test -count=1`。Controller 暂停恢复路径的定向竞态测试重复三轮，Gateway 裁剪、续期及冲突路径的定向竞态测试重复五轮，均通过。E2B `4811446c` 对应的 Python 和 JavaScript SDK 2.66.0 通过两种路由的四组本机 HTTP 回放，其中 48 次对老格式对象的 PUT 均返回 409 且 CR 不变。本机输出包括 `/private/tmp/wi8-round3-integration.log`、`/private/tmp/oka-wi8-resume-cycle-race.log` 和 `/private/tmp/wi8-round3-sdk.log`。真实集群上的 Envoy 长连接、混合版本及人工验收仍待进行。

完整 v25 独立复审结论仍为需要修改。本轮确认的两项高严重度问题位于认领及克隆交付路径，涉及同名新对象的删除保护，以及 Kubernetes 客户端限流、重试后的首次运行截止。[本轮复审详情](records/implementation-review.md#2026-12-04-第二轮修复后的完整复审)

## 2026-12-04 v25 实现审查修复

用户授权修改首轮实现审查确认的六项问题。Codex 协调者及 `upgrade_fix`、`infra_fix`、`gateway_fix` 在原分支 `feat/e2b-paused-retention-261202` 修复。基线和 HEAD 均为 `c75ce7dfc2a50ac56198213d93bf5acdcfff34de`。66 个变更文件的内容指纹为 `805746a457164fbddceb25dd2621b44e50d50c0478971ace3ac8433ee92d4e6a`，可用下文 v22 清单命令复核。首轮评审所见的源码暂存区保留。

- 升级任务取消时，尚处于原暂停周期的沙箱保有已续期的截止。临时恢复成功后，Controller 从持久化状态确认原周期已结束，再按资源版本清理旧截止。回归覆盖取消、status 写失败和清理写入冲突，验证再次暂停从新一轮完成时刻计时。
- 手动暂停沿用请求最初看到的运行周期，首次刷新和写冲突重试均比较 Ready 转换时间及 Pod UID。到期动作是暂停的对象进入暂停时保留独立的 `shutdownTime`。到期动作为删除的对象仍会撤销本轮运行的删除定时器。
- 标准 PUT 对已发起的模板升级返回 409，普通运行期限变化仍允许保存保留策略。Controller 和 Infra 复用模板 revision 算法。PUT 精确匹配 `pausedRetentionSeconds`，仅提供大小写变体返回 400，额外的大小写变体不能覆盖合法字段。
- Gateway 每实例最多缓存 64 个 Sandbox UID 的阈值结果。时长或百分比变化会重新计算，写入前在解析后重新取时。5,000 组与有理数算法的对照验证了纳秒边界。在 Apple M3 Pro 上，32,768 位小数的本地微基准，缓存命中后一次策略检查约 108 ns，零分配。该测量仅覆盖本机策略计算。

24 个相关 Go 包整包测试通过。Infra、Sandbox Controller 和 SandboxUpdateOps 的定向回归经三轮竞态检测通过，Gateway renewal 包经五轮竞态检测通过。固定 E2B Python、JS SDK 2.66.0 经原生及 Kruise 路由的四组 HTTP 回放通过，48 次对老格式对象的 PUT 均返回 409，CR 与 resourceVersion 保持一致。本机关键输出为 `/private/tmp/wi8-fix6-integrated.log`、`/private/tmp/wi8-fix6-sdk.log`、`/private/tmp/oka-wi8-v25-infra-race.log`。真实集群和 Envoy 长连接仍待验收。

完整 v25 复审结论为需要修改。新发现涉及恢复意图尚未被 Controller 观察时的提前删除、set-timeout 后的 Gateway 续期窗口、v2 创建的字段名匹配。[复审结果与触发条件](records/implementation-review.md#2026-12-04-修复后复审)

## 2026-12-04 v25 独立实现审查

独立主审及三个专项审查者审查了简化后 65 个文件的快照 `02a720de75639026f3d5f2a6b2fe6d5f94777e5acecd2d20a39c50cf9be0d267`，结论为需要修改。两项高严重度问题涉及取消升级后提前回收和旧暂停请求误停新一轮运行。另有四项中等问题。24 个 Go 包、五个包的定向竞态测试与固定 SDK 四组回放通过。真实 Gateway 集群、人工验收及源码交付待完成。[完整发现与验证依据](records/implementation-review.md)

## 2026-12-04 v25 代码简化

Codex 在原源码工作树 `worktrees/issue-1299-paused-retention-v18` 的分支 `feat/e2b-paused-retention-261202` 上完成简化。HEAD 仍为 `c75ce7dfc2a50ac56198213d93bf5acdcfff34de`。与下节的 v25 快照比较，本轮修改 8 个生产 Go 文件和 2 个既有测试文件，生产代码净减 36 行。65 个变更路径及源码暂存区均与开始时一致，最终内容指纹为 `02a720de75639026f3d5f2a6b2fe6d5f94777e5acecd2d20a39c50cf9be0d267`，可用下文 v22 的命令复核。

- 定时唤醒和流量唤醒共用运行截止计算，集中处理五分钟下限和独立的删除截止。定时唤醒继续按任务时刻起算，流量唤醒仍使用流量规则指定的暂停窗口。sandboxcr 移除了所有调用都打开的存活检查开关，把旧暂停的保留期回退放回写入处。
- Gateway 从已准入路由提取一次交付和 Pod 身份，后续数据回调与异步续期使用同一目标。E2B v2 创建在校验标准保留期后直接使用该值，沿用旧扩展原有的导出 Go 字段、输入和读回行为。
- 生命周期策略、sandboxcr、Sandbox Controller、Gateway controller 和 sandboxroute 整包测试通过。E2B 及 models 定向测试通过。Gateway filter、renewal、wake 的定向用例以 `-race -count=3` 运行通过。固定版本的 Python 和 JavaScript SDK 分别通过原生和 Kruise 路由的本机 HTTP 回放。Go 格式和相对 HEAD 的差异检查通过。

源码留在本地供审阅。真实 Gateway 集群验收、独立实现审查与人工验收仍待进行。

## 2026-12-04 本地实现 v25

Codex 按已批准的 v25 在 `worktrees/issue-1299-paused-retention-v18` 续接 v22。分支为 `feat/e2b-paused-retention-261202`，HEAD 与比较基线均为 `c75ce7dfc2a50ac56198213d93bf5acdcfff34de`。开始时 53 个文件的指纹为 `382be74e831228f5281901c38edf7acbeca9f455296f4152a5653241060efdb0`。完成后 65 个已修改或新增文件的指纹为 `a6254f60391561592626180565a17ceb472743ed6da4b7f86b1d7dffbf670a94`，可用下文 v22 的指纹命令复核。源码保留在原有暂存、未暂存及未跟踪状态。

v1/v2 创建路由接收百分比阈值，认领与克隆在写入本次交付策略时清除或覆盖源对象的选择。Gateway 按公开 Sandbox ID 准入，将流绑定到交付与实际服务的 Pod。新请求和双向非空数据可以触发续期。上游响应通过 Envoy 的 `via_upstream` 识别。后台按 UID 合并，独立写入额度为每秒 5 次、突发 5 次，同时最多处理 4 个任务。每个任务有 2 秒预算，冲突重试保持同一流量起点，以当前版本和时钟复核。只延长到期动作对应的一个运行字段。老格式默认 `forever` 的 SDK 读回已修正。

在源码工作树执行了以下检查。

- `go test -count=1 ./pkg/lifecycle/claim ./pkg/lifecycle/policy ./pkg/servers/e2b/... ./pkg/sandbox-manager/infra/sandboxcr ./pkg/sandboxroute/... ./pkg/sandbox-gateway/... ./pkg/controller/sandbox` 整包回归全部通过。
- `go test -race -count=3 ./pkg/sandbox-gateway/renewal ./pkg/sandbox-gateway/filter ./pkg/controller/sandbox -run '^(TestTrafficRenewal.*|TestSandboxTraffic.*|TestDestroyedSandbox.*|TestWakeAndContinueSuccess|TestSandboxReconciler_ExpiredRunAfterTrafficRenewal)$'` 通过。覆盖精确身份、拒绝陈旧工作、条件写、退出取消及 Controller 看到旧截止后的重判。策略和创建路由的定向用例另覆盖 31 秒 × 12.5% 的严格边界，以及非法值在分配前拒绝。
- `make generate manifests` 与 `make build-sandbox-gateway` 通过。生成器提示已有 UpgradeAction 别名与 LifecycleAction 的注释不同，客户端及 CRD 没有生成差异。相对 HEAD 的 diff 检查和变更 Go 文件的 gofmt 检查通过。
- 通过本机 HTTP 和 Kubernetes fake client 回放 E2B 固定源版本 `4811446c` 的 Python、JavaScript SDK 2.66.0。两种 SDK 分别走原生和 Kruise 路由，四组通过。默认百年返回两个 null，显式百年返回 3153600000 秒及实际截止，时长未知但独立截止已知时仍返回该截止。48 次对老对象的 PUT 均返回 409，完整 CR 和资源版本保持一致。执行入口 `bash /private/tmp/oka-item8-v22-sdk.a9zaIc7n/replay.sh`，该临时目录内的夹具和 replay.log 已更新为 v25。最终回放前后源码清单一致，清单的 SHA-256 为 `d08d484fc15fcc61c9fad5637ba0f231305f8952a8743beed27e76bcebfba3c7`。
- 六个真实 Gateway 用例已通过 pytest 收集。测试服务端的 SSE、WebSocket 上行、下行、空闲、应用 503、响应头前断开六种行为已通过本机回环连接验证。本机缺少 Envoy 和容器运行时，真实代理、集群竞争及混合版本仍待验收。隔离的 Linux 测试集群安装本版组件后，入口为 `bash hack/run-e2b-e2e-test.sh --with-gateway --test-file test/e2b/test_wake_on_traffic.py -k running_traffic_renewal`。

独立实现审查与人工验收尚待进行。完整源码 diff 保留在本地，供后续切片和交付。

## 2026-12-04 完整 v25 设计可实施

用户已批准 `e4e975f`，独立设计主审 `v25_review` 通过完整 v25。当前源码工作树对应本地 v22，v25 新增的 Gateway 流量续期待实现。主审核查时发现老格式沙箱默认百年截止可能经 v22 的详情及列表返回；实现阶段应核对默认、显式百年和独立截止三种情况。[独立结论与源码依据](records/design-review.md#工作项-8-设计-v25-独立评审)

## 2026-12-03 本地实现 v22

Codex 在现有分支 `feat/e2b-paused-retention-261202` 上完成了[批准的 v22](spec.md)。源码工作树为 `worktrees/issue-1299-paused-retention-v18`。HEAD 与旧行为对照基线均为 `c75ce7dfc2a50ac56198213d93bf5acdcfff34de`。开始时有 47 个变更文件。最终 53 个已修改或新增文件的 SHA-256 为 `382be74e831228f5281901c38edf7acbeca9f455296f4152a5653241060efdb0`。在源码工作树可用下列命令复核，范围包括暂存、未暂存和未跟踪的源码。

```sh
{ git diff --name-only -z HEAD; git ls-files --others --exclude-standard -z; } |
  LC_ALL=C sort -zu | xargs -0 shasum -a 256 | shasum -a 256
```

新交付沿用认领或克隆最终写入前的起算点。已暂停 PUT 原子写入保留策略和本轮绝对截止。Controller、Gateway 和 Manager 按交付身份、状态、暂停周期及资源版本处理恢复、续期和回收。老交付稳定时标准 PUT 返回 409，既有暂停、恢复、connect、set-timeout 和自动调谐沿用基线。固定 SDK 查询旧详情可以省略整个 lifecycle，HTTP 逐字段返回已知的时长和截止。

本地验证覆盖 Go 包、三轮关键竞态、Manager 与 Controller 二进制入口、Gateway 共享插件构建。生成命令 `make generate manifests` 通过，未产生 CRD 或客户端差异。生成器提示现有 UpgradeAction 别名与 LifecycleAction 的注释不同。Controller 的 1257 项依赖中没有 API 层或 Manager 包。

在上述源码工作树执行以下检查。包测试输出位于本机 `/private/tmp/oka-workitem8-v22-final-integrated.log` 和 `/private/tmp/oka-workitem8-v22-final-manager.log`，并发检查输出位于 `/private/tmp/oka-workitem8-v22-final-race.log`。

```sh
go test -count=1 ./pkg/servers/e2b ./pkg/sandbox-manager/infra/sandboxcr ./pkg/controller/sandbox ./pkg/controller/sandboxupdateops ./pkg/lifecycle/claim ./pkg/sandbox-gateway/wake ./pkg/sandbox-gateway/filter ./pkg/utils
go test -count=1 ./pkg/sandbox-manager/infra/sandboxcr ./pkg/sandbox-manager ./pkg/lifecycle/policy ./pkg/servers/e2b/models ./pkg/utils/timeout
go test -race -count=3 ./pkg/servers/e2b ./pkg/sandbox-manager/infra/sandboxcr ./pkg/lifecycle/claim ./pkg/controller/sandbox ./pkg/controller/sandboxupdateops ./pkg/sandbox-gateway/wake -run '^(TestResumeDeadlineAfterReady|TestConnectSandboxConcurrentPausedTimeouts|TestValidatePauseAllowsOnlyCurrentManagedPause|TestSandbox_UpdatePausedRetentionAfterConflict|TestSandbox_ResumeRetryRejectsNewPauseWithSameCompletionTime|TestSandbox_PauseUsesCurrentRetentionAfterConflict|TestSandboxWritesRejectSameNameReplacement|TestSandboxReconciler_RetentionDeletionConflict|TestScheduledResumeRuntime|TestApplySandboxPatch_TemporaryResumeEndsCurrentPause|TestWake|TestWakeRejectsReplacementAfterPassingInformerUIDCheck)$'
go build ./cmd/agent-sandbox-controller ./cmd/sandbox-manager
make build-sandbox-gateway
```

固定 E2B 源码 `4811446c` 的 Python 和 JS SDK 经原生和 Kruise 前缀路由运行，共四组通过。HTTP 和 Manager 为实际实现，Kubernetes 使用 fake client，暂停完成状态由测试构造。32 个旧对象更新请求均返回带原因的 409，逐次验证完整 CR 和资源版本保持一致。旧暂停对象的 HTTP 响应包含 3600 秒及真实截止，两端 SDK 均能读取该截止；新对象的 1h500ms 在 HTTP 读回 3601 秒并保留实际到期的毫秒。复现入口 `bash /private/tmp/oka-item8-v22-sdk.a9zaIc7n/replay.sh`，同目录保存 `replay.log`、固定依赖哈希和源码清单。

源码保留在本地。v22 独立设计复审、独立实现审查、真实集群及人工验收、源码提交与发布均待进行。Gateway 运行中流量自动续期属于需求提交 `3bfd896` 新登记的待设计事项。

## 2026-12-03 首次交付的运行起点

在开发树 `worktrees/issue-1299-paused-retention-v18` 中，认领和克隆改为在最终写入前取时。冷创建、热领用和克隆把策略及期限放入原有的 Create 或 Update。移除两条路径上的 `ReceivedAt` 透传。成功写入后的就绪等待仍计入运行窗口。[设计](spec.md#新交付的生命周期) · [用户决定](decision.md#首次交付的运行起点)

Go 定向测试通过，覆盖认领和克隆在配额检查之后计算期限、认领冲突、克隆就绪失败重试，以及 E2B 创建请求和读回。此次改动的独立评审和集群验收待进行。

## 2026-12-02 本地实现 v18

用户要求实现需求 8，并在确认旧树含有暂存、未暂存和未跟踪源码后，明确选择「直接丢弃旧树全部未提交改动」。已删除旧工作树 `worktrees/issue-1299-paused-retention` 和本地分支 `feat/e2b-paused-retention-261130`。旧分支 HEAD 为 `f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358`，位于当前上游历史中。

Codex 在刷新并核验 OpenKruise Agents 的 `upstream/master` 后建立了 `worktrees/issue-1299-paused-retention-v18`，分支为 `feat/e2b-paused-retention-261202`，基线与初始 HEAD 均为 `c75ce7dfc2a50ac56198213d93bf5acdcfff34de`。源码保留在本地工作树。实现包含 E2B 创建、PUT、查询、Manager 与 sandboxcr 的策略传递、认领和克隆、Controller 暂停和版本条件删除，以及显式、定时和流量恢复。标准写入开关默认关闭。

最终 44 个已修改及新增文件的内容指纹为 `d9749581247417c45f2ddece5aaa3b16b64162063537f07a809bcc8c7c323097`。在新工作树运行 `git ls-files -mo --exclude-standard -z | LC_ALL=C sort -z | xargs -0 shasum -a 256 | shasum -a 256` 可复核。

- Go 包测试覆盖 Controller 及 core、Manager 与 sandboxcr、E2B 与模型、Gateway、认领和共享策略；三个二进制入口编译通过。Controller 依赖闭包经 `go list -deps` 核对。续期冲突、手动暂停重试、旧观察删除、流量唤醒等定向测试以 `-race -count=3` 通过。旧格式移除保留期遇到冲突时仍保存 `forever`，只有暂停期限的计时对象也在成功手动暂停时写入回收截止。Go 源文件通过 gofmt 和差异空白检查。
- 在本机通过真实 E2B HTTP 路由、Manager 和 sandboxcr，使用 fake Kubernetes 及模拟的暂停完成状态验证 SDK。固定 E2B 源码 `4811446c` 中的 Python 和 JS SDK 分别经原生及 Kruise 前缀路由通过。两端验证默认、有限、显式百年、移除、never-timeout 和续期。旧扩展的 `1h500ms`、`500ms`、`1h` 在详情与列表响应读回 3601、1、3600 秒，新布局的实际到期时间保留毫秒。SDK 公共列表暴露到期时间，列表保留秒数通过底层模型或客户端验证。两端固定源码标号为 2.66.0，正式发行包与该快照有差别。
- 本机测试日志位于 `/private/tmp/oka-item8-v18-sdk.qf1NvkRK/`，包括 `integrated-go.log`、`retention-race-final.log`、`sandboxcr-final.log` 和 `v18-sdk-verified.log`。独立实现审查、真实集群 E2E、混合版本回滚、人工验收及源码发布仍待进行。流量与定时唤醒窗口已有本地用例，按设计单独验收。

## v18 已批准并通过独立复审

用户于 2026-12-02 确认完整 v18。该版本将向上取整限定在 E2B 详情和列表，并明确新版沙箱的续期起点随解除暂停的写入清除。[当前设计](spec.md) · [批准记录](decision.md#完整设计批准)

同日独立复审核对了 v16 两项阻塞、新旧沙箱的暂停与续期、SDK 实际公开的字段，以及失败交付的调试留存。评审时源码工作树中的实现对应 v11。源码基线测试、SDK 版本和失败留存场景见[独立复审记录](records/design-review.md#工作项-8-设计-v18-独立复审)。

通用范围约束已写入工作项源码工作树的 `pkg/servers/e2b/AGENTS.md`，随本次源码变更保留在本地。

## 设计 v16 已批准，独立评审要求修订

2026-12-01，独立设计评审确认新版 E2B 运行截止的写入时机合理。待修订的是 Controller 自动暂停时如何从 CR 区分可撤销的运行截止和独立硬期限，以及无旧保留键的存量对象在自动暂停时如何处理已有删除时间。[v16 评审记录](records/design-review.md#工作项-8-设计-v16-独立评审)

在旧源码 `02fe6e26` 上重跑 Controller 的四组现有用例，覆盖终态清理、删除期限、暂停期限和探针暂停，均通过（`go test -count=1 ./pkg/controller/sandbox -run '^(TestSandboxReconciler_CompletedSandboxShutdownTime|TestSandboxReconciler_HandleShutdownTimeout|TestSandboxReconciler_HandlePauseTimeout|TestPauseSandbox)$'`）。这些路径与 `f6bd5748` 的已提交源码一致。结果仅验证旧行为。

设计阶段核对了 E2B 规范及提交 `f6bd5748` 的运行状态读取、超时与空闲暂停、旧定时唤醒和终态清理。运行中单改策略不会改变本轮的两个期限。只有实际发起暂停的写入可以撤销本轮运行截止，旧已暂停对象续期仍须替换旧回收时间。旧 Controller 积压期间 Manager 可能按原截止暂时报过期。基线终态清理依赖已保存的 shutdownTime，用户已确认沿用此规则并接受未设截止的终态对象可能长期保留。源码工作树保留 v11 工作及 v12 提案。用户于 2026-12-01 批准完整 v16。

## 设计 v15 候选

用户补充保留策略写入与 shutdownTime 必须同步。v15 对照旧 E2B 创建、暂停和唤醒的期限布局，以及当前 E2B PUT 契约，列出了新版 Manager 写入新旧交付时的最终值，补充缩短、延长及旧版本删除请求的验收例子。[现行期限规则](spec.md#新交付的生命周期)

## 设计 v14 候选

旧 E2B 的认领与克隆共用创建路径。保留注解自 `8e562f465` 引入，更早的 E2B 对象可能没有该键。`f6bd5748` 上的 Controller 通过旧键和两个实际截止决定能否先暂停，手动暂停可随成功写入回填旧策略。v14 沿用这条规则来覆盖延迟调谐及定时唤醒，明确了无旧键对象、never-timeout 和终态的边界。[兼容设计](spec.md#存量与升级) · [取舍记录](decision.md)

在干净的旧源码 `02fe6e26` 运行 Controller 的 `HandleShutdownTimeout`、`HandlePauseTimeout`、`PausedResumeTimeReached_Resume` 和 `PauseSandbox` 四组现有单测，均通过。该 Controller 包及其保留期和 timeout 工具在 `02fe6e26` 至本工作项基线 `f6bd5748` 之间无差异。这是旧行为验证。v14 的实现、独立设计评审和集群验证均待后续开展。

## 2026-12-01 设计 v13 候选

用户要求分开暂停保留时长与绝对删除期限。[当前设计](spec.md)按本次指示修订；完整候选待批准，尚未独立评审。设计核对了实际源码工作树的 HEAD `f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358` 和未提交实现。Stop 与 Checkpoint 复用 Pod 消失后的完成路径，普通恢复和升级中可能暂时保留 Paused=True。基线在旧保留注解与运行到期暂停同时触发时允许先暂停。E2B OpenAPI、Python 和 JS SDK 以及 #1299 均明确要求已暂停 PUT 从更新时重算。协议依据及运行期限、存量兼容的决定进展见[用户决定](decision.md)。

源码工作树保留 v11 实现、v12 提案和 sandboxcr 的请求起算说明。v13 的暂停完成起点是从状态推导的新契约；后续实现须对齐提案和适用的包说明。本次仅修订项目设计记录。

## 2026-12-01 设计 v12

用户选择从 Infra 接到请求时计时，并要求 Controller 按 Sandbox spec 执行。v12 补齐两类自动暂停的期限写入，保留存量自动唤醒规则。当前 [设计](spec.md) 与[用户决定](decision.md)记录此次收缩。源码工作树中的 `docs/proposals/20261201-e2b-paused-retention.md` 同步该行为，`pkg/sandbox-manager/infra/sandboxcr/AGENTS.md` 保存适用于该包的通用计时约束。

原工作树保留 v11 实现和测试。v12 的 CRD、生命周期路径和测试尚未实现，后续独立设计评审应覆盖请求起点、暂停与续期仲裁、spec 持久化和存量边界。v11 的独立结论及验证数据仅覆盖对应版本。

## 2026-12-01 实现审查修订

Codex 主审与四位专项审查者对指纹 `2ee7f766eb67dd032eaffe3f148f2ba325d4bac91a49de3aad82cb6cbba58683` 的实现给出 `Changes required`。用户随后授权修复。Codex 在原分支处理了升级后暂停周期、恢复与手动暂停竞争、按名字刷新后的交付身份校验、存量显式恢复的延迟续期、终态 PUT、Gateway 分层、静态写入分支和回滚说明，并补了区分新旧交付和各竞态的回归断言。

修订后仍以 `f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358` 为 HEAD 和比较基线，39 个源码变更文件的内容指纹为 `605e34493893448f5f6151c97b8ea503b65c448da552fe14d928049f2378fd37`。该版本待独立复审。

同日状态核对确认 `worktrees/issue-1299-paused-retention` 的 HEAD 和指纹仍匹配上述修订版，未提交源码继续保留。人工验收和源码交付待完成。上游需求仍开放。[GitHub Issue #1299](https://github.com/openkruise/agents/issues/1299)

Controller 与 core 包测试通过。Controller、E2B、Sandbox CR Infra 和 Gateway 的定向并发与回归用例以 `go test -race -count=3` 通过。Python 和 JavaScript SDK 2.66.0 的本地 HTTP 验证通过，Kubernetes 后端使用 fake client。实际集群和混合版本回滚仍待验证。

## 2026-12-01 本地实现与验证

根据已批准并独立复审通过的 v11，Codex 在原源码工作树 `worktrees/issue-1299-paused-retention`、分支 `feat/e2b-paused-retention-261130` 完成实现。工作树原先干净，核验上游地址并重新获取 `upstream/master` 后，将源码快进至 `f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358`。该提交是本次实现基线与 HEAD。39 个已修改或新增的源码和测试、提案文件均在此工作树。内容指纹为 `2ee7f766eb67dd032eaffe3f148f2ba325d4bac91a49de3aad82cb6cbba58683`，可在该树运行 `git ls-files -m -o --exclude-standard -z | LC_ALL=C sort -z | xargs -0 shasum -a 256 | shasum -a 256` 复核。

- 标准 v2 创建、保留期 PUT、详情和列表均支持新协议。v1 创建继续忽略这个新增字段，旧 metadata 与暂停请求头继续生效。新增的 Manager 开关 `--e2b-enable-paused-retention` 默认关闭，待同一批沙箱的 Manager、Controller 和 Gateway 全部升级后启用。关闭期间仍可查询，标准保留期写请求返回 503。
- Controller 在公布暂停完成前保存本轮起算时刻和回收期限；版本条件保护回收、续期及恢复。新交付在流量或定时唤醒时切换到运行期限，旧交付沿用原唤醒行为。显式恢复的胜者在就绪后可以补足运行时间，后到者保留胜者写入的期限。PUT 的跨 Manager 缓存一致性边界见[用户决定](decision.md)。
- 运行受影响包的 `go test -count=1`，覆盖 Manager 命令与业务层、Infra 与 Sandbox CR、E2B 及模型、Claim、Gateway 的 wake/filter、Controller 及 core、运行策略、暂停保留和期限工具，共 15 个包。Controller 暂停完成与过期回收、PUT 写入途中跨期与冲突重试、Gateway 唤醒、显式恢复的并发用例另以 `-race` 重复运行。改动文件通过 gofmt 及 `git diff --check`，Controller 的 Go 依赖闭包不含 Manager 或 API 层。
- E2B `4811446c` 对应的 Python 和 JavaScript SDK 均为 2.66.0。两端实际调用本机 Go HTTP 服务，分别走原生和 `/kruise/api` 路由。验证了新旧沙箱详情和列表、运行中 PUT 保留当前运行期限、已暂停 PUT 重新起算、显式移除、显式 100 年、范围校验及旧 never-timeout。SDK 上游专项分别通过 55 和 37 项。本地服务走实际鉴权、Manager 和 Infra，使用 fake Kubernetes 客户端并预置暂停完成状态。Controller 单独运行调谐用例。集群 E2E、独立实现审查、人工验收和源码发布均待进行。

2026-11-30 通过 GitHub 回读 [#1299](https://github.com/openkruise/agents/issues/1299)，issue 为 open，当前无评论。协议与 SDK 以 [E2B 4811446](https://github.com/e2b-dev/E2B/commit/4811446c551f7d6f860043a3a079d70adb5a0301) 为取证版本。

源码核对基线为当时刷新并验证的 OpenKruise Agents `upstream/master` 提交 `02fe6e264c941e9138a74d1262dc7c3d1398cfb1`。用户要求先设计时，源码工作树 `worktrees/issue-1299-paused-retention` 已从该基线创建，分支为 `feat/e2b-paused-retention-261130`。回读确认工作树干净，源码未修改。实际开始开发前重新核验上游基线。

## 设计取证

- 运行了 E2B `4811446` 的 Python 生成模型 `SandboxDetail.from_dict` 与 `ListedSandbox.from_dict`。任一保留字段缺失都会触发 `KeyError`。两个字段都显式返回 `null` 时可以解析，显式 100 年秒数与 RFC 3339 到期时间也能解析。使用的是代表当前响应形状的本地数据，未运行集群或端到端测试。
- Python 和 JS 的 `get_info()` / `getInfo()` 只有拿到响应中的 `lifecycle` 对象才向调用方公开保留期。源码基线的 `models.Sandbox` 省略了该对象。设计因此补齐标准详情中的 `lifecycle`。[Python SDK](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/packages/python-sdk/e2b/sandbox/sandbox_api.py#L1359-L1372) · [JS SDK](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/packages/js-sdk/src/sandbox/sandboxApi.ts#L1723-L1732)
- Kruise 的共享详情转换将暂停中和恢复中也折叠成 `paused`。实际暂停完成以 Sandbox 的 `Paused=True` 条件及相应阶段为证，暂停完成条件已有转换时间。自动回收当前按 `ShutdownTime` 发起删除，删除未带读取版本的前置条件。旧的手动暂停则在进入写入重试前计算保留期限。设计已覆盖这两个并发边界。[沙箱状态映射](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/utils/utils.go#L269-L306) · [暂停完成条件](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandbox/core/util.go#L90-L116) · [期限删除](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandbox/sandbox_controller.go#L1251-L1298) · [手动暂停](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/servers/e2b/pause_resume.go#L43-L75)
- 在源码基线中，手动暂停可通过旧请求头或创建时保存的策略将 `ShutdownTime` 改为暂停请求时间加有限保留期。当沙箱已开启流量唤醒且 `PauseTime` 为空，网关唤醒仍沿用该 `ShutdownTime`，控制器到期可删除已恢复运行的沙箱。`PauseTime` 非空时，网关会重置 `ShutdownTime`。这一行为在引入标准 PUT 前就已存在。结论来自源码核对。[旧暂停计时](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/servers/e2b/pause_resume.go#L128-L155) · [流量唤醒](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/sandbox-gateway/wake/wake.go#L154-L200)
- 创建时只有运行到期暂停的沙箱会保存 `OnIngressTraffic.PauseTimeout`。运行到期删除的沙箱只保存绝对截止时间，随后该时间会被暂停回收期限覆盖。E2B v2 connect 省略 timeout 时使用 300 秒，已有的计时沙箱恢复下限也是 300 秒。[创建行为](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/servers/e2b/create.go#L415-L460) · [connect 默认值](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/servers/e2b/pause_resume.go#L396-L416)
- 探针定时恢复走 Sandbox Controller 的独立路径。探针配置提供任务时间和提前量，当前定时恢复只解除暂停。流量唤醒规则中的时长不能作为探针运行时长的依据。[探针配置](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/api/v1alpha1/sandbox_types.go#L382-L410) · [探针定时恢复](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandbox/auto_pause.go#L590-L626)
- `NextResumeTime` 由任务时刻减有效 `leadTime` 得到。定时规则由池、认领或克隆在交付时落到 Sandbox 上，创建入口开关流量唤醒时只改变流量规则。认领时移除 SandboxSet 的所有者引用，滚动更新只处理未认领对象。受支持的升级操作只更新 Pod 模板。自定时唤醒引入起，提前量默认值为五分钟。结合用户确认的管理边界，现有唤醒时间与 Sandbox 自身的提前量足以还原任务时刻。[提前量计算](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandbox/auto_pause.go#L438-L505) · [认领](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/lifecycle/claim/engine.go#L1063-L1092) · [流量规则写入](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/lifecycle/claim/sandbox.go#L384-L417) · [温池滚动更新](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandboxset/rolling_update.go#L111-L127) · [升级操作](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandboxupdateops/patch.go#L142-L163)
- 2026-12-01 核对了存量交付的到期顺序。旧空闲探针暂停可将两个期限同时写成暂停保留的截止时间。旧定时恢复只解除暂停，带旧保留注解的沙箱在运行中两个期限同时到达时可先进入暂停并延长期限；一直处于暂停状态时按删除期限回收。旧网关对只有 `ShutdownTime` 的沙箱保留原值。v10 依据用户决定保留这些可观察结果，标准保留期 PUT 只更新保留策略及相关期限。[空闲暂停与定时恢复](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandbox/auto_pause.go#L590-L655) · [到期调谐](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandbox/sandbox_controller.go#L1195-L1275) · [流量唤醒](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/sandbox-gateway/wake/wake.go#L154-L200)
