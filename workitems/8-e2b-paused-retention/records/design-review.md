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
