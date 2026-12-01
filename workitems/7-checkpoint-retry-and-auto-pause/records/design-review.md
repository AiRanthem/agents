# 工作项 7 设计 v6 独立评审

## 2026-11-30 · Qoder 独立评审

**独立评审通过。** 本轮对完整 v6 重新核查，未发现由本项引入或分配给本项的阻塞性设计问题，无需修改设计。评审通过不代表已实现、人工验收或完成交付。

### 输入与独立性

- 项目输入提交：`51e8b1d055377c9c0bfaf709b12c3b5498eca234`。评审前后核验工作项 7 的需求、设计和决定均无未提交变化。
- [需求](https://github.com/AiRanthem/agents/blob/51e8b1d055377c9c0bfaf709b12c3b5498eca234/workitems/7-checkpoint-retry-and-auto-pause/requirement.md) SHA-256：`d53583a0ea5a8a1c1b64939c6136afbfcf4abb96a9b999f224f0818204c6b331`。
- [设计 v6](https://github.com/AiRanthem/agents/blob/51e8b1d055377c9c0bfaf709b12c3b5498eca234/workitems/7-checkpoint-retry-and-auto-pause/spec.md) SHA-256：`3882845057f90022b362457e467413930cfe2e1898f25893d6281456fa2ac822`。
- [用户决定](https://github.com/AiRanthem/agents/blob/51e8b1d055377c9c0bfaf709b12c3b5498eca234/workitems/7-checkpoint-retry-and-auto-pause/decision.md) SHA-256：`a5321763a5bb4c053ac1339d7ee1bd6f4f7403c43d96a31082e6e30bbc5e2098`。沿用已有批准，不产生新的用户决定。
- 评审者为 Qoder 本会话主审，未参与 v1 至 v6 的实质编写或修订。本轮由主审作出完整独立判断；Explore 代理只定位文件和符号，不作评审结论。主审在形成结论后才读取旧评审报告以保留历史，没有将旧 Pass 作为本轮判断依据。没有可靠的跨模型执行证据，不声明跨模型评审。
- 主审读取的组件维护源码位于 `/Users/sophon/Workspace/OKAWorkspace/agents`，HEAD 为 `a6b168f89386f98782c02d2735e91dd01a0ab4bb`，源码保持干净。另核对旧控制器参考提交 `93c93e36c22ec66ca0bcc4ed6042567f4ac4ab36`、候选应用标签 `agent-sandbox-controller-v0.6.7-release.4`（`07f80057cc8346a048b73facb5ff6dc717dd89c9`），以及社区基线 `02fe6e264c941e9138a74d1262dc7c3d1398cfb1` 的相关差异。以上为固定本地输入，未 fetch 或 pull，不声称已刷新到远端最新版本。

### 关键核查与依据

1. **终态、TTL 与恢复数据。** 旧参考源码的 common control 对终态返回 `not implemented`，候选应用则会把成功的 filesystem 对象改成 Failed。当前 `pkg/controller/checkpoint/core/common_control.go:74–87` 及其测试 `common_control_test.go:47–56` 仍明确展示后者。v6 要求就地保留 phase、消息、完成时间、后端 ID 和恢复数据，并停止无效重试，符合需求。ACS 的 TTL 入口 `core/acs_control.go:342–368` 从原完成时间计算；删除责任不能因终态短路丢失。旧 pod-info 标签兼容与恢复读取分别见 `api/v1alpha1/checkpoint_types.go:83–110`、`pkg/controller/sandbox/core/checkpoint.go:189–246`，因此保留存量对象、避免批量清库有依据。
2. **重试与重启。** HTTP 分类、30 秒窗口、5 秒最小间隔、五次正常重试和每次重启至多一次恢复机会都有明确边界。正常到期与恢复机会可由一次发送满足；重复事件不会再领取恢复机会，剩余预算和已保存的等待时间不重开。对纳入这套有限重试的调用，`6 + R` 是上限，不是必须发满的次数；窗口开启前沿用旧处理的普通传输错误不在该上限内。当前 provider `pkg/utils/provider/provider.go:225–232` 已传入 Checkpoint UID 作为 ClientToken。v6 还要求在发送前保存原 Pod UID、实例、参数和可能已发送的尝试，足以要求实现冻结原请求并处理答复未保存的崩溃点。
3. **共享发送限流。** 定时入队本身不是发送限流：已读取的 controller-runtime v0.20.2 在 `pkg/internal/controller/controller.go:330–349` 分别使用 `AddRateLimited` 与 `AddAfter`。v6 明确要求全部正常重试和恢复尝试在实际 Create 前共享额度，覆盖跨命名空间、worker、启动同步及提前入队，并在等待额度后重新检查期限、源 Pod 和删除状态，已消除这一差异。10 次/秒、突发 100 与已读取的 client-go v0.35.0 默认桶参数一致。
4. **未知结果与删除安全。** 取得可信 ID 后接续查询或按 ID 清理；此前存在不确定调用时，后来一次拒绝不能证明没有资源。停止创建后不重放 Create 探测，也不认领同实例的最新快照。已读取的 ACS SDK v2.0.22 查询模型仅展示快照 ID、实例等筛选，没有可用于按 ClientToken 归属的字段，设计不依赖未核实的查询能力。v6 对有新尝试记录的未知结果保留身份、诊断和 finalizer，并在事实不变时成功返回，既避免放行潜在资源泄漏，也不重新制造持续错误重试。它没有把所有存量空 ID 对象一概阻塞。
5. **失败原因与自动休眠。** 当前 `pkg/cache/tasks.go:146–162` 将 Checkpoint Failed 的消息交给等待调用方，`pkg/sandbox-manager/infra/sandboxcr/clone.go:710–719` 和 `pkg/servers/e2b/snapshot.go:77–82` 继续保留错误文本。创建后的错误清理通过 `clone.go:652–658,740–760` 提交删除，模板由 Checkpoint 所有；社区基线的相关差异未改变已观察到 Failed 的消息传播与删除申请。v6 明确限制诊断的可读期限，不承诺对象删除后仍能查询。休眠按所有者与内容类型选择自身 Checkpoint，并可经 `pkg/controller/sandbox/core/checkpoint.go:159–171` 保留其失败原因；`pkg/controller/sandbox/auto_pause.go:196–220` 仍按时触发休眠。独立用户快照不与休眠依赖的快照混为同一结果，仅有当前 Paused 或 Pod 缺失也不足以归因删除。
6. **可实施性与范围。** 社区基线保留 API、manager 和 Checkpoint 辅助代码，但未包含本次 ACS 控制器与 provider 实现。设计已明确组件维护路径须在开发前落实，这不构成行为契约缺口，也不授权从内部 develop 直接建立违反项目基线规则的开发分支。后续仍须成功刷新并核验上游 master，落实符合约束的源码交付路径。

### 实现与验收交接

以下是当前设计的落实要求，不是新增设计发现或新增验收承诺：

- 标准 `Retry-After` 的秒数和 HTTP 日期、仅有 HTTP 状态的拒绝、非 JSON 的 504 都需覆盖。现有 `handleProviderRespError` 要求业务码和文案非空，SDK 错误转换还可能丢失等待头，不能直接当成 v6 所要求的完整 HTTP 证据。已核对依赖的 HTTP 客户端接入能力；保持诊断脱敏、截短，不保存完整响应转储。
- 覆盖发送前记录成功但未发送、发送后答复丢失、可信 ID 返回但状态写入失败，以及重启后重复调谐。断言原 token 和参数不变、实际发送次数及时间约束，而非仅检查调谐次数。
- 多对象同时到期时检查实际发送速率；限流等待跨过截止时间、Checkpoint 删除或原 Pod 删除/替换后不能补发。已有 ID 后 Pod 消失不能直接改为失败。
- 新尝试记录必须进入实际状态写回。删除入口 `checkpoint_controller.go:176–185` 现会清空消息，ACS 删除入口 `core/acs_control.go:311–319` 现会在空 ID 时放行；未知结果实现必须覆盖这两个入口。相同事实重新入队不产生状态热循环，也不重复发失败事件。
- 同步 API 已观察到 Failed 时保留完整两步原因；先超时或取消时只报告当时可知结果。休眠自身快照失败保留其步骤和原因，独立用户快照失败不能改写成功休眠的结果。

### 限制与未验证事项

本轮为静态设计审查，实际执行了源码及已有测试断言阅读、Git 固定引用与差异核对、文件指纹检查和依赖源码核查。未运行测试、调用 ACS、盘点集群、升级镜像或执行端到端验证。Context7 查询未提供所需版本的 ACS SDK 文档，相关能力以本地固定依赖源码核对；controller-runtime 的近版本文档仅作辅助，队列结论以本地 v0.20.2 源码为准。

保留用户已接受的限制：进程重启次数有限；来不及保存的服务端等待要求可能被恢复尝试提前；未知结果一直没有归属或清理证据时，对象及命名空间删除可能持续等待；普通失败对象删除后不另存历史诊断。ACS 服务端实际去重、目标集群组件与镜像映射、存量恢复引用及代表性唤醒仍待后续实际验证。上述事项不等于本轮已验证，也不将现场不明原因推断为自动休眠。

本轮只登记评审结果，设计 v6、需求和用户决定保持原样，`ready / implementable` 保持有效；没有源码实现、部署、人工清理或人工验收授权。

## 工作项 7 设计 v6 首次独立评审（历史记录）

**独立评审通过。** 2026-11-30，独立评审者 Codex `/root/v6review` 核对了提交 `13f2a4df979a5e42eda2ecebbb11fada20dd48f3` 的[设计](https://github.com/AiRanthem/agents/blob/13f2a4df979a5e42eda2ecebbb11fada20dd48f3/workitems/7-checkpoint-retry-and-auto-pause/spec.md)、[需求](https://github.com/AiRanthem/agents/blob/13f2a4df979a5e42eda2ecebbb11fada20dd48f3/workitems/7-checkpoint-retry-and-auto-pause/requirement.md)与[用户决定](https://github.com/AiRanthem/agents/blob/13f2a4df979a5e42eda2ecebbb11fada20dd48f3/workitems/7-checkpoint-retry-and-auto-pause/decision.md)。设计 SHA-256 为 `3882845057f90022b362457e467413930cfe2e1898f25893d6281456fa2ac822`。评审者未参与 v1 至 v6 的设计或修订。以下两项均已关闭。

1. **重启后是否再发。** 原 Pod 仍可用、对象仍待创建且满足已记录的时间约束时，重启可用原 token 尝试一次。以 429 要求等待 60 秒为例，已保存的答复会使 30 秒窗口内停止创建；答复丢失时，控制器可依据仍能查到的记录恢复一次。同一进程的后续调谐不会再获得恢复次数。对纳入有限重试的调用，一次初始创建、最多五次正常重试和 R 次重启合计最多 `6 + R`。窗口开启前沿用旧处理的普通传输错误另计。
2. **跨对象的实际发送速率。** 同一活动控制器跨命名空间和 worker 共享发送额度，覆盖普通重试和恢复尝试，默认 10 次/秒、突发 100。等待额度期间若窗口到期、原 Pod 不可用或 Checkpoint 进入删除，停止发送。已核对 controller-runtime v0.20.2 的定时入队分支和 client-go v0.35.0 的默认桶参数。[调谐队列行为](https://github.com/kubernetes-sigs/controller-runtime/blob/v0.20.2/pkg/internal/controller/controller.go#L329-L353) · [默认限流参数](https://github.com/kubernetes/client-go/blob/v0.35.0/util/workqueue/default_rate_limiters.go#L48-L55)

评审者核对了组件源码 `82990754` 的创建与状态写回、旧版 `93c93e36` 和候选应用 `07f80057` 的终态行为，以及社区基线 `02fe6e26` 的 manager 等待、清理与休眠结果。v5 对原 Pod 身份、TTL、未知结果和诊断可读期限的其余核查继续适用。此次为静态评审；目标集群镜像、ACS 服务端去重及端到端行为仍待验证。组件维护源码的交付路径须在开发前落实。

## 工作项 7 设计 v5 独立评审

**结论：需要修改设计。** 评审对象为项目提交 `ed260cb053d263a845ff423e7570aa19a939b47f` 的[设计 v5](https://github.com/AiRanthem/agents/blob/ed260cb053d263a845ff423e7570aa19a939b47f/workitems/7-checkpoint-retry-and-auto-pause/spec.md)、[需求](https://github.com/AiRanthem/agents/blob/ed260cb053d263a845ff423e7570aa19a939b47f/workitems/7-checkpoint-retry-and-auto-pause/requirement.md)、[用户决定](https://github.com/AiRanthem/agents/blob/ed260cb053d263a845ff423e7570aa19a939b47f/workitems/7-checkpoint-retry-and-auto-pause/decision.md)和[现场记录](https://github.com/AiRanthem/agents/blob/ed260cb053d263a845ff423e7570aa19a939b47f/workitems/7-checkpoint-retry-and-auto-pause/context.md)。v3 提出的未知结果清理和同步诊断期限均已明确。本轮发现以下两项影响实际创建请求的行为。

## 1. 高 · 重启后只剩发送记录时，是否还能重试

例如第 0 秒收到 403 并开启窗口，第 5 秒重试收到 `429 Retry-After: 60`，进程在保存答复前退出。第 10 秒重启时，原 Pod 仍然可用，旧窗口和次数也还有余量。控制器只知道第二次请求可能已发出。它看到的记录与“后端已创建快照，但返回的 ID 丢失”相同。此时按旧窗口再发一次，会违反 429 对下一次调用的等待要求。相同的幂等 token 可以标识请求，却不能恢复丢失的答复或等待时间。[窗口与发送记录](https://github.com/AiRanthem/agents/blob/ed260cb053d263a845ff423e7570aa19a939b47f/workitems/7-checkpoint-retry-and-auto-pause/spec.md#acs-拒绝创建时如何重试)

v5 已规定收到可核实 504 时怎样重试，也规定了停止创建后怎样保留未知结果。缺口在于原 Pod、时间和次数仍允许创建时，恢复出一条没有最终答复的发送记录是否就应停止。组件中 `core/acs_control.go:103–118` 的远端调用和 `checkpoint_controller.go:239–244` 的本地状态更新是两步；发送前记账可以保留尝试身份，不能让答复和本地状态一起提交。

**复审条件。** 明确这类未完成记录与普通传输错误、已持久化 HTTP 答复的处理顺序。建议恢复时停止自动创建，向调用方解释结果未知，并沿用已确认的 finalizer 等待核实。代价是即便上次实际没有发出去，也可能结束一次本可成功的请求。若选择继续，需说明凭什么能确定允许再次发送的时间。验收覆盖首次调用和窗口内重试两个崩溃点，并验证持久化的可重试答复仍按其原预算执行。

## 2. 中 · 多个 Checkpoint 同时到期时，实际发出的重试仍须共享限流

用户确认的 v4（`d5eaa85`，设计第 27 行）明确要求实际发出的 403 重试受跨对象速率约束。v5 第 34 行只说明共享限流可能减少实际次数。这会让“每个对象等足 5 秒”也看似满足验收。多个对象同时收到 403 或 429 时，即便各自都遵守次数和间隔，5 秒后仍可集中向 ACS 重发。组件使用的 controller-runtime v0.20.2 在普通错误分支调用 `AddRateLimited`；成功返回 `RequeueAfter` 则调用 `Forget` 和 `AddAfter`。定时重新入队不会经过默认错误重试令牌桶。[调谐结果处理](https://github.com/kubernetes-sigs/controller-runtime/blob/v0.20.2/pkg/internal/controller/controller.go#L329-L353) · [client-go 队列实现](https://github.com/kubernetes/client-go/blob/v0.35.0/util/workqueue/rate_limiting_queue.go#L136-L139)

**复审条件。** 把 v4 的约束写回实际发送的重试，并明确 v5 新增的可重试状态如何共享该约束。用多个对象同时到期以及重复事件提前唤起调谐的场景验收。观察发出的 Create 次数和时间，等待限流期间超过单对象截止时间的请求应停止。

## 已核实的行为与适用版本

- **创建和错误分类。** 组件 provider 以 Checkpoint UID 作为 ACS `ClientToken`。固定的 ACS SDK v2.0.22 在调用失败时返回空的响应对象和错误。OpenAPI v2.1.13 对 HTML 等非预期错误体可能只返回解码错误，其限流错误读取供应商的限流头。标准 `Retry-After` 和实际 HTTP 状态可在 SDK 的 `Config.HttpClient` 接入点按请求取得。实现验收宜包含带标准头的 429 和 HTML 504。已核验客户端传参；服务端发生部分成功时的实际去重行为仍待验证。
- **旧终态与唤醒。** 旧控制器参考提交 `93c93e36` 的 common control 对终态返回普通错误。应用标签 `agent-sandbox-controller-v0.6.7-release.4`（`07f80057`）和候选组件 `v0.6.8-release.1` 的镜像源码（`82990754`）均会把进入 common control 的已成功 filesystem 对象改成 Failed。其 `core/common_control_test.go:47–56` 明确断言了这个结果。旧 pod-info 可以没有模式注解，唤醒重建会读取保存的 Pod 模板差异。保留原终态和恢复数据、选用修订镜像有源码依据。旧版现场运行镜像仍待按 digest 核实。
- **清理与调用方。** 有 ID 的 ACS 对象可按原完成时间处理 TTL，并按 ID 清理。有新发送记录且结果未知的对象需要保留诊断与 finalizer；现有删除分支会清空消息，ACS 分支在 ID 为空时会放行，实施时须覆盖这两个入口。社区 manager 已观察到 Failed 时可将原因返回给快照调用方；等待先取消或超时时返回当时的等待结果。独立用户快照和休眠所依赖的快照按所有权区分，自动休眠可按时启动。[失败消息](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/cache/tasks.go#L131-L149) · [创建后的清理](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/sandbox-manager/infra/sandboxcr/clone.go#L670-L680)
- **现场版本差异。** 社区基线 `02fe6e26` 会在创建后的错误路径申请删除。manager 组件 v0.6.11 的编排清单列出的镜像源码 `bb13e317` 在 `pkg/sandbox-manager/infra/sandboxcr/clone.go:562–574` 等待出错后直接返回，未在这条路径提交删除。单独升级控制器时，失败对象实际保留多久仍要按安装的 manager 和对象 TTL 验证。社区基线含 API、manager 和 Checkpoint 辅助代码，ACS 控制器交付路径仍须在开发前落实。

2026-11-30，本轮 Codex 主审及专项代理均未参与 v1 至 v5 的设计编写。主审对照原需求、v4 已确认的契约和 v5 变更作出结论，`acs` 核查 SDK 与重试恢复，`lifecycle` 核查终态、删除和唤醒。本次为源码、依赖、组件记录及已有测试断言的静态评审。未运行测试、调用 ACS、变更集群或进行端到端验证。

## 工作项 7 设计 v3 独立评审（历史记录）

**需要修改设计。** 403 的重试预算、终态保留和按时自动休眠均可保留。进入实现前，需要明确两种结果：后端可能接受创建但本地没有 ID 时如何结束，以及同步快照请求结束后失败诊断还能在哪里读取。

## 1. 高 · 无后端 ID 且无法再创建时，结果与清理没有约定

首次创建收到 403。第二次创建发出后控制器失去响应，恢复时 30 秒已过，或者原 Pod 已删除。此时本地都可能只看到 Pending 和空 ID，远端则可能已生成快照，也可能从未收到第二次请求。成功返回 ID 后、写入状态前进程退出，也会出现这个缺口。[设计中的停止和接续条件](https://github.com/AiRanthem/agents/blob/76162455e0a87381e277dd5303d62d0d67b0cdde/workitems/7-checkpoint-retry-and-auto-pause/spec.md#acs-拒绝创建时如何重试)

已核对的创建接口支持用 Checkpoint UID 标识同一请求，但查询接口无法按该标识找回结果。按实例列出的快照也没有可用于匹配该标识的字段。同一实例可以同时有用户快照和休眠快照，取最新一条可能认错。重新调用 Create 在原请求未到达时仍可能首次创建，违反期限或源 Pod 的停止条件。此时如果对象进入删除，现有 ACS 路径在 ID 为空时会放行删除，本地关联线索可能先于远端快照消失。

**复审条件。** 给出并验证能按原请求身份只读确认结果的途径，或者约定确实无法确认时调用方能看到的状态、何时停止调谐、删除时如何处理可能遗留的快照。验收应覆盖“后端已接受”和“请求未到达”两种外观相同的情况，均不得创建新快照或认领其他快照。

## 2. 中 · 同步请求失败后，诊断能读多久与 manager 的清理行为有冲突

设计要求 Event 过期或控制器重启后仍可从 Checkpoint 读取原因。社区 manager 在同步请求观察到 Failed 时，能把当时的状态消息传给调用方。但只要创建后的等待返回错误，它就会在返回前申请删除 Checkpoint。超时或取消时也会提交删除。关联模板由该 Checkpoint 所有。清理成功后，即使对象设置了很长的 TTL，也没有对象可供稍后查询。若等待先超时，调用方当时只能收到等待结果。[诊断约定](https://github.com/AiRanthem/agents/blob/76162455e0a87381e277dd5303d62d0d67b0cdde/workitems/7-checkpoint-retry-and-auto-pause/spec.md#后端的答复写在哪里) · [失败后的清理入口](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/sandbox-manager/infra/sandboxcr/clone.go#L670) · [取消和超时后的删除](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/sandbox-manager/infra/sandboxcr/clone.go#L757) · [已有清理测试](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/sandbox-manager/infra/sandboxcr/clone_test.go#L2884)

**复审条件。** 分别约定“API 已观察到终态”和“等待先超时或取消”时调用方收到什么、事后能查什么。若沿用现有清理，应写清对象诊断的可读期限；若要求删除后仍可查询，需要明确诊断的载体和保留期限，以及 Checkpoint、关联模板和远端快照各自的清理边界。

## 已核实的其他行为

- **终态和升级。** 旧控制器在 common control 处理终态时返回普通错误。候选应用标签 `agent-sandbox-controller-v0.6.7-release.4` 虽能停止该错误，但它的现有用例明确要求把进入 common control 的 Succeeded filesystem 对象改为 Failed 并设置新的完成时间。工作项所列候选组件 `v0.6.8-release.1` 的镜像记录对应的源码也有此行为。社区快照列表过滤掉非 Succeeded 对象。v3 要求保留原结果并选择修订镜像，有直接依据。目标集群能否采用临时缓解版本，仍取决于实际镜像、存量控制模式、内容类型及恢复引用。[版本依据](https://github.com/AiRanthem/agents/blob/76162455e0a87381e277dd5303d62d0d67b0cdde/workitems/7-checkpoint-retry-and-auto-pause/context.md#版本对应关系) · [列表过滤](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/sandbox-manager/infra/sandboxcr/infra.go#L465)
- **TTL 和删除。** 模式注解优先。没有注解且原 Pod 已消失时会走 common control。ACS 以原完成时间计算 TTL，在 TTL 到期时申请删除，有后端 ID 时通过 finalizer 清理。common control 对没有收尾工作的终态可以结束本轮。验收时应分别观察旧终态停止无效重试、新快照继续推进、ACS 对象按原完成时间回收。现有材料不足以指定应人工删除的现场对象。[终态保留与回收约定](https://github.com/AiRanthem/agents/blob/76162455e0a87381e277dd5303d62d0d67b0cdde/workitems/7-checkpoint-retry-and-auto-pause/spec.md#已有快照的处理)
- **403 和源身份。** 创建路径可以从 SDK 错误取得结构化 HTTP 状态，支持仅凭已核实的 403 进入短重试。将首次拒绝、最初的 Pod UID、实例、创建参数和重试进度持久化，可以跨重启遵守 30 秒窗口、5 秒间隔及最多再试 5 次的约定。同名新 Pod 不应承接原创建。已有后端 ID 时可直接追踪；只有在确认自动休眠释放了同一个 Pod 时，失败消息才能归因于休眠。[用户决定](https://github.com/AiRanthem/agents/blob/76162455e0a87381e277dd5303d62d0d67b0cdde/workitems/7-checkpoint-retry-and-auto-pause/decision.md) · [可观察结果](https://github.com/AiRanthem/agents/blob/76162455e0a87381e277dd5303d62d0d67b0cdde/workitems/7-checkpoint-retry-and-auto-pause/spec.md#自动休眠与快照各自的结果)
- **调用方和休眠。** manager 的等待逻辑读取 Checkpoint 的失败消息，快照 API 将错误文本返回。休眠控制器按 Sandbox 所有权及内容类型选择自己依赖的 Checkpoint，可把其失败原因写入 Sandbox condition。两条路径可分别报告结果，独立用户快照无需推迟休眠。[快照等待](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/cache/tasks.go#L133) · [快照 API](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/servers/e2b/snapshot.go#L77) · [休眠失败消息](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandbox/core/checkpoint.go#L166) · [所有权筛选](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandbox/core/checkpoint.go#L429)

## 评审范围

2026-11-30，Codex 本次独立评审会话主审，未参与 v1 至 v3 设计或修订。`acs` 专项复核创建身份与未知结果，`lifecycle` 专项取证终态、TTL 和删除。主审核对关键路径并作出上述结论。输入为项目提交 `76162455e0a87381e277dd5303d62d0d67b0cdde` 的[需求](https://github.com/AiRanthem/agents/blob/76162455e0a87381e277dd5303d62d0d67b0cdde/workitems/7-checkpoint-retry-and-auto-pause/requirement.md)、[设计 v3](https://github.com/AiRanthem/agents/blob/76162455e0a87381e277dd5303d62d0d67b0cdde/workitems/7-checkpoint-retry-and-auto-pause/spec.md)、[决定](https://github.com/AiRanthem/agents/blob/76162455e0a87381e277dd5303d62d0d67b0cdde/workitems/7-checkpoint-retry-and-auto-pause/decision.md)和[现场排查记录](https://github.com/AiRanthem/agents/blob/76162455e0a87381e277dd5303d62d0d67b0cdde/workitems/7-checkpoint-retry-and-auto-pause/context.md)。用户确认的是 `c4fcdf2` 的完整设计，后续提交只更新设计末尾的审批和阶段说明。

本次为源码、SDK 接口、组件镜像记录和既有测试断言的静态核验。社区基线为 `02fe6e264c941e9138a74d1262dc7c3d1398cfb1`。未执行测试或现场升级、存量盘点、ACS 调用及端到端验证。社区基线含 API 与 manager，组件控制器的源码交付路径仍需在建立开发分支前落实。实质修订后复审上述两项及其影响范围。
