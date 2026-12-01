# E2B 暂停保留期

工作项 8，v18 已于 2026-12-02 获用户批准。设计覆盖通过 E2B API 认领或克隆交付的新旧沙箱。管理员直接创建的 Sandbox CR 遵循原生 Sandbox 契约。调用方可以在创建时指定暂停保留期，之后通过 SDK 修改它，并在详情和列表读到当前设置与实际回收时间。本项分别验收 SDK 读回、暂停保留期的完整生命周期。流量唤醒后的运行窗口和定时任务补时单独验收。[原始需求](requirement.md) · [Issue #1299](https://github.com/openkruise/agents/issues/1299)

## 新交付的生命周期

运行 `timeout` 只管本轮运行。暂停保留策略属于沙箱，每轮暂停都有自己的起算时间。手动暂停、运行超时触发暂停和空闲探针暂停遵守同一张表。[E2B 暂停与持久化](https://docs.e2b.dev/sandbox/persistence) · [保留期定义](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/spec/openapi.yml#L914-L924)

| 操作或状态转换 | 暂停保留期 | E2B 运行期限与 `shutdownTime` |
| --- | --- | --- |
| 创建（认领或克隆） | 显式设置用请求值。省略时取旧创建 metadata，再缺省取 `forever`。保存本次交付的有效策略。 | 到期删除的运行用 `shutdownTime = 运行起点 + 运行时长`。到期暂停的运行用 `pauseTime`，`shutdownTime` 为空。 |
| 运行中 PUT | 只更新下一轮暂停使用的策略，首次设置、替换和移除同理。 | 原有运行截止和到期动作继续生效，两条期限都无需写入。 |
| 成功发起暂停 | 旧请求头显式覆盖时保存新值。省略覆盖时沿用对象当前策略，只有新版计时对象确实缺值才补 `forever`。 | 提交 `spec.paused=true` 时一并撤销本轮运行定时器，包括运行删除用的 `shutdownTime`。发起失败且沙箱继续运行时原截止有效。 |
| 暂停完成 | 以本轮 `Paused=True` 的 `lastTransitionTime` 加有效时长得到回收时间，重启或重复调谐继续用原时刻。 | `shutdownTime` 为空。完成时只需正常写 status。 |
| 已暂停 PUT | sandboxcr 将新策略和本轮续期起点同次写入 CR。Controller 和详情、列表读取同一起点。新截止为 Infra 收到请求的时刻加新时长，相同值的新请求也重启计时。 | `shutdownTime` 仍为空。续期起点仅对本轮有效，condition 的转换时间保持真实。 |
| 恢复 | 显式恢复、connect、流量或定时唤醒的胜出方在解除暂停的同一次 CR 写入中清除本轮续期起点，本轮回收资格随即结束。保留策略供下一轮暂停使用。 | 胜出的恢复入口按新运行窗口设置期限。到期删除才设置本轮 `shutdownTime`，到期暂停使用 `pauseTime`，无运行期限时两个字段均为空。 |

手动暂停由 sandboxcr 提交，运行超时和空闲探针暂停由 Controller 提交。谁成功写入暂停意图，谁就在同一次写入撤销本轮实际存在的运行截止。即使快照还在进行，Manager 检查过期和恢复资格时也能从 CR 读到该截止已撤销。[现有状态读取与资格检查](https://github.com/openkruise/agents/blob/f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358/pkg/utils/utils.go#L269-L275)

例如运行原定 12:05 超时，12:02 发起暂停的写入成功，12:10 快照及 Pod 清理完成。12:05 不能因旧运行超时删除沙箱。一小时保留期从 12:10 开始，13:10 允许回收。如果 12:02 仅提交了一个被拒绝的请求，沙箱仍在运行，原来的 12:05 继续有效。调用方超时未拿到响应时，以 CR 上实际提交的状态转换为准。暂停迟迟未完成时，运行超时和暂停保留期都不会替代暂停流程的故障处理。

`forever` 是项目的默认 100 年，E2B 读回未设置。显式 100 年仍是有限时长，读回秒数。Kruise `never-timeout` 禁用运行和暂停回收。旧入口可保存兼容配置，标准创建或 PUT 有限值返回 400，显式 null 可接受。显式操作及探针仍可驱动状态切换。[项目约定](../../AGENTS.md)

## 分层与删除仲裁

E2B 负责鉴权、归属、整数秒、null、旧 metadata 和请求头的解释。Manager 在认领、克隆、暂停及保留期更新 options 中传递中立策略，详情与列表经同一中立观察读回。sandboxcr 负责与 Sandbox CR 互转。新交付在 `agents.kruise.io/pause-retention` 保存正的 Go duration 或 `forever`，在 `agents.kruise.io/resume-runtime` 保存运行到期动作与创建时长（`kill:<秒数>`、`pause:<秒数>`、`none`）。认领和克隆以本次交付的配置为准，消除温池或源对象遗留值。普通用户 metadata 无权覆盖系统键。无需改 CRD。

CR 上有效的 `resume-runtime` 声明本次交付采用上表的运行期限规则。对这种格式，运行中的非空 `shutdownTime` 就是本轮运行删除截止。暂停时撤销当前字段中实际设置的运行截止。策略中的默认动作和创建时长供[唤醒规则](#唤醒后的运行时长单独验收)使用。`none` 的交付没有生命周期定时器。仅有 `pause-retention` 不赋予清除 `shutdownTime` 的语义。缺少有效新版运行策略时，显式的绝对删除时间继续生效，带旧保留键的对象按下节的兼容条件处理。Controller 可以直接从 CR 作出这些判断。

Controller 独立于 E2B 和 Manager。对同一 CR 快照与同一个 now，集中判断两种可删除条件：仍有效的绝对 `shutdownTime` 已到，或对象确属本轮已完成暂停且本轮保留期限已到。到点含相等；旧布局的窄例外见下节。仅有暂停意图或 `phase=Paused` 不足以启动保留计时，还须 `spec.paused=true`、本轮 `Paused=True` 和有效完成时间。恢复中残留的 True 或升级临时唤醒留下的旧起点都不能触发回收。无新策略、策略无效或完成时间缺失时，保留期规则不发起删除，异常配置记录原因。CR 上真正独立的绝对删除期限仍生效。没有条件到点时与运行定时器、探针一起按最早有效期限重新入队。日志记录触发删除的条件与截止。

每次写入前按当前时刻、交付身份、状态、暂停周期及对象版本复核资格。请求相对期限固定在 Infra 首次接到请求时，冲突重试仍用原起点。依赖现有策略的写入每次尝试都从其将要更新的版本取值，包括旧手动暂停、set-timeout 和 connect。无显式覆盖的请求不能用早先读到的默认值覆盖已经成功的 PUT。删除带 UID 与 resourceVersion 前置条件，冲突后重读并重新判断。临写检查已过期则拒绝；检查通过后写入途中跨期，同版本提交可成功。删除先成功则按已删除处理。跨 Manager 观察仍可能短暂返回已接受的 404 或 409。

## 标准接口与读回

- `POST /v2/sandboxes` 接受整数 `pausedRetentionSeconds`（3600 至 3153600000 秒）或显式 null。标准字段（含 null）与旧创建 metadata 同时提供，或参数类型、范围不合法，在分配前返回 400。v1 创建沿用既有接口。
- `PUT /sandboxes/{sandboxID}/paused-retention` 要求 JSON 对象含同名字段。null 移除显式时长，恢复默认。成功返回 204。沿用现有鉴权与归属检查；资源不存在、对调用方不可见、已开始删除、终态或已过有效删除期限返回 404。启动、暂停中、恢复中、升级等过渡状态返回 409。原生路由与 Kruise 前缀路由一致。[E2B PUT](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/spec/openapi.yml#L6060-L6102)
- 详情和列表始终包含可空的 `pausedRetentionSeconds` 和 `expiresAt`。显式时长读回整数秒。只有已完成暂停且有显式时长和有效期限，才返回 RFC 3339 的实际可回收时刻。新格式从暂停完成时刻起算，本轮续期成功后改用最近一次成功续期的请求起点。旧格式读取本轮暂停使用的 `shutdownTime`。运行、暂停中和恢复中的 `expiresAt` 为 null。默认、显式移除及 never-timeout 均返回两个 null。计时沙箱的详情提供 `lifecycle.onTimeout` 和 `autoResume`，以便 Python 和 JS SDK 暴露保留配置。never-timeout 详情沿用省略 lifecycle，`endAt` 沿用现有运行期限映射。[Python SDK](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/packages/python-sdk/e2b/sandbox_sync/main.py#L663-L669) · [JS SDK](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/packages/js-sdk/src/sandbox/index.ts#L626-L633)

旧扩展支持正的 Go duration。对生效的显式保留时长，E2B 只在详情和列表的 `pausedRetentionSeconds` 字段将非整秒值向上取到下一整数秒。持久化策略保留原始时长，Controller 回收及 `expiresAt` 均以实际生效的截止为准。标准创建和 PUT 的有限输入均为 `3600` 至 `3153600000` 的整数秒。

## 存量与升级

兼容范围是老版 E2B 管理的交付，排除手动修改 Sandbox CR。每个旧交付直到删除都使用旧布局。升级、查询与标准 PUT 不补写新版运行策略，也无需扫描存量对象。旧期限可能已经被暂停或唤醒覆盖，单凭 `shutdownTime` 无法区分最初的运行模式。

| 旧计时对象上的操作 | 两个期限的处理 |
| --- | --- |
| 运行中首次设置、延长、缩短或移除保留期 | 仅写旧保留策略，`pauseTime` 和 `shutdownTime` 均保留原值。本次运行可能先按原截止删除。下一次成功暂停才按其写入版本上的有效策略计算本轮回收截止。 |
| 手动暂停 | 成功发起暂停时，用发起时刻加有效旧保留时长替换 `shutdownTime`，并对齐原有非空 `pauseTime`。此后 `shutdownTime` 表示本轮暂停回收截止。 |
| 运行到期或空闲探针发起自动暂停 | 按下文的到期仲裁可以发起暂停时，检查即将更新的 CR。已有旧保留键和 `shutdownTime` 时，把两个期限对齐到发起时刻加有效旧保留时长。缺少旧键时保留原有期限。原本没有删除时间时也不新增删除时间。 |
| 已完成暂停时 PUT | 同次写入旧策略，把 `shutdownTime` 替换成请求起点加有效时长。已与旧回收截止对齐的 `pauseTime` 随之更新，原本为空则保持为空。删除据版本仲裁。 |
| 旧自动唤醒 | 定时唤醒只解除暂停。流量唤醒若只有 `shutdownTime` 则保留原值，若有 `pauseTime` 则按旧流量规则清除或重设它并恢复百年 shutdown。只剩删除期限的旧对象醒来后仍可能按原期限回收。 |

保留基线的双期限仲裁：非终态旧对象带 `agents.kruise.io/reserve-paused-sandbox-duration`、`spec.paused=false`，且调谐时两个期限都已到，则同轮先发起一次到期暂停并延长旧回收截止。两者无需是同一时间戳。暂停已发起时不能重复延期。只有删除期限已到、暂停期限未到或只有空闲探针时，到期即删。代价是旧 Controller 延迟调谐期间，旧 Manager 可能先按原截止短暂返回已过期，直到补做暂停成功。[旧期限仲裁](https://github.com/openkruise/agents/blob/f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358/pkg/controller/sandbox/sandbox_controller.go#L1251-L1273) · [旧状态读取](https://github.com/openkruise/agents/blob/f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358/pkg/utils/utils.go#L269-L275)

更早的 E2B 对象可能没有旧保留键。双期限都到时沿用原来的删除优先；普通读取与调谐不会补键。通过受支持的手动暂停或首次 PUT 成功写入旧键后，后续进入带键对象的仲裁，即使当次 PUT 没动两个期限。旧期限均为空的无超时对象仍无回收期限。[旧键引入记录](https://github.com/openkruise/agents/commit/8e562f465)

在管理同一批对象的 Manager、Controller 和 Gateway 均支持新契约与带版本删除后启用标准写入。开关关闭时提供查询，按旧格式交付，标准写入返回 503。混合版本回滚时，兼容组件继续服务至使用新契约的交付结束。

## 终态清理

沿用 Sandbox CR 已有的终态契约。对 `Succeeded` 和 `Failed`，Controller 只读取 CR 上显式的 `spec.shutdownTime`：有值则到点删除，未来的截止安排重新入队，缺省则保留。暂停保留期只对实际完成暂停的对象生效。终态调谐无需识别 E2B 交付格式、查询 Manager 或导入 Manager、sandboxcr 或 E2B 的代码，Manager 停机时仍可执行已有删除期限。[终态调谐](https://github.com/openkruise/agents/blob/f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358/pkg/controller/sandbox/sandbox_controller.go#L1276-L1290)

计划 12:00 暂停、保留一小时的沙箱若在 11:50 失败，旧格式已写入 13:00 的 `shutdownTime`，仍会到时清理。新格式只有 `pauseTime`，13:00 继续保留。用户已接受 Sandbox CR 及可能残留的终止 Pod 长期保留至显式删除的结果。[终态清理决定](decision.md#v16-终态清理决定)

## 验收边界

1. **SDK 读回。** Python 和 JS SDK 可查询新旧对象。分别覆盖默认、显式一天、显式百年、移除和 never-timeout，详情与列表的字段均可解析。计时沙箱经旧扩展设置 `1h500ms`、`500ms`、`1h` 时，详情和列表分别返回 `3601`、`1`、`3600` 秒。新格式对象若在 12:00:00 完成暂停，`1h500ms` 对应的 `expiresAt` 为 13:00:00.500。
2. **运行与暂停。** 对原定 12:05 删除的新格式 E2B 沙箱，12:00 仅 PUT 一小时，12:05 仍到期。若 12:02 先成功发起暂停、12:10 完成，则 12:05 存活、13:10 才可因暂停保留期回收。Manager 停机时，Controller 由空闲探针发起暂停也应得到同一结果。另覆盖手动暂停、`pauseTime` 触发的自动暂停、拒绝暂停、慢快照和中途重启。
3. **续期与恢复。** 12:00 暂停完成，12:50 再 PUT 一小时，Manager 或 Controller 重启后仍从 CR 得到 13:50。12:55 成功恢复，13:50 不得因这一轮暂停而删除新格式对象。14:10 再次暂停完成则为 15:10。续期、恢复与删除分别先提交时，后到者不能用旧观察更改胜出的结果。
4. **旧格式期限。** 原定 12:00 暂停、13:00 删除的带键对象，11:00 PUT 两小时后两个字段保持原值。若 12:00 发起暂停，两个截止对齐到 14:00；若 Controller 到 13:01 才调谐，则对齐到 15:01。相同的两个截止放在无旧键的旧 E2B 对象上，12:00 自动暂停后仍在 13:00 到期。若到 13:01 才首次调谐则删除。原本已暂停的旧对象在 12:50 续一小时则直接把旧截止改为 13:50。持续暂停到期可删，定时唤醒后双期限均到按旧规则仲裁。另覆盖首次写入旧键和只有删除期限的旧对象。
5. **终态。** 在 Manager 停机的情况下，11:50 已失败的两个 Sandbox 分别只有 `pauseTime=12:00`、以及另有 `shutdownTime=13:00`。两者的保留期均为一小时。13:00 前者保留，后者由 Controller 清理。`Succeeded` 采用同一规则。

### 唤醒后的运行时长单独验收

工作项 8 的保留期验收检查新格式恢复后旧暂停期限失效。恢复时新运行窗口的长度遵守已确认的产品决定，单独验证。流量唤醒的删除动作取创建时长，暂停动作采用正的流量规则 `pauseTimeout`，无此值则清除暂停定时器。定时唤醒采用创建时长，从任务时刻与成功解除暂停那次写入前最后检查时刻中的较晚者起算。任务时刻按已有 `NextResumeTime` 加本次交付稳定的有效 `leadTime` 得出（默认五分钟），缺少计划时沿用探针调度。12:55 唤醒、13:00 开始任务、运行 30 分钟，应在 13:30 到期；13:02 才能发起唤醒则是 13:32。自动恢复实际设置的运行窗口至少 300 秒，省略创建时长时沿用 300 秒默认值。

显式恢复、connect 与运行期限调整沿用各自的请求时长和延长规则。Infra 收到请求时固定相对期限起点，等待就绪消耗本轮运行窗口。运行中的 connect 只延长。竞争同一轮恢复的后到者沿用胜出者写入的期限。
