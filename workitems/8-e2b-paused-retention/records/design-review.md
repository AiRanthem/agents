# 工作项 8 设计 v27 独立评审

2026-12-08，**独立设计评审通过，无阻塞项**。主审为 Qoder（Ultimate）独立评审会话，未参与任何版本的设计编写。评审对象为项目提交 `0523e14e4abb8d1ac0a0596cdc3b19db50e11fdc`：[设计](../spec.md) SHA-256 为 `536575195ce72abcabd8725d12dc68f31e186785e4a1b078b427084f89c34760`，[需求](../requirement.md) SHA-256 为 `14b844fb43616dd630c46c683de1899419632557f249a15bdb45a478f84b208a`。设计与[用户批准的版本](../decision.md#v27-设计批准)一致。本次重点核查 v27 相对 v26 的运行起算简化；未变的暂停保留期、存量兼容和流量续期契约沿用下文 v26、v25 的独立评审覆盖。

- **准备提交时取时。** 认领、克隆和自动唤醒在业务侧完成资格检查、准备写入时计算新运行截止。同一对象版本的重发沿用写入中已有的截止；版本冲突重读后按最新状态重新判断并重新取时。限流、连接等待、退避和随后等待就绪计入运行窗口。这组规则可由[交付写入准备](../../../worktrees/issue-1299-paused-retention-v18/pkg/lifecycle/claim/write.go)和[发送期期限改写](../../../worktrees/issue-1299-paused-retention-v18/pkg/lifecycle/sandboxwrite/transport.go)的分工实现：取时在准备阶段完成，发送阶段只沿用该值。
- **到期检查保留。** 受现有期限约束的写入在每次发送和客户端重发时按当前时间检查对象版本上的有效期限，到期即拒绝这次发送；已发出的写入按实际胜出的版本裁决。工作树定向测试 `TestTransportRejectsRewoundBodyAtDeadline` 通过，确认发送前检查会拒绝到期后的重发。
- **其余契约未变。** 暂停完成起算、临时升级沿用原截止、并发保留期 PUT 以最后成功提交为准、老格式稳定对象返回 409 且既有 API 行为不变、详情和列表逐字段读回。固定版本 SDK 的映射与设计一致：Python `from_client_lifecycle` 只在详情含 `lifecycle` 时暴露保留时长，JS `getInfo` 由 `pausedRetentionSeconds` 和 `expiresAt` 生成公开对象。
- **实现交接（非设计缺陷）。** 本地完整开发树对应 v26，其交付写入仍在每次发送时按当前时间刷新截止，与本版“同一版本重发沿用已计算截止”的规则不同。实现对齐 v27 时需改为准备阶段取时，并复核依赖该行为的重发与冲突重试测试。

源码对照为基线 `c75ce7dfc2a50ac56198213d93bf5acdcfff34de` 和本地开发树内容指纹 `420fbaec00c671ecea2d6b9c3c3072e10dd7541063fada465234cf73591f642b`。评审核对了完整设计、批准记录与上述源码路径，未执行真实集群、Envoy 长连接或 SDK 端到端回放；这些留给实现验收。本结论只覆盖设计，不是 v27 实现审查或人工验收。

# 工作项 8 设计 v26 独立评审

2026-12-08，**独立设计评审通过，无阻塞项**。主审为 OpenCode 旗舰（Ultra），未参与任何版本的设计编写；独立的只读专项会话核对了临时升级路径。评审对象为项目提交 `573889bd3bd4f69026cc9de38d62094e7f38db3b`：[设计](../spec.md) SHA-256 为 `9a74d855d6a9a924f9d4b5d388de7e4ab327f261a585cbd86b8b3185aedb4f51`，[需求](../requirement.md) SHA-256 为 `14b844fb43616dd630c46c683de1899419632557f249a15bdb45a478f84b208a`。设计与[用户批准的版本](../decision.md#v26-设计批准)一致。老格式兼容和 Gateway 流量续期等未变部分沿用下文 v25 的独立评审结论。

- **临时升级。** 原暂停完成时间推算的截止和 PUT 显式写入的截止，在升级进行、成功、取消或临时 Pod 消失后都继续有效。详情、列表和 Controller 应使用同一个有效截止。实现验收需分别覆盖这两种截止：若升级成功后删除临时 Pod，Sandbox 状态写回失败，重试不能因 Pod 消失而把业务沙箱误判为 `Failed`，导致没有 `shutdownTime` 的对象错过原回收时间。这是从[升级成功的状态转换](https://github.com/AiRanthem/agents/blob/351e7b7b7f0c114909f4ed267ee4c783a1b96727/pkg/controller/sandbox/core/upgrade_control.go#L291-L305)及[终态判断](https://github.com/AiRanthem/agents/blob/351e7b7b7f0c114909f4ed267ee4c783a1b96727/pkg/controller/sandbox/sandbox_controller.go#L922-L952)确认的实现风险，不改变真正终态的清理规则。
- **普通恢复。** 解除业务暂停时原保留截止失效。独立 `ShutdownTime` 到期仍可删除；已到期的 `PauseTime` 等进入 `Running` 后才执行。[首片](https://github.com/openkruise/agents/pull/1341)已覆盖这条规则，完整 v25 开发树仍在 Pod 为 `Pending` 时再次暂停。
- **并发保留期 PUT。** [E2B 接口](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/spec/openapi.yml#L6060-L6068)替换保留策略。每个请求保留 Infra 首次收到它的时刻，冲突重读后重新检查交付、暂停周期和到期资格。最后成功写入的请求生效，即使它的截止较早。恢复或删除已胜出时，旧请求不能覆盖结果。

源码对照为上游 `dab55402`、首片 `351e7b7` 和基线 `c75ce7df` 上的完整开发树快照 `15f016c`。首片的 `TestSandboxReconciler_ResumeBeforeNextPause`、`TestSandboxReconciler_ShutdownUsesObservedSandboxVersion` 及完整树的 `TestSandbox_UpdatePausedRetentionAfterConflict` 均通过。双 PUT 逆序提交和升级收尾故障按源码时序核对，未在真实集群复现。本结论只覆盖设计，不是 v26 实现审查或人工验收。

# 工作项 8 设计 v25 独立评审

2026-12-04，**独立设计评审通过，可实施**。主审为独立 Codex 会话 `v25_review`，以干净上下文评审，未参与历次设计编写或修订。用户批准并授权送审的项目提交为 `e4e975f93da76de46b5fa262e53fb7ed59c40383`，设计 SHA-256 为 `be9f7815a5959279d7e37b317510edfb74ecdce63c315c909b02892de7b177ed`，需求 SHA-256 为 `df9dedae9b5cb17f296e2005ae1b2729d775612a0c5d5f8388463953b619816c`。审查对照源码基线 `c75ce7dfc2a50ac56198213d93bf5acdcfff34de` 及本地 v22 实现，重算其内容指纹为 `382be74e831228f5281901c38edf7acbeca9f455296f4152a5653241060efdb0`。[批准记录](../decision.md#v25-完整设计批准)

主审检查了完整 v25。v18 的历史通过覆盖当时的暂停周期及终态规则；v21 的旧 SDK 读回曾阻塞，v22 此前待独立复审。本轮重新核查旧格式查询、原有 SDK 调用、认领和克隆、暂停与恢复、定时和流量唤醒、显式续期、终态及到期竞争。旧详情省略无法完整构造的 lifecycle，固定版本的 Python 和 JS SDK 仍能解析已知的 expiresAt。旧 SDK 的 set-timeout 后回退到 resume、v1 connect，以及 v2 默认 300 秒分别与基线比对。[Issue #1299](https://github.com/openkruise/agents/issues/1299) · [固定 SDK 的 Python 详情映射](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/packages/python-sdk/e2b/sandbox/sandbox_api.py#L1359) · [JS 详情映射](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/packages/js-sdk/src/sandbox/sandboxApi.ts#L1723)

创建时的阈值与本次交付同次确定，可以覆盖克隆源的显式零值；严格百分比比较与写入运行截止时的整秒取整可以分别实现。续期先写入时，延迟的到期暂停或删除按版本发生冲突并重判；暂停或删除先写入时，旧流量工作结束。主审核查了 Controller 的版本条件 patch、带 UID 和资源版本前置条件的删除，以及独立 Gateway 的准入、恢复后身份复核、限流隔离和退出取消边界。

固定 Envoy contrib 1.37.3 的默认升级链与 Go 过滤器支持请求和响应两个方向的数据回调。主审核查了 SSE 下行数据、HTTP/1.1 WebSocket 升级、SessionService 分流，以及同为 503 时如何凭响应来源区分上游应用与 Envoy 本地回复。此次为设计与源码查证，真实 Envoy 数据流、集群并发、混合版本及端到端验收留给实现阶段。[Envoy 1.37.3 升级链](https://github.com/envoyproxy/envoy/blob/v1.37.3/docs/root/intro/arch_overview/http/upgrades.rst#L9) · [本地响应路径](https://github.com/envoyproxy/envoy/blob/v1.37.3/source/common/http/filter_manager.cc#L1028)

**v22 实现交接。** 老格式计时沙箱在手动暂停时使用默认 `forever`，基线会写入百年 `shutdownTime`。当前 v22 的 `GetLifecycle` 对已暂停老对象读取该绝对时间，E2B 详情和列表可能把默认百年日期作为 `expiresAt` 返回。按已批准设计，此场景应返回 JSON `null`；显式数值百年、以及时长未知但确有独立截止的旧对象仍须返回各自能确认的值。此项来自静态源码反例，后续实现应修正并覆盖该组合。独立主审未发现阻止实施的设计问题。[旧版暂停计算](https://github.com/openkruise/agents/blob/c75ce7dfc2a50ac56198213d93bf5acdcfff34de/pkg/servers/e2b/pause_resume.go#L104) · [本地 v22 观察路径](../../../worktrees/issue-1299-paused-retention-v18/pkg/sandbox-manager/infra/sandboxcr/lifecycle.go) · [E2B 输出映射](../../../worktrees/issue-1299-paused-retention-v18/pkg/servers/e2b/sandbox.go)

# 工作项 8 设计 v21 独立评审

2026-12-03，结论为**需要修订**。送审的项目提交是 `1ead28fc4da067d8800465cb197bc4d0f3fcd5db`，源码基线是 `c75ce7dfc2a50ac56198213d93bf5acdcfff34de`。Codex 主审在审查时未参与 v21 或之前的设计编写，另由独立会话核对了旧 SDK 行为和迁移边界。主审随后参与编写 v22。

旧扩展可保存一小时保留时长。空闲探针暂停后，旧 Controller 可把两个期限都写成同一回收时刻，无法由此还原最初的运行到期动作。固定提交 `4811446c` 的 Python 和 JS SDK 回放表明，省略详情中的 `lifecycle` 时，两者仍能读取 `expiresAt`，但公共详情对象无法取到响应中的保留时长。这与 v21 需求对旧对象的 SDK 读回验收有冲突。[基线探针暂停](https://github.com/openkruise/agents/blob/c75ce7dfc2a50ac56198213d93bf5acdcfff34de/pkg/controller/sandbox/auto_pause.go#L637-L651) · [Python SDK](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/packages/python-sdk/e2b/sandbox/sandbox_api.py#L1359-L1372) · [JS SDK](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/packages/js-sdk/src/sandbox/sandboxApi.ts#L1723-L1737)

两项非阻塞发现涉及旧 connect 在恢复就绪后补足运行时间，以及旧 Gateway 在流量唤醒未配置暂停时长时仍可能保留百年删除截止。本轮审查覆盖设计、基线源码及 SDK 映射，未运行集群迁移或 E2E。

# 工作项 8 设计 v4 独立评审

**结论为需要修改。** 评审对象是项目提交 `9cf39630e3745a28e34862874c62caaaa0489e55` 的[需求](../requirement.md)、[设计 v4](../spec.md)和[用户决定](../decision.md)。设计文件的 Git blob 为 `274b96382c0ad241a1190f09d87661631dfe9084`。本次 Codex 主审及协助源码取证的评审会话均未参与设计编写。用户已确认流量唤醒的运行时长，完整 v4 的批准仍待确认。

## 高优先级 · 探针暂停会改变网关用来识别运行模式的字段

v4 约定，原本运行 30 分钟后删除的沙箱，流量唤醒后仍运行 30 分钟。但表中用暂停对象是否存在 `PauseTime` 区分运行模式。如果沙箱同时启用空闲探针和流量唤醒，空闲探针触发暂停时，会把 `PauseTime` 和 `ShutdownTime` 都写成暂停回收时间。此时按 v4 的表会进入“运行到期暂停”分支，清掉 `PauseTime` 并设置 100 年的 `ShutdownTime`，跳过已保存的 30 分钟。旧对象在同样条件下也会跳过已约定的 300 秒回退。[设计中的分支表](../spec.md#流量唤醒后的运行期限) · [创建时的运行模式](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/servers/e2b/create.go#L417-L456) · [探针暂停写入](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandbox/auto_pause.go#L637-L655) · [网关分支](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/sandbox-gateway/wake/wake.go#L154-L192)

修订应明确网关如何识别暂停前的运行到期动作，并说明已暂停且缺少新字段的存量对象如何处理。验收应从“运行到期删除”的沙箱出发，经过空闲探针暂停，再经流量唤醒，检查恢复后的实际删除时间。此次运行了基线单测 `TestPauseSandbox/retention_annotation_-_expired_shutdown_time_extended`，用例通过，确认探针路径会持久化原来不存在的 `PauseTime`。[测试输入和断言](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandbox/auto_pause_test.go#L1771-L1836)

## 高优先级 · 标准 PUT 写入的暂停期限会延续到探针恢复后的运行期

考虑运行到期删除、启用定时恢复探针的沙箱。沙箱手动暂停，`PauseTime` 为空，保留期默认为 `forever`。12:00 对已暂停的沙箱 PUT 一小时，按 v4 必须将 `ShutdownTime` 改为 13:00。探针于 12:59 按计划恢复，控制器只写 `spec.paused=false`。13:00 即使沙箱已经运行，控制器也会按这个暂停期限删除它。两次写入顺序执行即可出现问题，乐观锁无法消除该结果。新增 PUT 使原本按默认 100 年保留的存量沙箱也能进入这条路径。[手动暂停保留运行模式](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/servers/e2b/pause_resume.go#L145-L155) · [定时恢复](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandbox/auto_pause.go#L599-L626) · [截止后删除](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandbox/sandbox_controller.go#L1254-L1274)

修订应约定定时恢复成功时如何结束本轮暂停保留计时，以及随后使用哪条运行期限。探针配置记录任务时间和提前量；用户对 `shutdownTimeout` 和 300 秒的决定针对流量唤醒。验收应覆盖仅启用定时恢复、在暂停截止前成功恢复的沙箱，并检查它越过原暂停截止时间时的状态。[探针配置](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/api/v1alpha1/sandbox_types.go#L382-L410) · [已有用户决定](../decision.md)

## 评审范围

2026-11-30 核对了 OpenKruise Agents 源码基线 `02fe6e264c941e9138a74d1262dc7c3d1398cfb1`、issue #1299，以及 E2B `4811446c551f7d6f860043a3a079d70adb5a0301` 的协议与 Python、JS SDK。创建与 PUT 的整数范围、PUT 显式传 `null`、详情和列表始终返回两个可空字段、默认保留与显式 100 年的区分均可落实。详情需要提供 `lifecycle` 才能让两种 SDK 公开有限保留时长。列表的公开对象可读暂停到期时间。并发方面，v4 已要求以最新对象版本仲裁更新、唤醒和删除。此次验证包括源码、协议映射和上述基线单测，未执行新功能的 SDK 或集群端到端测试。[需求来源](https://github.com/openkruise/agents/issues/1299) · [E2B 更新契约](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/spec/openapi.yml#L6060-L6102) · [Python 详情映射](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/packages/python-sdk/e2b/sandbox/sandbox_api.py#L1359-L1370) · [JS 详情映射](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/packages/js-sdk/src/sandbox/sandboxApi.ts#L1723-L1737)

# 工作项 8 设计 v5 独立评审

**结论为需要修改。** 评审针对项目提交 `f226c6201c79d2ef4da2c41cf5f97113a96161d0` 对应的 v5，设计 SHA-256 为 `ee466a38f9e9619e09ca68cf1d1cd20acd09b672ebca6aa4505ad518a6fdaf5d`。Codex 主审接受 v5 评审时尚未参与该设计的编写，另一位 Codex 评审者核对标准协议与 SDK。v5 未获完整批准。

- **高 · 旧对象只有 `ShutdownTime` 时仍可能原本到期暂停。** 旧网关在无流量暂停时长时清空 `PauseTime`，再次手动暂停把 `ShutdownTime` 改为暂停回收期限。v5 将这种形态解释为到期删除，重新唤醒后可能五分钟就回收。[旧网关](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/sandbox-gateway/wake/wake.go#L158-L192) · [旧手动暂停期限](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/servers/e2b/pause_resume.go#L145-L155)
- **中 · 旧探针计划按当前提前量反推任务时刻可能提前回收。** 旧计划只保存 12:55 的唤醒时刻时，若暂停中把提前量从五分钟改为零，v5 估算任务在 12:55 开始，使五分钟运行期限在原任务开始的 13:00 耗尽。[旧调度记录](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/api/v1alpha1/sandbox_types.go#L504-L524) · [任务时刻决定](../decision.md)

评审核对了 Agents `02fe6e26`、issue #1299 和 E2B `4811446c`。标准 HTTP 和 Python、JS SDK 映射专项未发现阻塞问题。v5 评审未运行 SDK 联调或集群验收。

# 工作项 8 设计 v6 独立评审

本次会话先独立审查 v6，结论为需要修改。输入设计 SHA-256 为 `f0cac1a0dda40e75c52649a77c9abc18bc36ef948351b8b913bed848e8455b48`，源码基线为 `02fe6e264c941e9138a74d1262dc7c3d1398cfb1`。评审指出两项问题：旧对象没有足够信息可靠还原创建时的策略与时长，`never-timeout` 下旧保留设置、HTTP 字段及 SDK 读回语义需要统一。用户随后确认无期限语义和存量交付终生沿用旧行为。该主审参与了后续设计修订，v6 的结论仅覆盖 v6。

# 工作项 8 设计 v10 独立评审

2026-12-01，独立评审者 Codex（`v10_independent`，全新上下文，未参与 v1 至 v10 的编写）给出 **需要修改** 的结论。输入为用户批准的项目提交 `0cddf3922ad96516a2476cf9410ce6f0a903ff41`，设计 SHA-256 为 `ffbd8aadc7cce29c0193cde3370144ffaa32e973ab4e6c2e663b37941e41f905`，需求 SHA-256 为 `b650423d992b3e524e39fc0b782dc2e64e6d4e5c1bd0297a7bdf155f007c27b5`。源码基线为 `02fe6e264c941e9138a74d1262dc7c3d1398cfb1`。

**中 · 最后检查到写入生效之间可能跨过截止时间。** 当前客户端先计算绝对时间，再以对象版本为条件发出写入。版本条件能发现其他写入，但时间流逝本身不改变版本。例：13:00:00 到期，PUT 在 12:59:59 通过检查，13:00:02 写入。若要求在写入生效时判定到期，版本条件允许成功的结果与 v10 的 404 约定冲突。同一原因会让自动唤醒后实际剩余的时间少于从写入生效时刻算起的 300 秒。需定义核对资格和计算期限的时间点，覆盖途中跨期、先行回收以及冲突重试。该选择影响返回值和运行窗口，应由用户确认。[客户端计算与带版本条件的写入](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/lifecycle/claim/sandbox.go#L242-L267) · [版本条件的含义](https://github.com/kubernetes-sigs/controller-runtime/blob/v0.25.2/pkg/client/patch.go#L79-L86)

核对范围包括原始需求、E2B 接口与两端 SDK 映射、新交付的领取和克隆、历史流量及探针路径、无期限模式、暂停保留计时和并发。评审者实际运行指定版本 Python 的两个生成模型：两个保留字段显式为 null 及显式 100 年的样例可解析，缺少任一字段出现 KeyError。未运行新功能端到端测试。除上述时间边界外，评审未报告其他阻塞。

# 工作项 8 设计 v11 独立复审

2026-12-01，原独立评审者 Codex（`v10_independent`，未参与任何版本的设计编写）复审通过。v10 唯一的 Medium 阻塞已解决，无新增阻塞或关键证据缺口。评审输入为项目提交 `8fd3d32c36b1b35b8a184e964453463cda67419c`，v11 设计 SHA-256 为 `7acd1a2bfb971cd7b6df572c6883a7ff08b8af147592372643999b8981cf758a`。需求、Agents 源码和 E2B SDK 与 v10 评审输入相同。

复审检查了 v10 到 v11 的完整差异、带版本条件的写入重试、Controller 回收和定时恢复、Gateway 流量唤醒，以及 Kubernetes 的 UID 和版本删除前置条件。内存时序模型覆盖续期和删除分别先成功、重试时旧期限仍过期或已经延长，以及提前或晚于任务时刻恢复的计时。检查通过后写入途中跨期可以成功；先行删除或重试时到期会阻止续期。五分钟运行窗口从 13:02:00 算起、13:02:04 才生效时，剩余 296 秒。其余范围复用 v10 的独立核查。本轮验证针对设计，尚未进行源码实现和集群端到端测试。[写入裁决与恢复计时](../spec.md)

# 工作项 8 设计 v16 独立评审

**结论为需要修订。** 新版 E2B 沙箱调整 `shutdownTime` 的时机合理。设计允许 Controller 独立运行，终态清理的输入已经完整。自动暂停还缺少一条通用的 Sandbox CR 规则，存量无旧保留键的对象也缺少一个明确的回收结果。[已批准的设计](../spec.md) · [用户决定](../decision.md)

## 高 · 自动暂停时，哪一个删除截止可以撤销

假设 12:02 空闲探针发起暂停，CR 上有 `shutdownTime=12:05`。如果这个时间来自本轮运行超时，Controller 应在写 `spec.paused=true` 的同时清掉它。如果它是原生 Sandbox 显式指定的绝对删除时间，Controller 应保留它，到 12:05 仍可删除。两条要求都已获批准。设计用 `resume-runtime` 描述恢复后的动作和创建时长，也用它区分新旧交付，但没有规定哪个 CR 字段组合决定**当前** `shutdownTime` 是否随暂停撤销。根据保留期注解是否存在来清除，也会误伤同时设置硬截止与暂停保留期的原生 Sandbox。[新交付的生命周期](../spec.md#新交付的生命周期) · [分层与删除仲裁](../spec.md#分层与删除仲裁) · [原生绝对期限的决定](../decision.md#v13-修订)

应给出 Controller 从 CR 就能识别的两种输入和预期动作。可以用现有运行策略定义哪些截止只属于本轮，并保留原生绝对截止的默认含义。验收时停掉 Manager，由同一个 Controller 对两种对象发起自动暂停，一个撤销 12:05，另一个执行 12:05。由 sandboxcr 写入、Controller 读取通用注解，符合分层约定。若 Controller 要根据生产这些字段的 Manager 版本、E2B 请求或 Manager 内部函数做决定，就会越过这条边界。仓库的限制覆盖直接和间接包依赖。[控制面分层约定](https://github.com/openkruise/agents/blob/f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358/AGENTS.md#agent-sandbox-controller)

## 中 · 无旧保留键的存量对象按时自动暂停

旧 E2B 对象可能没有 `agents.kruise.io/reserve-paused-sandbox-duration`。假设它原定 12:00 暂停、13:00 删除，Controller 在 12:00 准时发起暂停。旧对象表要求用发起时刻加有效时长替换 `shutdownTime`，随后限定有旧策略和删除时间才对齐两个期限。无键时没有可取的旧时长，双期限均已到的例外此刻也未触发。保留 13:00 和套用默认百年会给出完全不同的回收结果。按原有 CR 的绝对删除契约，建议写明此例保留 13:00，并将自动暂停改写旧截止限定于符合旧保留策略的对象。手动暂停或首次 PUT 成功写入旧键后的行为已有单独约定。这是设计歧义，本轮没有核验旧实现。[存量与升级](../spec.md#存量与升级) · [既有自动暂停设计](https://github.com/openkruise/agents/blob/f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358/docs/proposals/20260626-sandbox-auto-pause.md#interaction-with-existing-e2b-timeout-mechanism)

## 通过时序推演确认的部分

- 运行中 PUT 只更新保留策略。若本轮原定 12:05 到期删除，单独 PUT 后仍是 12:05。12:02 成功提交暂停才撤销该运行截止，12:10 暂停完成才起算一小时，13:10 可因保留期到期删除。等到暂停完成再清理会留下提前过期的窗口。完成时已有状态写入，额外写一次 `shutdownTime` 没有收益。[生命周期表与慢暂停示例](../spec.md#新交付的生命周期) · [E2B 保留期更新协议](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/spec/openapi.yml#L6060-L6068)
- 新格式在 12:00 完成暂停，12:50 以相同的一小时再次 PUT，当前回收时间应从 13:00 变为 13:50。v16 已要求同次保存本轮续期起点。Controller 重启和详情读回都须能从 CR 得出 13:50，恢复后的下一轮须忽略旧起点。共享 CR 契约应说明起点如何随本轮失效，具体键名可在实现时选择。旧格式已暂停 PUT 仍需替换实际存放回收时间的 `shutdownTime`。两种格式的删除均使用 UID 和资源版本前置条件，避免成功续期后又按旧观察删除。[续期与并发仲裁](../spec.md#分层与删除仲裁) · [续期验收](../spec.md#验收边界)
- 新格式成功恢复时结束本轮暂停计时。新运行窗口到期删除才设置运行 `shutdownTime`，到期暂停使用 `pauseTime`。旧格式保留已确认的唤醒与双期限仲裁。对 `Succeeded`、`Failed`，只执行 CR 上显式的绝对删除时间，缺省时保留，符合用户已接受的取舍。[终态清理决定](../decision.md#v16-终态清理决定) · [唤醒后的运行时长](../spec.md#唤醒后的运行时长单独验收)

2026-12-01，Codex 主审及独立专项评审者 `deadline`、`boundary` 均未参与任何版本的设计编写。主审核对完整 v16、需求与决定、固定版本 E2B 协议及 Agents `f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358` 的架构规范和设计提案。输入项目提交为 `ead3d9a135dc615a4ad33176cd7389d305135a22`，v16 设计 SHA-256 为 `b87d656f961a7ee42f856bbcc8535ae609b11f0c7870f02ae99b7f2eff4534a9`。本轮依用户要求仅审查设计，实际 Go 包导入、源码行为和测试结果均未经核验。[原始需求](../requirement.md) · [v16 批准记录](../decision.md#完整设计批准)

# 工作项 8 设计 v18 独立复审

**2026-12-02，独立复审通过。** v16 的两项阻塞均已解决。已批准的 v18 可以进入实现，未发现需要用户重新决定的契约问题。[需求](../requirement.md) · [v18 设计](../spec.md) · [批准记录](../decision.md#完整设计批准)

## v16 两项发现的复核

- **暂停时撤销哪个截止。** 有效的 `resume-runtime` 给出了新交付的运行期限语义。手动、运行到期或空闲探针成功提交暂停时，同次撤销本轮运行截止。只有暂停保留注解的 CR 仍保留独立的绝对删除时间。这样，原定 12:05 结束运行的新版沙箱若已在 12:02 成功发起暂停，12:10 才完成，保留一小时的回收时间是 13:10。Controller 单凭 CR 就能判断。Stop 与 Checkpoint 最终共用 Pod 已消失才写 `Paused=True` 的路径，重复调谐保持原转换时间。[v18 生命周期](../spec.md#新交付的生命周期) · [暂停完成源码](https://github.com/openkruise/agents/blob/f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358/pkg/controller/sandbox/core/util.go#L98-L116)
- **没有旧保留键的存量对象。** 旧沙箱原定 12:00 暂停、13:00 删除。无键时，12:00 自动暂停保留 13:00 的删除期限，13:01 才首次调谐则直接删除。有键且两个期限都已到时，旧 Controller 先暂停一次并延长截止。v18 区分了到点顺序和旧键是否存在，普通调谐也无需为存量对象补键。[存量与升级](../spec.md#存量与升级) · [旧版自动暂停与删除](https://github.com/openkruise/agents/blob/f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358/pkg/controller/sandbox/sandbox_controller.go#L1213-L1274)

## 续期、读回与实现验收

- **本轮续期。** 12:00 完成暂停、12:50 再 PUT 一小时，重启后 Controller、详情和列表都能从 CR 得出 13:50。删除携带 UID 和资源版本，续期先写入时，旧删除会冲突并重新判断。解除暂停的写入同时清除本轮续期起点，下一次完成暂停重新计时。升级临时唤醒可让 `spec.paused` 一直为真，实现应以本轮完成状态辨认续期起点。终态继续只执行显式的 `shutdownTime`。唤醒后新运行窗口的长度按已批准决定单独验收。[删除仲裁](../spec.md#分层与删除仲裁) · [升级临时唤醒](https://github.com/openkruise/agents/blob/f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358/pkg/controller/sandbox/core/upgrade_control.go#L147-L169)
- **SDK 与时间精度。** 详情和列表的 HTTP 响应均要包含两个可空字段。指定 SDK 的公开详情对象可读保留时长和到期时间，公开列表对象可读到期时间。旧扩展的 `1h500ms` 在两个 HTTP 响应中均读回 `3601` 秒。新格式从 12:00:00 的完成条件起算，实际截止为 13:00:00.500。旧格式读取 CR 已保存的 `shutdownTime`，基线写入该字段时截到整秒。验收采用设计固定的 E2B 提交 `4811446c`。该快照包内标号为 2.66.0，PyPI、npm 正式发布的 2.66.0 缺少这组接口，两个 SDK 的 2.67.0 正式版已包含该功能。[上游需求](https://github.com/openkruise/agents/issues/1299) · [Python 对象映射](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/packages/python-sdk/e2b/sandbox/sandbox_api.py#L1445-L1476) · [JS 列表映射](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/packages/js-sdk/src/sandbox/sandboxApi.ts#L2431-L2449) · [旧截止精度](https://github.com/openkruise/agents/blob/f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358/pkg/utils/timeout/timeout.go#L68-L78) · [Python 发布记录](https://github.com/e2b-dev/E2B/releases/tag/%40e2b/python-sdk%402.67.0) · [JS 发布记录](https://github.com/e2b-dev/E2B/releases/tag/e2b%402.67.0)
- **交付失败时的调试留存。** 认领或克隆已经写入 CR 后，初始化或挂载仍可能失败。例如 12:01 探针发起暂停，12:02 挂载失败并指定保留失败现场 24 小时，12:03 暂停完成。该对象应保留至次日 12:02。若误套用成功交付的一小时暂停策略，当天 13:03 就会删除。失败清理已将 `reserved-failed-sandbox=true` 与调试截止同次写入，E2B 查询也以此识别失败对象。实现可在现有失败处理路径区分两种保留用途，无需修改已批准的交付范围。这个顺序应在实现验收中验证。[认领写入与后处理顺序](https://github.com/openkruise/agents/blob/f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358/pkg/lifecycle/claim/engine.go#L317-L356) · [失败留存写入](https://github.com/openkruise/agents/blob/f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358/pkg/lifecycle/claim/engine.go#L547-L582) · [E2B 查询范围](https://github.com/openkruise/agents/blob/f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358/pkg/servers/e2b/sandbox.go#L76-L88)

## 输入与验证

独立主审为本次 Codex 会话。专项评审者 `sdk_contract` 核对协议和两端 SDK，`pause_cycle` 核对 Controller 生命周期及失败留存。三者均未参与任何版本的设计编写。用户批准的是项目提交 `b682543` 中的完整 v18。送审提交为 `02785010d6f58b6f9c44efa0a7afd2d2a0fbad6a`，两者的设计正文仅首段批准状态有变。送审设计 SHA-256 为 `754c0b8affb05fecb751eec6dae10117dd1f04704a0889f497afba147e67139f`，需求 SHA-256 为 `536ea88e995a2e407d25c86a4cce3ee81e3589567272bc484c7e8b7450746ad1`。Agents 源码基线为 `f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358`。

主审在该基线的独立源码副本上运行了 Controller 的 `HandleShutdownTimeout`、`HandlePauseTimeout`、`CompletedSandboxShutdownTime` 和 sandboxcr 的 `TestCloneSandbox_CleansFailedCreatedSandbox`，四组现有用例均通过。上述跨组件时序按源码与设计推演。本次没有执行 v18 实现测试、SDK 联调或集群 E2E。源码工作树现有实现对应 v11。
