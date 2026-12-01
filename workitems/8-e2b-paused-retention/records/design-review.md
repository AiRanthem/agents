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
