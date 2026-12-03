# E2B 暂停保留期

## 摘要

工作项 8，v22 设计。新版 Manager 认领或克隆交付的 Sandbox 支持 E2B 标准暂停保留期。老 Manager 已交付的 Sandbox 在剩余生命周期内沿用原有 SDK 调用、Kruise 扩展和自动生命周期。本项交付 Manager、Controller 和 Gateway 对这两类对象的运行时支持。[原始需求](requirement.md) · [Issue #1299](https://github.com/openkruise/agents/issues/1299)

## 背景

老 Manager 用 `pauseTime`、`shutdownTime` 等字段表达当前运行或暂停的期限。旧 SDK 的 connect、暂停、恢复和调整超时已经能据此工作。一次暂停可能覆盖创建时的期限，无法据此可靠还原最初的运行策略。新版 Manager 从交付时起保存策略，标准 PUT 据此设置、替换或移除保留期。原生 Sandbox 继续按 CR 契约调谐。

## 设计终态

### 新交付的生命周期

以下计时规则适用于新版 Manager 的新交付。老对象的既有行为见[存量与升级](#存量与升级)。

运行 `timeout` 只管本轮运行。暂停保留策略属于沙箱，每轮暂停都有自己的起算时间。手动暂停、运行超时触发暂停和空闲探针暂停遵守同一张表。[E2B 暂停与持久化](https://docs.e2b.dev/sandbox/persistence) · [保留期定义](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/spec/openapi.yml#L914-L924)

| 操作或状态转换 | 暂停保留期 | E2B 运行期限与 `shutdownTime` |
| --- | --- | --- |
| 创建（认领或克隆） | 显式设置用请求值。省略时取旧创建 metadata，再缺省取 `forever`。保存本次交付的有效策略。 | 本轮从最终成功的认领或克隆写入发出前起算，策略和期限在同一次写入提交。到期删除用 `shutdownTime`。到期暂停用 `pauseTime`，`shutdownTime` 为空。 |
| 运行中 PUT | 只更新下一轮暂停使用的策略，首次设置、替换和移除同理。 | 原有运行截止和到期动作继续生效，两条期限都无需写入。 |
| 成功发起暂停 | 兼容请求头显式覆盖时保存新值。省略覆盖时沿用对象当前策略，只有计时对象确实缺值才补 `forever`。 | 提交 `spec.paused=true` 时一并撤销本轮运行定时器，包括运行删除用的 `shutdownTime`。发起失败且沙箱继续运行时原截止有效。 |
| 暂停完成 | 以本轮 `Paused=True` 的 `lastTransitionTime` 加有效保留时长得到回收时间。 | 只需正常写 status。 |
| 已暂停 PUT | 将新策略和本轮绝对回收时刻同次写入。新时刻为 Infra 收到请求的时刻加新时长，相同值的新请求也重新起算。 | `shutdownTime` 为空；保留真实的暂停完成时间。 |
| 恢复 | 显式恢复、connect、流量或定时唤醒的胜出方在解除暂停的同一次写入中清除本轮回收时刻。保留策略供下一轮使用。 | 胜出方设置新运行窗口。到期删除用 `shutdownTime`，到期暂停用 `pauseTime`，无运行期限时均为空。 |

手动暂停由 sandboxcr 提交，运行超时和空闲探针暂停由 Controller 提交。谁成功写入暂停意图，谁就在同一次写入撤销本轮实际存在的运行截止。即使快照还在进行，Manager 检查过期和恢复资格时也能从 CR 读到该截止已撤销。[现有状态读取与资格检查](https://github.com/openkruise/agents/blob/f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358/pkg/utils/utils.go#L269-L275)

认领和克隆每次发出写入前重新取时。此前的排队、配额检查和失败尝试不占用最终交付的运行窗口。成功写入后等待就绪的时间计入运行窗口。

例如运行原定 12:05 超时，12:02 发起暂停的写入成功，12:10 快照及 Pod 清理完成。12:05 不能因旧运行超时删除沙箱。一小时保留期从 12:10 开始，13:10 允许回收。如果 12:02 仅提交了一个被拒绝的请求，沙箱仍在运行，原来的 12:05 继续有效。调用方超时未拿到响应时，以 CR 上实际提交的状态转换为准。暂停迟迟未完成时，运行超时和暂停保留期都不会替代暂停流程的故障处理。

`forever` 是项目的默认 100 年，E2B 读回未设置。显式 100 年仍是有限时长，读回秒数。Kruise `never-timeout` 禁用运行和暂停回收。旧入口可保存兼容配置，标准创建或 PUT 有限值返回 400，显式 null 可接受。显式操作及探针仍可驱动状态切换。[项目约定](../../AGENTS.md)

### 分层与删除仲裁

E2B 负责鉴权、归属、协议字段、兼容请求头及错误映射。Manager 编排用例，Infra 读写中立策略及观察。Controller 按 CR 契约独立调谐，Gateway 只在既有流量规则允许时唤醒。普通用户 metadata 不能覆盖以下服务端注解。认领和克隆以本次交付的值覆盖温池或源对象残留；沿用现有 CRD。

| Sandbox 注解（均在 `agents.kruise.io/` 下） | 含义 |
| --- | --- |
| `runtime-timeout-policy` | 本次交付的运行策略，值为 `none`、`kill:<duration>` 或 `pause:<duration>`，例如 `pause:5m0s`。时长为带单位的正整数秒 Go duration。只有显式 `none` 表示无生命周期计时。 |
| `reserve-paused-sandbox-duration` | 跨暂停周期复用的有效保留时长，取正 Go duration 或 `forever`。 |
| `pause-expires-at` | 本轮已完成暂停的可选绝对回收时刻。已暂停 PUT 以 RFC 3339 保存新截止并保留原始精度。省略时使用本轮暂停完成时刻加保留时长。 |

开始新交付、成功发起新一轮暂停或真正解除暂停时，同次清理上一轮的 `pause-expires-at`。为升级临时恢复运行时，即使 `spec.paused` 继续为 true，也必须让上一轮的显式截止失效。若升级后重新完成暂停，以新一轮完成时刻计时。独立有效的 CR 绝对删除期限仍按其自身语义执行。

Controller、Manager 的资格检查及 E2B 的截止观察使用一致的有效期限。计时对象须同时满足 `spec.paused=true`、`phase=Paused`、本轮 `Paused=True` 且有有效转换时间，才考虑本轮暂停截止。运行策略、保留值或本轮显式截止损坏时报告数据错误，禁止按推测的暂停期限删除或写入。缺少有效完成时间时也不根据暂停保留期回收。仍独立有效的绝对删除时间继续参与仲裁。两种删除条件取最早，到点含相等。调谐按最早有效事件重新入队，日志可区分触发删除的条件。

每次变更以同一交付、状态、暂停周期和对象版本为条件。跨 Manager 的短暂观察差异沿用现有 404 或 409 语义。请求相对期限使用 Infra 首次收到该请求的时刻，冲突重读时仍用同一起点，临写时以当前时间重新检查到期与资格。无显式覆盖的请求从将要写入的版本取得有效策略。删除带 UID 和 resourceVersion 前置条件。临写检查通过、提交途中跨期，同版本写入可以胜出；删除或恢复先成功，持有旧版本的续期不能覆盖结果。

### 标准接口与读回

- `POST /v2/sandboxes` 接受整数 `pausedRetentionSeconds`（3600 至 3153600000 秒）或显式 null。标准字段（含 null）与旧创建 metadata 同时提供，或参数类型、范围不合法，在分配前返回 400。v1 创建沿用既有接口。
- `PUT /sandboxes/{sandboxID}/paused-retention` 要求 JSON 对象含同名字段。null 移除显式时长，恢复默认。成功返回 204。沿用现有鉴权与归属检查；资源不存在、对调用方不可见、已开始删除、终态或已过有效删除期限返回 404。启动、暂停中、恢复中、升级等过渡状态返回 409。原生路由与 Kruise 前缀路由一致。[E2B PUT](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/spec/openapi.yml#L6060-L6102)

详情和列表的原始 HTTP JSON 始终包含 `pausedRetentionSeconds` 和 `expiresAt`。E2B API 逐字段返回能确认的值，其余填 JSON `null`。对新交付的计时对象，显式保留时长按秒读回，已完成暂停且配置显式有限时长时返回实际回收时刻。运行、暂停中和恢复中的 `expiresAt` 为 `null`。默认、显式移除及 `none` 均返回两个 `null`。`endAt` 沿用既有运行期限映射。

E2B API 只在能从策略取得完整的 `onTimeout` 和 `autoResume` 时返回详情的 `lifecycle` 对象。无计时策略（`none`）或缺少完整策略时，省略整个 `lifecycle` 字段。固定版本的 Python SDK 可以解析省略该字段的详情，传入 `"lifecycle": null` 会导致解析失败。

旧扩展支持正的 Go duration。对生效的显式保留时长，E2B 只在详情和列表的 `pausedRetentionSeconds` 字段将非整秒值向上取到下一整数秒。持久化策略保留原始时长，Controller 回收及 `expiresAt` 均以实际生效的截止为准。标准创建和 PUT 的有限输入均为 `3600` 至 `3153600000` 的整数秒。

固定版本的 Python 与 JS SDK 只在详情含 `lifecycle` 时暴露保留时长，列表模型不暴露该时长。两者能独立映射暂停到期时刻。原始响应字段和 SDK 公共对象分别验收。[上游响应结构](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/spec/openapi.yml#L1147-L1160) · [Python 映射](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/packages/python-sdk/e2b/sandbox/sandbox_api.py#L1359-L1476) · [JS 映射](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/packages/js-sdk/src/sandbox/sandboxApi.ts#L1723-L1737)

### 存量与升级

老格式指老 Manager 已交付且缺少 `runtime-timeout-policy` 的 E2B Sandbox。基线为本工作项开始前的 `c75ce7df`。升级前能成功的同一操作，在相同状态、权限和并发条件下继续成功，保有原来的期限、副作用和幂等语义。API 调用、重试和后台调谐持续按旧格式处理。存在但损坏的新策略按新格式数据错误处理。

| 老格式对象上的操作 | 用户可观察的结果 |
| --- | --- |
| 查询、列表、删除及其他既有 API | 沿用原有鉴权、归属、可见性、状态和 `endAt`。详情和列表按已有保留配置和有效截止逐字段读回，无法确认的值填 `null`。缺少完整策略时详情省略 `lifecycle`，无需从旧定时器推算动作。 |
| 手动 pause 及 Kruise 保留期扩展 | 保留原来的优先级：暂停请求头、已保存的创建配置、默认 `forever`。有运行删除截止的老对象成功发起暂停时，旧回收截止以发起时刻加有效时长计算，原有非空暂停期限按既有规则对齐。已完成暂停后重发 pause 沿用原有幂等行为；它不重启保留计时。旧版的无期限对象仍无期限。 |
| resume、v1/v2 connect、set-timeout | 运行中 connect 只延长，已暂停对象可以通过 connect 或既有 resume 路径恢复，恢复计时对象时沿用原有 300 秒保护下限；v2 省略时长仍使用 300 秒默认值。运行中 set-timeout 可以依请求缩短或延长，原到期动作为暂停或删除的对象继续执行该动作。无期限对象沿用原先响应，不引入截止。早期 SDK 的 set-timeout/resume 回退保留原有状态码语义。 |
| 定时或探针暂停、定时或流量唤醒、升级临时恢复与终态清理 | 按旧 CR 已声明的期限和规则执行，包含原有双期限都过期时的一次暂停优先条件，以及没有旧保留键时的删除优先。旧定时唤醒只解除暂停；旧流量唤醒沿用已有的期限处理。独立 Controller 和 Gateway 无须识别 E2B 的创建来源。 |
| 新增的标准 `PUT /sandboxes/{sandboxID}/paused-retention` | 对已获授权、仍存活且状态稳定的老对象，设置、替换、移除均返回 409，说明该 Sandbox 不支持此接口。运行与已完成暂停均如此。请求不修改计时器、注解或 status。不存在、不可见、已到期和过渡状态按标准接口的约定处理。 |

缺少运行策略只限制新增的标准 PUT。老对象使用既有 API 时沿用原来的计时规则。[基线手动暂停与 SDK 恢复](https://github.com/openkruise/agents/blob/c75ce7dfc2a50ac56198213d93bf5acdcfff34de/pkg/servers/e2b/pause_resume.go#L45-L213) · [基线 connect](https://github.com/openkruise/agents/blob/c75ce7dfc2a50ac56198213d93bf5acdcfff34de/pkg/servers/e2b/pause_resume.go#L269-L349) · [基线 set-timeout](https://github.com/openkruise/agents/blob/c75ce7dfc2a50ac56198213d93bf5acdcfff34de/pkg/servers/e2b/timeout.go#L35-L90) · [基线 CR 仲裁](https://github.com/openkruise/agents/blob/c75ce7dfc2a50ac56198213d93bf5acdcfff34de/pkg/controller/sandbox/sandbox_controller.go#L1181-L1274)

先由新版 Controller 接管调谐，独立 Gateway 全部支持新规则，再允许新版 Manager 交付新格式。滚动期间可先停止旧写入，确保只有支持新格式的 Manager 写入新交付，无需新增运行期开关。回滚期间，仍在服务的新格式对象继续由能读懂该格式的组件写入、唤醒和调谐。如有预发布版写过无单位策略或 `pause-renewed-at`，上线前须核实该批对象的格式和有效截止，由能读懂其格式的组件继续处理。

### 终态清理

普通用户交付沿用 Sandbox CR 已有的终态契约。对 `Succeeded` 和 `Failed`，Controller 按 CR 上显式的 `spec.shutdownTime` 调谐，有值则到点删除，未来的截止安排重新入队，缺省则保留。暂停保留期只对实际完成暂停的对象生效。终态调谐无需识别 E2B 交付格式、查询 Manager 或导入 Manager、sandboxcr 或 E2B 的代码，Manager 停机时仍可执行已有删除期限。[终态调谐](https://github.com/openkruise/agents/blob/f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358/pkg/controller/sandbox/sandbox_controller.go#L1276-L1290)

计划 12:00 暂停、保留一小时的沙箱若在 11:50 失败，旧格式已写入 13:00 的 `shutdownTime`，仍会到时清理。新格式只有 `pauseTime`，13:00 继续保留。用户已接受 Sandbox CR 及可能残留的终止 Pod 长期保留至显式删除的结果。[终态清理决定](decision.md#v16-终态清理决定)

### 验收边界

1. HTTP 详情与列表分别覆盖默认、显式一天、显式百年、移除及无期限。旧扩展的 `1h500ms` 对外为 3601 秒，新格式在 12:00:00 完成暂停应在 13:00:00.500 到期。Python 和 JS SDK 在新格式对象上按各自公开的字段读回真实值。对缺少完整策略的老对象，两种 SDK 的详情与列表均须查询成功。验收包括两个保留字段均为 `null`，也包括已知一小时保留时长和 13:00 回收截止的旧暂停对象。后者的原始响应返回 3600 和实际截止，详情省略 `lifecycle`，SDK 仍能读到 13:00。
2. 原定 12:05 运行到期的计时对象，12:00 运行中 PUT 不改变 12:05。若 12:02 成功暂停、12:10 完成，保留一小时则 13:10 可删。通过手动、定时器和空闲探针发起暂停均如此；已拒绝的暂停保留原运行期限。
3. 新格式沙箱 12:10 完成暂停，保留一小时则 13:10 到期。12:50 成功 PUT 一小时后改为 13:50。若 12:55 成功恢复，13:50 的旧回收失效。14:10 再暂停完成则为 15:10。重启、晚到的删除或续期以及同名重建时，旧观察均不能覆盖胜出的状态。
4. 同一批老格式 Sandbox 在升级前后分别验证原操作。运行中 connect 只延长，set-timeout 可主动缩短。旧计时对象在 12:00 用 connect 或旧 SDK 的 resume 请求 300 秒，12:02 恢复就绪时会再延长一次，最终截止约为 12:07。另一个老对象原有删除截止，12:00 成功发起手动暂停并用请求头指定一小时，12:10 才完成，实际仍在 13:00 到期。12:50 重发 pause 不续期，此时标准 PUT 返回 409，13:00 继续有效。另覆盖创建 metadata 的保留值、无期限对象、自动暂停和两种自动唤醒。

5. Manager 停机时，终态且只有 `pauseTime` 的对象保留；另有 `shutdownTime` 的对象仍按绝对截止清理。符合原生故障保留条件的调试对象沿用其调试保留规则。

### 唤醒后的运行时长单独验收

工作项 8 的保留期验收检查新格式恢复后旧暂停期限失效。恢复时新运行窗口的长度遵守已确认的产品决定，单独验证。流量唤醒的删除动作取创建时长，暂停动作采用正的流量规则 `pauseTimeout`，无此值则清除暂停定时器。定时唤醒采用创建时长，从任务时刻与成功解除暂停那次写入前最后检查时刻中的较晚者起算。任务时刻按已有 `NextResumeTime` 加本次交付稳定的有效 `leadTime` 得出（默认五分钟），缺少计划时沿用探针调度。12:55 唤醒、13:00 开始任务、运行 30 分钟，应在 13:30 到期；13:02 才能发起唤醒则是 13:32。自动恢复实际设置的运行窗口至少 300 秒，省略创建时长时沿用 300 秒默认值。

新格式沙箱的显式恢复、connect 与运行期限调整沿用各自的请求时长和延长规则。Infra 收到请求时固定相对期限起点，等待就绪消耗本轮运行窗口。运行中的 connect 只延长。竞争同一轮恢复的后到者沿用胜出者写入的期限。
