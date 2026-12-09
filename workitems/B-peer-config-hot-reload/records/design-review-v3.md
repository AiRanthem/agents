# 工作项 B 独立增量设计评审 v3

- 评审对象：`workitems/B-peer-config-hot-reload/spec.md` v3，sha256 `6b082d8fbefe4e744f7489cb1d7b7d9e833f814348ae7dbd790e280f1afff393`
- 需求：`workitems/B-peer-config-hot-reload/requirement.md`，sha256 `2612f067db878be36fd8fb841d8390a208e754799e314f5ad7be1cc4a044bedd`
- 源码基线：`8f3a338d25aedc7ab8fe362ad15e5086328234b6`；编排基线：`e3349f77a8f1bb9506ee178cb4520add0a2501ba`
- 项目候选提交：`38691a9`
- 评审者：Qoder 独立评审子代理（general-purpose，2026-12-09 独立评审会话）。该上下文未参与本设计任何版本的编写或修订。评审者与作者同属一个模型家族，本记录不声称跨模型评审。
- 评审方式：只读增量评审。未执行构建、测试或运行时验证。

## 结论

**Design changes required**

阻塞项为 H1。M1 按共享判据应在 Pass 前修正。L1 至 L4 为低优先级。N1 的修复成立。

## 发现

### H1 — High｜本次引入｜三个新键的渲染条件未确定，按字面执行会静默开启已关闭的 peer 保护

设计章节：`spec.md` 的线上编排与键语义。

设计写「把三个新键渲染进共享 config secret」，没有写与 `peerMemberlistEnabled`、`peerMTLSEnabled` 两个开关的关系；同一节还要求去掉权限上按两个开关的条件。按字面实现就是无条件渲染。

触发场景一（升级）：部署曾经开启过 peer 保护，之后把两个开关关掉。`templates/peer-key-secret.yaml` 只在 Secret 已存在或开关为真时创建 Secret，并带 `helm.sh/resource-policy: keep`，所以旧 Secret 仍在。config secret 出现 `PEER_KEY_SECRET` 后，键语义规定「键存在且非空：生效值是该引用，覆盖 flag 与环境变量」，三个组件因此加载密钥并启用 gossip 加密。peer mTLS 同理。

触发场景二（全新安装）：两个开关为假，peer key Secret 不存在。三个组件对不存在的 Secret 得到可重试失败，观察器持续重排，持续输出错误日志与指标。

后果：场景一违背 chart 自己写明的意图「Each protection stays off for new installations and upgrades」，是安全相关的范围变化，且与操作者的显式关闭相反。场景二在默认配置上产生永久噪声。

证据：

- `values.yaml:24-26`：两个开关默认 `false`，注释写明对新安装与升级都保持关闭。
- `templates/peer-key-secret.yaml`：`{{- if or $existing .Values.sandboxManager.peerMemberlistEnabled }}`，带 `helm.sh/resource-policy: keep`。
- `templates/_peer_security.tpl:8-17`：三个引用是固定值，与开关无关。
- `templates/sandbox-manager.yaml:66-74` 与 `templates/sandbox-gateway.yaml:95-101`：flag 与环境变量按两个开关条件渲染。
- `templates/_runtime_config.tpl`：只渲染五个既有键。
- `agents/pkg/configreload/controller.go:75-131` 与 `:163-178`：组件返回错误时 reconcile 重新排队。

不确定性：`ack-agent-identity` 中的两个证书 Secret 在开关关闭时是否存在未核实。

需要的结果：写明三个键的渲染条件与两个开关的关系，并说明它与权限改动如何配合。

### M1 — Medium｜本次引入｜gateway 权限放宽的范围披露不完整

设计要求去掉 gateway Secret 权限上的两个开关与 `resourceNames` 条件。去掉之后 gateway 获得 `sandbox-system` 与 `ack-agent-identity` 两个 namespace 的全部 Secret `get`，config secret 所在 namespace 另有 `list` 与 `watch`。「接受的限制」只写「gateway 可以读取 config secret 所在 namespace 的其他 Secret」，没有覆盖被引用材料所在 namespace。

证据：`templates/peer-rbac.yaml` 今天按 `resourceNames` 与开关条件授权；`templates/rbac.yaml` 的 gateway ClusterRole 无 secrets；`templates/enhanced-traffic-management/00-sandbox-traffic-manager.yaml:52-53` 显示 `ack-agent-identity` 中还有不属于 peer 通道的凭据。

需要的结果：在接受的限制中写明被引用材料所在 namespace 的权限同样按 namespace 授权、不按名字收窄，并说明该权限在两个开关关闭时是否仍然授予。

### L1 — Low｜本次引入｜重新发现与既有初始发现循环的交互未写明

初始发现循环的成功判据是「任一次 Join 返回成功」，与重新发现的判据不同。密钥变更到达时初始循环可能仍在运行。设计没有写两条循环如何合并，也没有写此时适用哪个判据。结果上无害，但「持续到观察到的恢复」在这个交错下与实现不一致。

### L2 — Low｜本次引入｜`RemoveKey` 竞争的限制描述与本设计的实际流程不符

Keyring 在替换时只有两个键：`AddKey(new)` 后为 `[old, new]`，`UseKey(new)` 后为 `[new, old]`，此时 `RemoveKey(old)` 走 `append(k.keys[:1], k.keys[2:]...)`，不写入任何元素。`k.keys` 的全部赋值都在 `installKeys` 内持锁完成，`GetKeys()` 与 `GetPrimaryKey()` 也持同一把锁。因此本设计的流程不产生原地改写竞争。v1 评审的 W4 判断是对的；v3 与 `decision.md` 中「v1 的 W4 判断与此不符」的更正是错的。N7 中「设计确实调用 `RemoveKey`」成立。

证据：`memberlist@v0.5.4/keyring.go:72-127`、`:129-145`、`:147-175`；`net.go:1161`；`security.go:189`。

### L3 — Low｜本次引入｜日志规则的边界不一致

失败语义一节只禁止「材料内容与后端错误文本」，是黑名单表述；不变量一节读起来是白名单。`ParseSecretRef` 的错误内嵌原始引用值（`agents/pkg/utils/controllerutils.go:176`），按字面可以输出。另未写明 `peersecurity` 自身的校验文本（例如 `load.go:257-261` 的证书 subject、issuer、serial、有效期）是否可输出，这直接影响确定性拒绝的可诊断性。

### L4 — Low｜本次引入｜确定性拒绝 gossip 密钥变更的副本会与集群永久隔离

一个副本确定性拒绝密钥变更后保留旧密钥，其余副本只保留新密钥，双向丢包。该副本不触发重新发现（密钥变更未成功应用），peer 列表被清空后用陈旧路由对外服务并保持就绪，信号只有一次拒绝日志。恢复路径是下一次 config secret 变化被接受。

## 前两轮发现的处置结论

v1：

| 发现 | 结论 |
| --- | --- |
| F1（High） | 已解决，v2 引入重新入组，v3 补上成立的成功判据 |
| F2（High） | 已解决 |
| F3（Medium） | 已解决 |
| F4（Medium） | 已解决 |
| F5（Medium） | 部分解决，残留 H1 与 M1 |
| F6（Medium） | 已解决，落地依赖 N6 的错误类别 |
| F7（Low） | 已解决 |
| F8（Low） | 已解决 |
| F9（Low） | 已解决 |

v2：

| 发现 | 结论 |
| --- | --- |
| N1（High） | 已解决，判据成立 |
| N2（Medium） | 已解决 |
| N3（Medium） | 部分解决，残留 H1 与 M1 |
| N4（Low） | 已解决 |
| N5（Low） | 已解决 |
| N6（Low） | 已解决 |
| N7（Low） | 部分采纳：确实调用 `RemoveKey` 成立；竞争不成立，见 L2 |
| N8（Low） | 已解决 |

## N1 修复的机制核实

判据成立。逐条核对 memberlist v0.5.4 的交错：

- 双方发出的是合并前的状态。发起方先发后读（`net.go:977-1008`）；应答方先读、再发、再合并（`net.go:315-326`）。
- 第一次交换：各方把对端声称自己已死的条目交给 `suspectNode`（`state.go:1334-1339`）。本节点状态为存活时触发 `refute`（`state.go:1192-1195`），抬高 incarnation 并广播 alive（`state.go:915-941`）。对端的 alive 条目因 incarnation 不高于已记录值被忽略（`state.go:1074-1076`）。双方都不复活对方。
- 第二次交换：双方发出的 incarnation 已抬高，`aliveNode` 通过检查并把 dead 改为 alive（`state.go:1126-1141`），触发 `NotifyJoin`。
- 死亡超过 30 秒的节点已被清除出节点表（`state.go:563-585`、`util.go:106-125`），此时第一次交换就走未知节点分支，直接加为存活。
- 死亡未超过 30 秒时，refute 广播的 alive 消息仍会通过 gossip 投递（`state.go:595-608`）。
- 判据覆盖双方：每个节点各自运行到「本节点观察到对端存活」为止。
- 不需要先 Leave 成立：`hasLeft()` 阻止本节点反驳（`state.go:951-953`、`1277-1283`）；peers 只在停止路径 Leave（`agents/pkg/peers/memberlist.go:355-364`）。
- 重复 Join 安全：`Join`（`memberlist.go:270-299`）只做状态交换，peers 未设置 `config.Merge`。
- 密钥不匹配时 Join 确实失败（`net.go:1170-1200`）。
- 与 Stop 的交互安全：`Stop`（`memberlist.go:371-385`）持锁取消生命周期并等待结果。
- 「已恢复的种子不再重复 Join」与「未恢复的种子继续重试」一致。

## 覆盖说明

复用的覆盖：需求与项目指令；三个组件的 peer 现状与启动路径；`peersecurity` 的加载与校验；`configreload` 的 `Apply`、`Reconcile`、`NewWatcher`、`RunWatcher`；路由同步的有界重试与无目标跳过；线上 chart 的 peer 参数、探针与权限；社区 `config/` 的探针与权限；memberlist 的 Keyring 与加解密路径。本次在 v3 下重新核对了关键行号，未发现与前两轮记录矛盾。

本次检查的改动：v2 与 v3 的完整 diff；`decision.md`、`context.md`、`metadata.yaml` 与状态文件的 v3 记录与两个 sha256 的一致性。

确认成立的新断言：`Config.Keyring` 可由调用方预置且在 `SecretKey` 为空时原样使用；空 Keyring 与 nil Keyring 行为一致；社区仓库的权限断言成立；线上 manager 探针打在 8080 的 `/health`；7790 无端口冲突；`HealthAPI` 为 `/healthz`；引用值需要 trim；`peersecurity` 需要新增错误类别；`RemoveKey` 在两键流程中不改写共享数组。

未核实的假设：agent-sandbox-controller 的 KDM 部署模板与权限；`ack-agent-identity` 中的证书 Secret 在两个开关关闭时是否存在；未执行任何构建、测试或运行时验证；未刷新上游 `master`。

未决的关键问题：H1 的渲染条件需要作者或用户决定；M1 的权限范围与披露需要决定。

未发现新的可删除机制。

## 独立性声明

本次评审会话没有参与本设计 v1、v2 或 v3 的编写或任何修订，只读取文件与 git 对象，没有写入、修改、提交或推送，没有创建分支或 worktree，没有派生子代理。前两轮评审报告由另外的独立评审会话出具；本轮复用其覆盖，每条结论独立判断。
