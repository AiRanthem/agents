# 工作项 B 独立增量设计评审 v2

- 评审对象：`workitems/B-peer-config-hot-reload/spec.md` v2，sha256 `01885a739552922507df35e935498579a4cde4048684cf1333e9053e4eb58fad`
- 需求：`workitems/B-peer-config-hot-reload/requirement.md`，sha256 `2612f067db878be36fd8fb841d8390a208e754799e314f5ad7be1cc4a044bedd`
- 源码基线：`8f3a338d25aedc7ab8fe362ad15e5086328234b6`；编排基线：`e3349f77a8f1bb9506ee178cb4520add0a2501ba`
- 项目候选提交：`e8f65f7`
- 评审者：Qoder 独立评审子代理（general-purpose，2026-12-08 独立评审会话）。该上下文未参与本设计任何版本的编写或修订。评审者与作者同属一个模型家族，本记录不声称跨模型评审。
- 评审方式：只读增量评审，复用 v1 覆盖并独立判断。未执行构建、测试或运行时验证。

## 结论

**Design changes required**

阻塞项为 N1。N2 与 N3 按共享判据应在 Pass 前修正。N4 至 N8 为低优先级。

## 发现

### N1 — High｜本次引入（F1 修复不完整）｜重新 Join 不保证被标记为 dead 的节点恢复入组

设计章节：`spec.md` v2 的 gossip 密钥在线行为与可观察示例。

机制核实：

- `Join` 的成功计数只表示一次状态交换完成，与成员状态无关（memberlist `memberlist.go:270-299`）。
- `mergeState` 把远端的 `StateAlive` 交给 `aliveNode`，把 `StateDead` 与 `StateSuspect` 交给 `suspectNode`（`state.go:1314-1340`）。
- `aliveNode` 在 `a.Incarnation <= state.Incarnation && !isLocalNode && !updatesNode` 时直接返回；地址不变时 `updatesNode` 为 false（`state.go:1040-1078`）。
- 节点自身 incarnation 只由 `refute` 抬高，而 `refute` 只在处理针对本节点的怀疑或死亡消息时触发（`state.go:1192-1195`、`1277-1283`）。初始值为 1（`memberlist.go:464-471`）。
- `pushPullNode` 先发送本地状态，再合并远端状态（`state.go` 的 `pushPullNode`）。因此一次交换里双方发出的都是反驳前的 incarnation，谁也复活不了谁。恢复需要第二次交换，且必须发生在双方反驳之后。
- 现有 `tryJoin` 在任意一个种子 Join 成功后返回 true（`pkg/peers/memberlist.go:277-291`），`runLifecycle` 随即停止（`memberlist.go:223-241`）。所以每个节点每次密钥变更对每个对端最多做一次交换。
- 死亡超过 `GossipToTheDeadTime`（默认 30 秒，`config.go:324`）的节点没有其他消息通道：探测跳过已死节点（`state.go:259-261`），状态交换只选存活节点（`state.go:648-655`），gossip 排除死亡超过 30 秒的节点（`state.go:596-608`）。

触发场景：两个副本同时收到同一个 config secret 变更，两个重新 Join 周期重叠，双方互相标记 dead 已远超 30 秒。两个周期都报告成功并停止发现，双方各自反驳，alive 广播留在队列里，双方都没有存活对端可以投递。结果是永久互相 dead。三个及以上节点时，某个节点的周期只在部分种子上成功就停止，能否恢复取决于是否有第三方中继。

后果：副本的 `GetPeers()` 继续为空或不完整，路由同步走「无刷新目标」分支，继续对外服务并保持就绪；路由缺失时 gateway 直接返回 502。这推翻 v2 的断言与可观察示例，也推翻需求验收第 1 条的「在运行中生效，不需要重启」。恢复只能靠下一次 config secret 变更或重启。

设计声明的「重新 Join 失败按现有重试间隔继续」不覆盖这个情形：Join 报告成功，重试不会触发。

需要的结果：设计必须给出重新 Join 的成功判据，并说明达不到时的保证与可观察信号。

补充核实（评审后由作者复核）：`suspectNode` 在本节点状态为存活时对本节点触发 `refute`；`refute` 抬高 incarnation 并广播 alive。因此第二次交换可以复活对端，前提是重新发现持续到观察到的恢复。

### N2 — Medium｜本次引入｜gossip 密钥分区窗口内丢失的路由不会回填

设计章节：`spec.md` v2 的 gossip 密钥在线行为、可观察示例与接受的限制。

触发：gossip 密钥不一致持续超过怀疑超时的场景，也就是设计的主要动机。

后果：重新入组后没有任何回填。路由同步只在沙箱事件时触发（`pkg/sandbox-manager/api.go:367,460`、`pkg/sandbox-gateway/wake/wake.go:218`、`pkg/controller/controllers.go:47`），`pkg/sandboxroute` 下没有周期性全量同步。该副本对分区期间新增或变更的沙箱继续返回 502，直到每个沙箱各自产生下一次事件。设计在 mTLS 重建窗口上已经披露同一性质，但 gossip 密钥分区的窗口没有上界。

需要的结果：把这条限制写进接受的限制，并修正可观察示例。

### N3 — Medium｜归因未决（本次分配的线上编排义务）｜线上清单遗漏权限与 config secret 键

设计章节：`spec.md` v2 的权限与编排。

问题：

1. 设计断言「agent-sandbox-controller 与 sandbox-manager 现有权限已满足」。本地唯一相关证据是 `ack-components/addons/ack-agent-sandbox-controller/main/v0.6.9-release.1/CONFIGURATION.md:3`，它把目标 Secret 的 get/list/watch Role 绑定到托管 API 身份 `system:sandbox-api`，不是 controller 身份。controller 的部署模板与权限在 KDM meta-cluster，本地不可见。
2. 引用是自由的 `namespace/name`（`pkg/utils/controllerutils.go:168-186`），但线上 chart 只能预置两个 namespace（`templates/peer-rbac.yaml`），且今天按 `resourceNames` 精确限定并以 `peerMTLSEnabled` 为条件。
3. 线上清单没有说明三个新键如何进入 chart 渲染的 Secret（`templates/_runtime_config.tpl` 只渲染五个键）。

后果：controller 的 peer Dispatcher 可能在权限缺失时永久空转（`pkg/configreload/controller.go:223-242` 每秒重建观察器），线上功能静默不生效。引用指向未预置 namespace 时得到永久可重试失败，而日志按设计只输出固定类别，运维无法定位。

需要的结果：补上 controller 的线上权限核实或授权；写明被引用材料必须位于已获授权的 namespace 及其失败表现；写明三个新键进入线上 Secret 的方式。

### N4 — Low｜本次引入｜待用状态与 `Accepted` 的既有契约不一致

`pkg/configreload/types.go:22-27` 把 `Accepted` 定义为「效果已发布并验证之后才返回，确认不早于发布，之后没有收敛窗口」。v2 在 gossip 密钥与 mTLS 两处要求记录待用状态并确认，但没有说明待用状态如何满足该契约。

### N5 — Low｜本次引入｜生效值方案没有说明引用值是否去除首尾空白

`pkg/utils/controllerutils.go:168-186` 的 `ParseSecretRef` 不做 trim，`IsDNS1123Subdomain` 会拒绝带换行的名字。现有解析器正是为此对部分键做 trim（`cmd/sandbox-manager/secretconfig.go:41-58`）。Secret 数据里常见的尾随换行会让引用被判成格式非法的确定性拒绝。

### N6 — Low｜本次引入｜分类需要 `peersecurity` 暴露错误类别

`pkg/peersecurity/load.go` 与 `inputs.go` 的所有失败都是 `fmt.Errorf`，没有类型化错误。只有「Secret 不存在」能通过 `apierrors.IsNotFound` 穿透包装区分；「数据键缺失或为空」（`load.go:180-186`）、「密钥长度不符」（`load.go:104-114`）、「证书校验失败」（`load.go:118-169`）、「引用未成对」（`inputs.go:55-69`）必须新增错误类别或按文本匹配。

另有一个未覆盖的情形：`inputs.go:59-61` 的「peer allowed client CNs require peer TLS」。当 flag 或环境变量设置了允许的客户端身份列表，而 config secret 把两个 TLS 键置空时，生效值合并后校验会失败，设计没有给出分类。线上与社区编排都没有设置该值，影响有限。

### N7 — Low｜本次引入｜v1 的 W4 判断有误，本设计确实需要 `RemoveKey`

`memberlist/keyring.go:116-129` 的 `RemoveKey` 对非首位键做原地切片改写；`net.go:402` 与 `net.go:1161` 先取切片再在锁外遍历。设计要求「让 Keyring 只保留新密钥」，唯一途径是 `AddKey` + `UseKey` + `RemoveKey`，因此确实触发该路径。v1 的 W4 写「本设计的单密钥替换流程不触发该路径」，与设计文本不符。实际影响是切换窗口内可能丢一个 gossip 包或用错一次密钥尝试。

### N8 — Low｜本次引入｜待用状态与 `SetSecretKey` 的既有前置条件冲突

`pkg/peers/memberlist.go:111-119` 的 `SetSecretKey` 必须在 `Start` 之前调用且不持锁；`Start` 在持 `m.mu` 时读 `m.secretKey`（`memberlist.go:134-209`）。peer Dispatcher 与 `Start` 在不同 goroutine，会并发写读，可能出现撕裂读，进程以错误或空的 gossip 密钥启动。

## v1 发现的处置结论

| 发现 | 结论 | 说明 |
| --- | --- | --- |
| F1（High） | 部分解决 | 方向正确，但成功判据不成立，见 N1，阻塞 |
| F2（High） | 已解决 | 生效值方案在解析边界可表达；E2B 与 Redis 用独立解析与 Dispatcher，语义不变。残留 N5 |
| F3（Medium） | 已解决 | 三个组件的 flag/env 加载失败路径核实一致；`requirement.md` 验收第 2、3 条不冲突 |
| F4（Medium） | 已解决 | 状态与信号已写明；重试可由 `Reload` 返回错误驱动。措辞上未把重建失败列入可重试清单，不阻塞 |
| F5（Medium） | 部分解决 | 清单已具体化，但遗漏见 N3 |
| F6（Medium） | 部分解决 | 分类规则与 `peersecurity` 的失败点对应；落地需要错误类别，且漏了一个组合情形，见 N6 |
| F7（Low，机械修正） | 已解决 | `/healthz` 与 `pkg/sandbox-gateway/server/server.go:49` 一致；7790 无端口冲突 |
| F8（Low） | 已解决（mTLS 窗口） | 同一根因在 gossip 密钥窗口未披露，见 N2 |
| F9（Low） | 已解决 | 原子发布、在途请求、旧客户端空闲连接与停止路径均已写明 |
| v1 未决问题（mTLS 引用在监听未建立时到达） | 已解决 | 残留 N4 |

## 覆盖说明

复用的 v1 覆盖：需求与项目指令；三个组件的 peer 现状与启动路径；`peersecurity` 的加载与校验；`configreload` 的 `Apply`、`Reconcile`、`NewWatcher`、`RunWatcher`；路由同步的有界重试与无目标跳过；线上 chart 的 peer 参数、探针与权限；社区 `config/` 的探针与权限；memberlist 的 Keyring 与加解密路径。本次在 v2 下重新核对了关键行号，未发现与 v1 记录矛盾。

本次检查的改动：v1 与 v2 的完整 diff；`requirement.md` 的验收措辞；`decision.md` 与 `context.md` 的 v2 记录；`metadata.yaml` 与状态文件的一致性；两个 sha256。

确认成立的新断言：memberlist 加密按包读取 Keyring，运行中换密钥可行；空 Keyring 与 nil Keyring 行为一致；`Join` 在密钥不匹配时确实失败；重新 Join 不需要先 `Leave`，且 `Leave` 会因 `hasLeft()` 阻止本节点反驳与重新入组；重复 Join 安全；线上 gateway 的 liveness 探针打 7788，不涉及 peer 监听；线上 manager 探针打在 8080 的 `/health`；社区 manager 探针打在 7789；社区 gateway ClusterRole 无 secrets 权限；7790 无端口冲突。

受影响的交互：重新 Join 与既有发现循环、Stop、进程退出；密钥切换与路由同步；mTLS 重建与就绪探针；生效值合并与 E2B/Redis Dispatcher；peer 监听重建与 memberlist 端口；peer 引用与权限。

未核实的假设：agent-sandbox-controller 的 KDM 部署模板与权限（已知证据缺口）；未执行任何构建、测试或运行时验证；未刷新上游 `master`；memberlist 的并发交错结论来自源码阅读，未做运行时复现。

未决的关键问题：N1 的成功判据需要作者或用户决定；N3 的 controller 权限需要平台侧证据。

未发现可删除的机制。独立 Dispatcher 必需；两个组件对应两种独立失败模式；7790 明文监听保留了 `/readyz` 的真实语义。范围与用户决定逐条一致。

## 独立性声明

本次评审会话没有参与本设计 v1 或 v2 的编写或任何修订，只读取文件与 git 对象，没有写入、修改、提交或推送，没有创建分支或 worktree，没有派生子代理。v1 评审报告由另一个独立评审会话出具；本轮复用其覆盖，但每条结论独立判断。
