# 工作项 8 · v25 独立实现审查

## 2026-12-04 最终受影响路径复核

**三项受影响路径定向通过（Pass）。** 独立主审 `v25_fifth` 及 `quality`、`gateway`、`transitions` 三个只读专项复核了基线 `c75ce7dfc2a50ac56198213d93bf5acdcfff34de` 上的最终工作树。81 个文件的内容指纹为 `95357401141da83e0a2df08c230bb483d812049903a8cdcffb9ed7594effae92`。

| 复核路径 | 结果 |
| --- | --- |
| 运行中 Gateway 续期 | 本机真实 HTTP/2 重发和延迟建连覆盖了最后一次发送的资格。已过运行或独立删除截止时停止写入。合格重发仍使用原流量时刻及同一资源版本。 |
| Gateway 唤醒已暂停沙箱 | Kubernetes 第一次写入遭 429 拒绝后，最终成功写入重新计算运行首窗。原保留期限已过会拒绝恢复。旧布局、显式请求、零暂停时长和无期限策略均按约定处理。 |
| 有运行证据时取消升级 | Controller 根据 Pod、当前或历史业务容器、Sandbox 的已持久化记录判断上次暂停是否结束。容器报告 Running 时可省略开始时刻，以 0 成功退出时可省略原因和开始时刻。已有恢复记录而 Pod 消失时不再创建额外 Pod。再次暂停以本轮真正完成的时间起算。 |

Pod 已完全消失且 Sandbox 未留下任何本次运行证据时，现有信息无法判断是否曾唤醒。当前实现保留原暂停截止，该取舍待用户决定。最终快照的独立结论限于上述三条路径；最近一次完整 v25 审查对应 `3869a253`。整包、竞态、固定 SDK 和对照实验见[最终源码验证记录](../context.md#2026-12-04-v25-定向复核后的补正)。真实集群与人工验收待完成。

## 2026-12-04 受影响路径第一次复核

**定向结论为 Changes required。** 审查对象为基线 `c75ce7df` 上的 80 文件快照 `4cb2e9a844c52f7f222c151390db35a859091c8ee9a41f4f72f5eeab59bbc928`。主审 `v25_fifth` 与 `quality`、`gateway`、`transitions` 三个只读专项核对了 Manager、Gateway、Controller 的实际写入、期限与升级取消。第四轮完整复审的两个具体复现路径已修复，邻近路径仍有三项高优先级问题。

1. Gateway 运行中流量续期的 REST 客户端关闭了 client-go 自动重试。底层 HTTP/2 在流被拒绝时仍可重新取得请求体。如果第一次检查通过，重发时才跨过期限，而 CR 的版本仍相同，旧流量仍可能续期。需要在真正发送时重检资格，继续以原流量时刻计算候选截止。
2. 流量唤醒会在重发时检查原删除期限，但仍沿用第一次计算的运行截止。若第一次被 429 拒绝，10 秒后才发送成功，300 秒首窗实际只剩 290 秒。自动唤醒使用最终发包前的检查时刻，需要与显式请求的计时起点分别核对。[自动唤醒决定](../decision.md)
3. 取消升级时，已有运行证据的临时 Pod 若已是终态，控制器仍可能等它重新进入 Running。多容器 Pod 在 Pending 时已有业务容器运行，也可能被当作从未唤醒。反过来，Sandbox 已写入 Resumed=True、Pod 随后消失时，取消操作仍可能再创建 Pod。复核要求取消路径利用现有 Pod 和 Sandbox 状态区分这些情况。

定向正向和负对照测试、26 个 Go 包、Controller 命令编译及四组固定 SDK 本机回放均经核实。三项发现源于生产代码、测试断言与 HTTP 客户端重试语义。[该轮修复与证据](../context.md#2026-12-04-v25-续修及受影响路径复核)

## 2026-12-04 第四轮修复后的完整复审

**结论为 Changes required。** 本轮确认上轮提出的保留期 PUT 跨期重发、旧升级任务误清新任务的归属和唤醒标志、恢复 Pod 长期 Pending 时不能按期暂停三项已修复。对照基线 `c75ce7dfc2a50ac56198213d93bf5acdcfff34de`，75 个变更文件的指纹为 `3869a2535018aba4a7f4cf309254fc3440e65717ff31a5e9910ae2e229178974`。完整 v25 尚有两项高优先级发现。

1. **高 · 其他生命周期写入也会跨截止重发。** 保留期 PUT 已在每次发送时检查资格。显式恢复、connect 或 Gateway 流量唤醒则可能首次在截止前遭 Kubernetes 限流，退避结束时仍以先前的检查结果恢复沙箱并清除有效删除期限。手动暂停、运行中调期和 Controller 定时唤醒也在进入客户端前固定了判断；定时唤醒若仍有资格，应从最终成功写入前最后检查与计划任务时刻中的较晚者算起。需保留旧布局行为和请求相对期限的原始起点。主审沿生产代码和 client-go 的自动重试确认。依据见该快照的 `pkg/sandbox-manager/infra/sandboxcr/sandbox.go:493`、`pkg/lifecycle/claim/sandbox.go:280`、`pkg/controller/sandbox/auto_pause.go:614`。[合同中的临写条件](../spec.md#分层与删除仲裁)
2. **高 · 升级临时 Pod 已 Ready，取消任务后旧暂停截止仍会生效。** 临时 Pod 已实际运行，Sandbox 的 status 连续写入失败。若随后取消升级，仍持久化的旧 Paused 条件和旧显式截止会再次参与删除。现有 `TestSandboxReconciler_UpgradePauseRetention` 在这个场景反而断言继续使用旧截止。需要分别保护还没真正唤醒便取消的原暂停，与已经运行后取消、再暂停的新周期。依据见该快照的 `pkg/controller/sandbox/sandbox_controller_test.go:2859`、`pkg/controller/sandbox/sandbox_controller.go:468`。[升级临时唤醒的期限合同](../spec.md#分层与删除仲裁)

独立主审 `v25_fifth` 完整检查 v25 合同、生产调用链、代码质量和测试断言，并由 `e2b`、`transitions`、`gateway`、`quality` 四个只读专项核查。对该快照运行的 25 个 Go 包、三组定向竞态及固定 SDK 四组本机 HTTP 回放通过。真实集群和 Envoy 长连接仍待验收。用户随后授权继续修复新发现，并复核受影响路径。[本轮修复及验证](../context.md#2026-12-04-v25-第四轮修复)

## 2026-12-04 第三轮修复后的完整复审

**结论为 Changes required。** 同名替换对象得到保护，认领与克隆在最终发出写入时计算首次运行截止。独立主审核对完整 v25 后确认还有三项高优先级问题。对比基线与源码 HEAD 均为 `c75ce7dfc2a50ac56198213d93bf5acdcfff34de`，72 个变更文件的最终内容指纹为 `8eb9a37342cf916a402e3c863121f27431bc135cf260c3ead66f8c27fd426fbb`。以下源码位置相对于 `worktrees/issue-1299-paused-retention-v18`。

1. **高 · 已过期的暂停沙箱仍可被续期。** 标准 PUT 首次通过资格检查后，Kubernetes 可以明确拒绝 PATCH 并要求稍后重试。client-go 重发时没有再次检查时间，如果对象版本仍相同，已过截止的请求也会成功。临时测试通过生产 `Sandbox.UpdatePausedRetention` 和真实 REST 客户端调用本机 HTTP 服务。第一次 PATCH 在截止前 1.195 秒收到 429，第二次携带完全相同的请求体，在过期后 807 毫秒成功，又取得近两小时保留期。需要确保每次重新发出的写入都符合当时的到期条件，继续以原请求到达时间计算截止。现有 409 写冲突回归走的是另一条重试路径。依据见 `pkg/sandbox-manager/infra/sandboxcr/lifecycle.go:172`、`pkg/lifecycle/claim/sandbox.go:280`。本机复现输出为 `/private/tmp/wi8-r4-retention-replay.log`。
2. **高 · 旧升级任务的清理可能触发对新任务目标的误删。** 配置两个 SandboxUpdateOps worker 时，已完成的 A 与待执行的 B 可以同时通过命名空间的 Updating 检查。A 的删除清理先按标签读到仍归 A 的暂停沙箱，随后 B 在截止前接管并写入自己的归属和唤醒标志。A 按名称清理时仍会抹掉 B 的标志。若此时旧暂停截止已过且状态仍为 Paused，Controller 可以删除 B 正在唤醒的沙箱。清理代码在基线中已存在，本次新增的期限仲裁依赖该标志，产生了误删后果。清理写入应核对仍归原任务所有。现有测试覆盖取消任务自身，缺少接管顺序。依据见 `pkg/controller/sandboxupdateops/sandboxupdateops_controller.go:116`、同文件第 395 与 614 行、`pkg/lifecycle/policy/policy.go:184`。
3. **高 · 恢复 Pod 长期 Pending 时，到期暂停不会发起。** 新格式沙箱恢复时已写入本轮 `pauseTime`。Controller 遇到 Resuming 会跳过该定时器，如果 Pod 始终无法启动，运行窗口用完仍不会发起暂停。已有用例主动把 Pod 推进到 Running 后才检查暂停。需要同时覆盖 Pod 始终 Pending 时的到期动作，以及上一轮 `Paused=True` 无法提前完成新一轮暂停。依据见 `pkg/controller/sandbox/sandbox_controller.go:1222`、`pkg/controller/sandbox/sandbox_controller_test.go:3021` 及[唤醒后的运行窗口](../spec.md#唤醒后的运行时长单独验收)。

协调审查者 `v25_fourth` 在查看并发名额时接触到旧结论，把主审交给干净上下文的 `v25_fourth/independent`。该主审亲自核查交付、协议与鉴权、Manager、Controller、升级、Gateway、代码质量和测试断言，另由 `controller`、`creation`、`gateway`、`manager` 四个只读专项分别核查。第一项有独立 HTTP 实证，后两项由生产调用链和现有测试断言确认。完整源码差异另含既有的根 `AGENTS.md` Secret 热更新约束缩写，早于本轮两项修复，项目中未查到单独授权。

24 个相关 Go 包、两组定向竞态及固定 Python、JavaScript SDK 经两种路由的四组 HTTP 回放通过。实际集群、Envoy 长连接和人工验收待完成。[本轮修复及验证记录](../context.md#2026-12-04-v25-第三轮修复)

## 2026-12-04 第二轮修复后的完整复审

**结论为 Changes required。** 上一轮提出的延迟恢复后提前删除、普通调期后 Gateway 漏续期、v2 创建字段被大小写变体覆盖三项已修复。本轮检查的是基线 `c75ce7dfc2a50ac56198213d93bf5acdcfff34de` 及其上的完整未提交工作树，68 个变更文件的最终内容指纹为 `fc5f90e45bfa42ab52062a5079ca949521d53f645001eef634d906d718de7965`。源码位置相对于 `worktrees/issue-1299-paused-retention-v18`。

1. **高 · 失败交付的清理可能误删同名新沙箱。** 使用显式名字的克隆已写入 CR，仍在等待就绪或初始化。旧对象被删除，同名克隆以新 UID 交付后，第一次调用才进入失败清理。若配置保留失败对象，新增的 UID 核验会拒绝给替换对象打保留标记，返回 NotFound；清理器把这个错误当作保留失败，转入没有 UID 前置条件的 DELETE，实际可删除新沙箱。需要核验失败保留回退的删除对象身份，并覆盖保留失败后同名重建的路径。依据见 `pkg/lifecycle/claim/engine.go:539`、`engine.go:551`、`pkg/lifecycle/claim/sandbox.go:314`、`sandbox.go:325`。
2. **高 · 底层重发认领或克隆写入时会沿用过早的截止。** 运行期限在调用 controller-runtime 的 Create/Update 之前确定；client-go 序列化后才执行客户端限流，并可在收到带 Retry-After 的 429 时重发同一个请求体。成功的 HTTP 写入仍携带第一次尝试算出的截止，等待重发的时间已经从新沙箱的运行窗口扣除。需要覆盖实际客户端的限流及 HTTP 重试边界，确保首次运行窗口从最终成功尝试发出前起算，且保留现有写入原子性及错误处理。依据见 `pkg/lifecycle/claim/engine.go:1182`、`pkg/sandbox-manager/infra/sandboxcr/clone.go:438`、client-go v0.37.2 的 `rest/request.go` 和 [v25 交付起点](../spec.md#新交付的生命周期)。

独立主审 `v25_third` 在干净上下文中评估完整变更，并分派 `lifecycle`、`gateway`、`apiquality` 三个只读专项，分别核对 CR 与交付、Gateway、协议和代码质量。两项发现均经主审对照生产路径、比较基线和相关测试核实。现有用例主要在 fake client 边界模拟调度和写入，未覆盖旧清理实际删除同名替换对象，也未覆盖应用在 client-go 内部重发时的最终截止。主审核查了固定依赖的请求体序列化、限流与重试顺序，并运行 client-go 的 Retry-After 测试。项目当前快照通过 24 个 Go 包、相关定向竞态测试及两种 SDK、两种路由的四组 HTTP 回放。真实集群和 Envoy 长连接仍待验收。[修复及测试记录](../context.md#2026-12-04-v25-第二轮修复)

## 2026-12-04 修复后复审

**结论为 Changes required。** 上一轮的六项修复已落实并通过本地回归。独立主审对完整 v25 变更复审，另确认两项高严重度问题和一项中等问题。源码 HEAD 和比较基线为 `c75ce7dfc2a50ac56198213d93bf5acdcfff34de`，66 个变更路径的最终内容指纹为 `805746a457164fbddceb25dd2621b44e50d50c0478971ace3ac8433ee92d4e6a`。以下位置相对源码工作树 `worktrees/issue-1299-paused-retention-v18`。

1. **高 · 已提交恢复的沙箱可能按上一轮暂停时间提前删除。** 例如 12:00 暂停完成，12:50 续期到 13:50，12:58 成功提交恢复意图和新的 13:03 定时暂停。若 Controller 到 13:03 才处理，CR 的 status 仍可能是 12:00 的 Paused=True。Controller 先检查定时器，将 spec.paused 再次写为 true。下一次调谐把旧 condition 当作新一轮完成时间，根据一小时策略算出 13:00 的截止，随即删除沙箱。回归需覆盖 Controller 尚未记录恢复便已到新暂停时间的顺序，确保旧 condition 无法授权新周期删除。依据见 `pkg/controller/sandbox/sandbox_controller.go:395`、`pkg/controller/sandbox/auto_pause.go:668`、`pkg/lifecycle/policy/policy.go:196`。
2. **高 · Gateway 可能漏掉缩短运行期限后的唯一一次合格流量。** set-timeout 缩短运行截止会推进 generation。Gateway 已观察到新截止，但 Controller 还未更新 observedGeneration 时，稳定 Running 且没有升级、暂停或删除意图的沙箱也会被一律跳过。如果此时只有一条 SSE 数据，沙箱会错过续期。需要区分普通期限变化与真实升级意图，分别验证两个场景。依据见 `pkg/sandbox-gateway/renewal/renewal.go:229`、`pkg/sandbox-gateway/renewal/renewal_test.go:100`。
3. **中 · v2 创建仍可能由大小写变体覆盖标准字段。** 创建请求使用结构体解码。有效 `pausedRetentionSeconds` 后出现大写变体且值为 null 时，可把一小时改成默认百年，也可让低于下限的合法字段绕过分配前校验。需要在原生和 Kruise v2 创建路由验证合法字段始终生效，以及真实字段越界仍返回 400。依据见 `pkg/servers/e2b/create.go:336`。本次已修正的 PUT 使用精确键名。

独立复审使用 `multi-agent`。协调审查者 `final_review` 读取项目汇总时见到历史审查状态，随后将全量评估交给干净上下文的 `final_review/lead`。该主审亲自审查完整变更，并分派 `cr`、`quality`、`traffic` 三项只读核查，覆盖 CR 生命周期、协议与实现质量、Gateway 资格与流量。以上三项均经静态生产路径和测试断言确认。当前快照的 24 个 Go 包、定向竞态及四组固定 SDK 回放通过。真实 Envoy/Kubernetes 长连接仍待验证。[本轮修复与验证记录](../context.md#2026-12-04-v25-实现审查修复)

## 2026-12-04 首轮审查

2026-12-04，结论为 **Changes required（需要修改）**。审查对象是 [v25 设计](../spec.md)及[原始需求](../requirement.md)对应的完整本地实现。源码基线和 HEAD 均为 `c75ce7dfc2a50ac56198213d93bf5acdcfff34de`。源码分支为 `feat/e2b-paused-retention-261202`，工作树为 `worktrees/issue-1299-paused-retention-v18`。65 个变更路径含已暂存、未暂存及未跟踪文件，按工作项清单计算的 SHA-256 为 `02a720de75639026f3d5f2a6b2fe6d5f94777e5acecd2d20a39c50cf9be0d267`。下文源码路径和行号均相对此工作树。

## 需要修改的问题

1. **高 · 升级取消后，已续期的暂停沙箱可能提前回收。** 假设 12:00 暂停完成，保留一小时，12:50 成功 PUT 后截止为 13:50。13:00 前发起升级，`pkg/controller/sandboxupdateops/patch.go:269` 在写入唤醒意图时清除显式截止。如果在 Controller 实际解除本轮暂停前删除升级任务，清理逻辑只移除触发标记和任务标签。原暂停完成时间仍为 12:00，`policy.PauseDeadline` 回退到 13:00；Controller 此时可以提前删除。修复应在这一轮暂停真正结束前保住已接受的截止。回归需要经过真实的任务取消处理，保留原条件时间。现有用例直接构造了下一次暂停完成。依据见 `pkg/controller/sandboxupdateops/sandboxupdateops_controller.go:608`、`pkg/lifecycle/policy/policy.go:192`、`pkg/controller/sandboxupdateops/patch_test.go:438`。
2. **高 · 旧的手动暂停请求可能暂停新一轮运行。** Manager 取得运行中的沙箱后，如果另一 Manager 先完成一次暂停和恢复，原请求在 Infra 首次重读时只核对交付身份。同一交付的新 Pod 可以通过这项检查，后续又以新快照为比较起点，最终暂停新 Pod 并撤销新运行期限。应从原始观察贯穿首次重读和冲突重试，拒绝已经换轮的写入。现有测试覆盖首次写冲突后策略变化，还需覆盖首次重读时运行轮次已经改变。依据见 `pkg/sandbox-manager/infra/sandboxcr/sandbox.go:327`、`sandbox.go:352`、`sandbox.go:373`。
3. **中 · 进入暂停会丢失独立删除时间。** 普通 E2B 创建只写一条运行期限。对同时有两条期限且到期动作是暂停的交付，`pauseTime` 是本轮运行截止，独立的 `shutdownTime` 仍应参与删除仲裁。手动、运行超时和空闲探针暂停都经 `pkg/lifecycle/policy/policy.go:123` 清空两个字段。应只撤销属于本轮运行的定时器。现有定时唤醒测试要求保留独立截止，定时暂停测试却要求清空它。可在同一场景继续暂停并验证原截止仍能触发删除。依据见 `pkg/controller/sandbox/auto_pause_test.go:2249`、`pkg/controller/sandbox/sandbox_controller_test.go:2907`。
4. **中 · 已提交运行中升级时，保留期 PUT 仍可能返回 204。** 升级任务已经更新模板、Controller 还没写回新状态的窗口内，当前 CR 可以同时带新 spec 和旧的 Running、Ready=True。`pkg/sandbox-manager/infra/sandboxcr/lifecycle.go:101` 只识别暂停沙箱专用的升级触发标记和当前 phase/condition。如果请求开始时看到的就是这个版本，两次读取的 generation 相同，PUT 便可成功。应对确有升级意图的过渡对象返回 409，并验证保留策略不变。依据见 `pkg/controller/sandboxupdateops/patch.go:275` 和 `pkg/controller/sandbox/sandbox_controller.go:934`。
5. **中 · PUT 接受字段名大小写错误的请求，并可能清除保留期。** 接口要求 JSON 对象含精确字段 `pausedRetentionSeconds`。`pkg/servers/e2b/paused_retention.go:53` 使用 Go 结构体解码，大小写变体同样匹配。仅提供大写变体且值为 null 时，已获授权的请求可移除保留期并得到 204。应验证缺少协议字段时返回 400，并覆盖合法字段与大小写变体同时出现时合法值的处理。
6. **中 · Gateway 在转发回调中重复解析同一长小数阈值。** 每次准入和双向非空数据都同步校验小数、转换成任意精度有理数并比较。一个合法的长小数阈值可以在整条连接上重复产生这项工作。即使尚未达到续期条件，这条路径也会执行，此时写入限流不会消耗令牌。应保留严格比较的精度，同时让相同策略的后续回调复用计算结果。现有测试验证数值边界，未测相同策略的重复转换成本。本轮未量化转发延迟。依据见 `pkg/sandbox-gateway/renewal/renewal.go:152`、`pkg/lifecycle/policy/traffic_renewal.go:69`。

同一暂停轮次的两个 PUT 都在途时，先到请求可能在冲突重试后最后提交。其计算起点仍是首次到达时间，时长相同时，最终截止可能早于另一个请求已经写入的截止。v25 已明确删除、恢复和续期之间的裁决，对两个同时在途的 PUT 谁优先仍留有解释空间。本项单独记录，未计入六项缺陷。依据见 `pkg/sandbox-manager/infra/sandboxcr/lifecycle.go:156`、`pkg/sandbox-manager/infra/sandboxcr/pause_resume_test.go:768`。

## 审查范围和独立性

Codex 独立主审 `lead` 及三个专项审查者均使用 GPT-6.2 Astra / high，从干净上下文读取当前需求、设计和源码，未参与本次实现或修复。主审完整审查功能、分层、权限、数据安全、并发、实现质量与测试断言。`api` 另查 E2B 与 SDK、新旧交付、Infra 写入和实现质量；`controller` 另查回收、升级及自动暂停恢复；`gateway` 另查准入、身份、长连接、写入并发和转发成本。协调者核对发现并统一运行测试。六项发现均经源码与测试断言追踪，未逐项在集群复现。

## 本轮验证

- 对当前源码运行 `go test -count=1`，24 个包通过。范围包括 claim、policy、E2B 及子包、Manager、sandboxcr、sandboxroute、Gateway 及子包、Sandbox Controller 及 core、SandboxUpdateOps、utils 与 timeout。本机原始输出为 `/private/tmp/oka-wi8-v25-review-20261204-go.log`。
- Gateway renewal、filter、wake、Sandbox Controller 和 sandboxcr 的定向用例经 `-race -count=3` 通过。wake 在首次筛选中未命中，随后单跑 `TestWake` 与 `TestWakeRejectsReplacementAfterPassingInformerUIDCheck`。本机输出为 `/private/tmp/oka-wi8-v25-review-20261204-race.log` 和 `/private/tmp/oka-wi8-v25-review-20261204-wake-race.log`。
- 以 Go overlay 运行 `TestPinnedSDKPausedRetentionAgainstHTTP`，E2B `4811446c` 的 Python 与 JavaScript SDK 2.66.0 各走原生及 Kruise 路由，四组通过。48 次针对老交付的 PUT 返回 409，完整 CR 及 resourceVersion 保持一致。该回放走本机 HTTP 与 Kubernetes fake client。本机输出为 `/private/tmp/oka-wi8-v25-review-20261204-sdk.log`。
- 变更 Go 文件的 `gofmt -l` 及 `git diff --check HEAD` 均通过。真实 Envoy 的 SSE、WebSocket 双向数据、空闲连接、本地与应用 503，以及真实集群竞争和混合版本仍待验收。
