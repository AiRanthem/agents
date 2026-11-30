# 工作项 7 设计 v3 独立评审

**需要修改设计。** 403 的重试预算、终态保留和按时自动休眠均可保留。进入实现前，需要明确两种结果：后端可能接受创建但本地没有 ID 时如何结束，以及同步快照请求结束后失败诊断还能在哪里读取。

## 1. 高 · 无后端 ID 且无法再创建时，结果与清理没有约定

首次创建收到 403。第二次创建发出后控制器失去响应，恢复时 30 秒已过，或者原 Pod 已删除。此时本地都可能只看到 Pending 和空 ID，远端则可能已生成快照，也可能从未收到第二次请求。成功返回 ID 后、写入状态前进程退出，也会出现这个缺口。[设计中的停止和接续条件](../spec.md#acs-拒绝创建时如何重试)

已核对的创建接口支持用 Checkpoint UID 标识同一请求，但查询接口无法按该标识找回结果。按实例列出的快照也没有可用于匹配该标识的字段。同一实例可以同时有用户快照和休眠快照，取最新一条可能认错。重新调用 Create 在原请求未到达时仍可能首次创建，违反期限或源 Pod 的停止条件。此时如果对象进入删除，现有 ACS 路径在 ID 为空时会放行删除，本地关联线索可能先于远端快照消失。

**复审条件。** 给出并验证能按原请求身份只读确认结果的途径，或者约定确实无法确认时调用方能看到的状态、何时停止调谐、删除时如何处理可能遗留的快照。验收应覆盖“后端已接受”和“请求未到达”两种外观相同的情况，均不得创建新快照或认领其他快照。

## 2. 中 · 同步请求失败后，诊断能读多久与 manager 的清理行为有冲突

设计要求 Event 过期或控制器重启后仍可从 Checkpoint 读取原因。社区 manager 在同步请求观察到 Failed 时，能把当时的状态消息传给调用方。但只要创建后的等待返回错误，它就会在返回前申请删除 Checkpoint。超时或取消时也会提交删除。关联模板由该 Checkpoint 所有。清理成功后，即使对象设置了很长的 TTL，也没有对象可供稍后查询。若等待先超时，调用方当时只能收到等待结果。[诊断约定](../spec.md#后端的答复写在哪里) · [失败后的清理入口](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/sandbox-manager/infra/sandboxcr/clone.go#L670) · [取消和超时后的删除](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/sandbox-manager/infra/sandboxcr/clone.go#L757) · [已有清理测试](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/sandbox-manager/infra/sandboxcr/clone_test.go#L2884)

**复审条件。** 分别约定“API 已观察到终态”和“等待先超时或取消”时调用方收到什么、事后能查什么。若沿用现有清理，应写清对象诊断的可读期限；若要求删除后仍可查询，需要明确诊断的载体和保留期限，以及 Checkpoint、关联模板和远端快照各自的清理边界。

## 已核实的其他行为

- **终态和升级。** 旧控制器在 common control 处理终态时返回普通错误。候选应用标签 `agent-sandbox-controller-v0.6.7-release.4` 虽能停止该错误，但它的现有用例明确要求把进入 common control 的 Succeeded filesystem 对象改为 Failed 并设置新的完成时间。工作项所列候选组件 `v0.6.8-release.1` 的镜像记录对应的源码也有此行为。社区快照列表过滤掉非 Succeeded 对象。v3 要求保留原结果并选择修订镜像，有直接依据。目标集群能否采用临时缓解版本，仍取决于实际镜像、存量控制模式、内容类型及恢复引用。[版本依据](../context.md#版本对应关系) · [列表过滤](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/sandbox-manager/infra/sandboxcr/infra.go#L465)
- **TTL 和删除。** 模式注解优先。没有注解且原 Pod 已消失时会走 common control。ACS 以原完成时间计算 TTL，在 TTL 到期时申请删除，有后端 ID 时通过 finalizer 清理。common control 对没有收尾工作的终态可以结束本轮。验收时应分别观察旧终态停止无效重试、新快照继续推进、ACS 对象按原完成时间回收。现有材料不足以指定应人工删除的现场对象。[终态保留与回收约定](../spec.md#已有快照的处理)
- **403 和源身份。** 创建路径可以从 SDK 错误取得结构化 HTTP 状态，支持仅凭已核实的 403 进入短重试。将首次拒绝、最初的 Pod UID、实例、创建参数和重试进度持久化，可以跨重启遵守 30 秒窗口、5 秒间隔及最多再试 5 次的约定。同名新 Pod 不应承接原创建。已有后端 ID 时可直接追踪；只有在确认自动休眠释放了同一个 Pod 时，失败消息才能归因于休眠。[用户决定](../decision.md) · [可观察结果](../spec.md#自动休眠与快照各自的结果)
- **调用方和休眠。** manager 的等待逻辑读取 Checkpoint 的失败消息，快照 API 将错误文本返回。休眠控制器按 Sandbox 所有权及内容类型选择自己依赖的 Checkpoint，可把其失败原因写入 Sandbox condition。两条路径可分别报告结果，独立用户快照无需推迟休眠。[快照等待](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/cache/tasks.go#L133) · [快照 API](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/servers/e2b/snapshot.go#L77) · [休眠失败消息](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandbox/core/checkpoint.go#L166) · [所有权筛选](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandbox/core/checkpoint.go#L429)

## 评审范围

2026-11-30，Codex 本次独立评审会话主审，未参与 v1 至 v3 设计或修订。`acs` 专项复核创建身份与未知结果，`lifecycle` 专项取证终态、TTL 和删除。主审核对关键路径并作出上述结论。输入为项目提交 `76162455e0a87381e277dd5303d62d0d67b0cdde` 的[需求](../requirement.md)、[设计 v3](../spec.md)、[决定](../decision.md)和[现场排查记录](../context.md)。用户确认的是 `c4fcdf2` 的完整设计，后续提交只更新设计末尾的审批和阶段说明。

本次为源码、SDK 接口、组件镜像记录和既有测试断言的静态核验。社区基线为 `02fe6e264c941e9138a74d1262dc7c3d1398cfb1`。未执行测试或现场升级、存量盘点、ACS 调用及端到端验证。社区基线含 API 与 manager，组件控制器的源码交付路径仍需在建立开发分支前落实。实质修订后复审上述两项及其影响范围。
