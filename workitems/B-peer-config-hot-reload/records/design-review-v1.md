# 工作项 B 独立设计评审 v1

- 评审对象：`workitems/B-peer-config-hot-reload/spec.md`，sha256 `24f90016dc50859bda2d31629ae16ac6505a831eecca8253a8aa2da1b2df4d7d`
- 需求：`workitems/B-peer-config-hot-reload/requirement.md`，sha256 `dee8d5488e94b76b7b585dd608d1146c276243291db845211875ae5ac40e1e2e`
- 源码基线：`8f3a338d25aedc7ab8fe362ad15e5086328234b6`；编排基线：`e3349f77a8f1bb9506ee178cb4520add0a2501ba`
- 项目候选提交：`3beaa55`
- 评审者：Qoder 独立评审子代理（general-purpose，2026-12-08 独立评审会话）。该上下文未参与本设计 v1 的编写或任何修订。评审者与作者同属一个模型家族，本记录不声称跨模型评审。
- 评审方式：只读。未执行构建、测试或写操作。

## 结论

**Design changes required**

阻塞项为 F1 与 F2。F3 至 F6 按共享判据应在 Pass 前修正。F7 为机械修正。F8 与 F9 为低优先级。

## 发现

### F1 — High｜本次引入｜gossip 密钥在线切换的「自愈」断言不成立

设计章节：`spec.md` 的 gossip 密钥在线行为与接受的限制。

触发：任一副本完成密钥切换的时间晚于首次探测失败约 2 秒（节点数不超过 3 时）。节点数为 6 时窗口约 2 至 12 秒。可达路径包括设计自己允许的「被引用的 Secret 不存在或读取失败：可重试失败」、RBAC 尚未生效、滚动升级中副本重启、观察器重连。

后果：互相标记为 dead 之后不会恢复。落后的副本 `GetPeers()` 只返回存活节点，`SyncRouteWithPeers` 因此走「无刷新目标」分支。该副本既不发布也不接收路由，继续对外服务并保持就绪，用陈旧路由表返回找不到沙箱。恢复只能靠重启。这推翻了设计中「全部副本读到同一个 config secret 后自愈」的断言，以及「不需要重启」的核心承诺。

证据：

- `pkg/peers/memberlist.go:223-241`：`runLifecycle` 在 `tryJoin` 成功后停止发现与重新 Join。
- memberlist v0.5.4 `state.go:259-260`：`probe()` 跳过已死或已离开的节点。
- `state.go:648-651`：`pushPull()` 只选存活节点。
- `state.go:590-608`：`gossip()` 排除死亡超过 `GossipToTheDeadTime`（30 秒）的节点。
- `util.go:69-74`：`suspicionTimeout(4, n, 500ms)` 在节点数不超过 3 时为 2 秒。peers 覆盖 `ProbeInterval` 与 `SuspicionMult`（`pkg/peers/memberlist.go:43,51,179-184`）。
- `config.go:300-345`：`GossipVerifyIncoming` 与 `GossipVerifyOutgoing` 默认开启；`net.go:399-402` 入站解密失败即丢包。
- `pkg/peers/memberlist.go:388-406`：`GetPeers()` 只返回存活成员。
- `pkg/sandboxroute/refresh/outbound.go:141-155`：无目标时跳过同步。
- `pkg/sandbox-gateway/filter/filter.go:124-127,381` 与 `pkg/proxy/ext_proc.go:125-128`：路由缺失时直接返回错误。

补充核实（评审后由作者复核）：`state.go` 的 `aliveNode` 可以把死节点改回存活，但要求收到更高 incarnation 的 alive 消息；在探测跳过、pushPull 只选存活、gossip 排除死亡节点的条件下，没有路径会产生该消息。

需要的结果：设计必须给出收敛保障，或把「超过 memberlist 怀疑超时即需要重启」写成明确限制并给出可观察信号。

### F2 — High｜本次引入｜三态键语义在选定的解析边界上不可表达

设计章节：键语义一节。

触发：实现按字面把空字符串当作「键存在但为空，即显式关闭」。

后果：任何未配置 peer 键的既有部署会在升级后静默关闭 gossip 加密与 peer mTLS。线上 sandbox-manager 已经带 `--secret-config=sandbox-system/ack-sandbox-manager-runtime-config`，该 Secret 目前不含 peer 键。这是安全降级。

证据：

- `pkg/configreload/controller.go:75-90`：`Apply` 对组件声明的每个键无条件取 `values[key]`，缺失键得到零值空字符串。
- `pkg/configreload/controller.go:163-178`：`Reconcile` 把解析结果直接传给 `Apply`。
- 解析签名是 `func(map[string][]byte) (map[string]string, error)`；`Component.Reload` 只收到 `map[string]string`（`controller.go:43-50`）。

因此「键缺失」与「键存在但为空」在组件回调里是同一个输入。需要的结果：设计写明解析边界的编码约定，说明组件收到的是生效值还是原始值，以及该约定不改变 E2B 与 Redis Dispatcher 的现有语义。

### F3 — Medium｜本次引入｜「不门禁启动」与「未配置时行为与现状一致」在 flag/env 路径上冲突

触发：flag 或环境变量指向的 Secret 缺失、密钥不是 32 字节、证书过期或未成对。

后果：两条已批准的不变量不能同时按字面成立。若实现按「不门禁」字面执行，配置错误的副本会以明文 peer HTTP 与明文 gossip 启动。

证据：今天 flag 与环境变量的 peer 材料加载失败会终止启动。

- `pkg/sandbox-manager/core.go:505-534` 的 `applyPeerSecurity` 返回错误，经 `core.go:468-490` 与 `core.go:441-447` 终止启动；`core.go:442-443` 的注释说明这是有意的。
- `cmd/agent-sandbox-controller/main.go:441-451`：`os.Exit(1)`。
- `pkg/sandbox-gateway/server/server.go:286-297` 返回错误，经 `cmd/sandbox-gateway/main.go:105-107` 退出。

需要的结果：明确写出「flag 与环境变量的启动加载保持今天的 fail-fast；不门禁只适用于 config secret 提供的引用」。`requirement.md` 的验收第 3 条措辞需要同步。

### F4 — Medium｜本次引入｜重建 peer 监听失败后进程没有 peer 监听，也没有信号

触发：启用或关闭 mTLS 时旧监听已关闭，重新绑定同一端口失败。

后果：该节点静默丢路由，对外仍就绪。gateway 的就绪探针已移到 7790，manager 的探针在 8080，Kubernetes 不会再发现 peer 监听缺失。路由同步没有持久重试，仓库内也没有周期性全量路由同步。

证据：`pkg/proxy/server.go:124-139` 与 `pkg/sandbox-gateway/server/server.go:262-322` 都在启动路径一次性绑定监听，重建必须先关后开；`pkg/sandboxroute/refresh/outbound.go:43-47,196-215` 的重试预算是有界的。

需要的结果：设计写明重建失败期间节点的状态与至少一条可观察信号。

### F5 — Medium｜本次引入｜线上编排的必需改动未列举

设计声明线上与社区必须同批更新，但编排一节只覆盖社区 `config/`。

线上需要但设计未列举：

- gateway 就绪探针与 scheme：`templates/sandbox-gateway.yaml:136-138`，`values.yaml:298,318,321`。
- gateway 新增 config secret 环境变量：`templates/sandbox-gateway.yaml:95-101` 目前只渲染 peer 环境变量。
- gateway 新增 secrets 权限：`templates/rbac.yaml:73-101` 的 gateway ClusterRole 无 secrets；`templates/peer-rbac.yaml` 只有按 `resourceNames` 的 `get`，且以两个 peer 开关为条件。
- controller 新增 `--secret-config`：`cmd/agent-sandbox-controller/main.go` 无该参数；部署模板在 KDM meta-cluster，本地只有 `configs/` 与 `CONFIGURATION.md`。

需要的结果：设计列出线上编排的必需改动，或把线上编排明确记为范围外并落到独立工作项。

### F6 — Medium｜本次引入｜材料校验失败的分类不完整

触发：被引用的 Secret 存在，但数据键缺失或为空。cert-manager 或运维先建空 Secret 再填内容是常见时序。

后果：被判成确定性拒绝后停止重试。`pkg/configreload/types.go:29-33` 的 `Rejected` 不置 pending；`controller.go:103-124` 的 `Apply` 也不返回错误，reconcile 不重新排队。

证据：`pkg/peersecurity/load.go:180-186` 的 `requiredSecretData` 在数据键缺失或为空时返回错误；`load.go:104-114` 单独区分密钥长度；`load.go:87-100` 把读取错误包装成固定前缀。

需要的结果：给出明确分类规则，至少覆盖「数据键缺失或为空」与「被引用 Secret 不存在」。

### F7 — Low｜本次引入｜机械修正：gateway 健康路径写成 `/health`，实际是 `/healthz`

证据：`pkg/sandbox-gateway/server/server.go:49` 的 `HealthAPI` 为 `/healthz`，`server.go:50` 的 `ReadyAPI` 为 `/readyz`；线上 `values.yaml:318` 的注释同样写 `/healthz`。manager 的 `/health` 在 8080（`pkg/servers/e2b/routes.go:117-120`），无需修改。

目的地唯一确定，按判据属机械修正，不阻塞 Pass。

### F8 — Low｜已接受限制但描述不足｜重建窗口内丢失的路由更新不会自愈

路由同步只在沙箱事件时触发（`pkg/sandbox-manager/api.go:367,460`；`pkg/sandbox-gateway/wake/wake.go:218`）。路由缺失时 gateway 直接返回错误，没有回源兜底。设计写「可能丢失」，实际是「在该沙箱下一次事件之前一直缺失」。用户已批准在线重建，属已接受限制；建议把持久性写进限制描述。

### F9 — Low｜实施提醒｜出站客户端快照的并发发布

`pkg/proxy/server.go:82-83,110-118` 的 `peerServerTLS` 与 `peerOutbound` 是无同步字段，`pkg/proxy/routes.go:51-52` 直接读取。gateway 侧用读写锁保护全局。设计已给出契约，发布机制属实现选择，不构成设计缺陷。实现评审时确认三点：发布是原子的；旧客户端在在途请求完成后才关闭空闲连接；停止路径关闭的是当前客户端。

## 既有问题的警告

- **W1**：`pkg/peers/memberlist.go:223-241` 的发现循环在首次 Join 成功后不再重试。基线行为，本设计把它变成决定性因素。
- **W2**：`pkg/configreload/controller.go:223-242` 的 `RunWatcher` 在持续失败时每秒重建观察器。peer Dispatcher 会在权限缺失时永久空转。
- **W3**：`pkg/configreload/controller.go:184-218` 的 `NewWatcher` 每个进程新建一个完整的 controller-runtime Manager。peer Dispatcher 让每个进程变成两个。
- **W4**：memberlist `keyring.go:116-129` 的 `RemoveKey` 对非末位键做原地改写，与并发读者存在数据竞争。本设计的单密钥替换流程不触发该路径。

## 覆盖说明

读过的文档：需求、设计、决定、上下文、元数据、状态、项目业务指令与共享判据；核对了设计与需求的 sha256。

读过的源码：`pkg/peers`、`pkg/configreload`、`pkg/peersecurity`、`pkg/sandbox-manager`、`pkg/proxy`、`pkg/sandboxroute/refresh`、`pkg/servers/e2b`、`pkg/sandbox-gateway`、`cmd/sandbox-manager`、`cmd/agent-sandbox-controller`、`cmd/sandbox-gateway`、旧提案；memberlist v0.5.4 的 `keyring.go`、`security.go`、`memberlist.go`、`config.go`、`net.go`、`state.go`、`util.go`、`suspicion.go`。

读过的编排：`ack-components` 的 `ack-sandbox-manager/main/v0.6.15-release.1` 与 `ack-agent-sandbox-controller/main/v0.6.9-release.1/configs/default.yaml`；社区 `config/` 的 manager、gateway、gateway-runtime-mtls 与 rbac。

确认成立的设计断言：Keyring 可由调用方预置且运行中生效；不能在线关闭加密；独立 Dispatcher 必需且可行；controller 只提供出站；入站换材料不重建监听可行；manager 线上探针不涉及 peer 监听；社区 manager 探针打在 peer 监听上；社区侧 RBAC 断言成立；config secret 删除或形状无效时保持当前状态；不观察被引用的 Secret。

未核实的假设：agent-sandbox-controller 的实际部署模板在 KDM meta-cluster，本地不可见，其线上 peer 参数与权限未核实；cert-manager 轮换周期与现场证书字段未核实；未刷新上游 `master`；未执行任何构建、测试或运行时验证。

未决的关键问题：

- F1 的收敛保障方案需要用户或作者决定。
- F2 的解析边界编码约定需要设计决定。
- F3 的范围表述需要确认，且触及 `requirement.md` 的验收措辞。
- F5 的线上编排归属需要决定。
- 设计未说明 mTLS 引用在 peer 监听尚未建立时到达如何处理；设计只对 gossip 密钥写了「尚未启动时记录为待用状态」。

未发现可删除的机制。独立 Dispatcher 必需；`peer-key` 与 `peer-mtls` 拆成两个组件对应两种独立失败模式；7790 明文监听保留了 `/readyz` 的真实语义。范围与用户决定逐条一致。唯一值得记录的额外成本是每进程第二个 controller-runtime Manager。

## 独立性声明

评审者没有参与本设计 v1 的编写或任何修订，只读取文件，没有写入、修改、提交或推送，也没有创建分支或 worktree，没有派生子代理。
