# 工作项 B 独立增量设计评审 v5

- 评审对象：`workitems/B-peer-config-hot-reload/spec.md` v5，sha256 `81163f52016b489b9762951ec01962c24e727991899bdc5bbf932c11ec156b3c`
- 需求：`workitems/B-peer-config-hot-reload/requirement.md`，sha256 `2612f067db878be36fd8fb841d8390a208e754799e314f5ad7be1cc4a044bedd`
- 源码基线：`8f3a338d25aedc7ab8fe362ad15e5086328234b6`；编排基线：`e3349f77a8f1bb9506ee178cb4520add0a2501ba`
- 项目候选提交：`373b0cc`
- 评审者：Qoder 独立评审子代理（general-purpose，2026-12-09 独立评审会话）。该上下文未参与本设计任何版本的编写或修订。评审者与作者同属一个模型家族，本记录不声称跨模型评审。
- 评审方式：只读增量评审。未执行构建、测试或运行时验证。两个 sha256 已核对一致。

## 结论

**Design changes required**

阻塞项是发现 1（High）。发现 2 为 Medium，按共享判据应在 Pass 前修正。发现 3 至 5 为 Low。

## 一、发现

### 发现 1 — High｜本次引入（v5 移除 controller 的 peer 参数，F-2 只解决一半）｜controller 的线上 peer 保护条件与三个键的渲染条件不一致，永久明文配置未披露

**设计章节**：权限（`spec.md:173`）、编排·线上（`spec.md:188-189`、`191-192`）、接受的限制（`spec.md:235`）。

**触发场景**：controller 的 route sync 特性开关开启（`--peer-selector` 默认非空），而 Manager chart 的 `peerMemberlistEnabled` 与 `peerMTLSEnabled` 为假（默认值），或 Manager chart 未安装。

**机制**：

- controller 建立 peers 的条件是特性开关与 `--peer-selector`，与两个 peer 开关无关。
- 线上移除 controller 的 peer 参数后，controller 的 peer 材料只来自共享 config secret。
- 共享 config secret 只由 Manager chart 渲染，三个新键的渲染条件是两个 peer 开关。
- 因此该配置下 config secret 不含三个键，controller 也没有 peer 参数。

**后果**：controller 的 memberlist 与出站 peer HTTP 永久明文，没有加密也没有互相认证。同网段 Pod 可以注入 gossip 成员状态，并伪造 `/refresh` 响应写入路由。组件没有 fail-fast，没有重试，信号只有一次固定类别日志或完全没有。设计没有写明 controller 线上保护由哪个条件决定，也没有披露这个配置。用户批准的降级（`decision.md` v5 段）只覆盖启动窗口与确定性拒绝，不覆盖永久明文。

**证据**：

- `/Users/sophon/Workspace/OKAWorkspace/agents/cmd/agent-sandbox-controller/main.go:427`（`SandboxRouteSyncGate && peerSelector != ""` 才建立 peers）、`:211`、`:79`（默认 selector 为 `component=sandbox-manager`，非空）、`:157-159`（三个 peer 参数）、`:441-451`（今天加载失败 `os.Exit(1)`）
- `/Users/sophon/Workspace/OKAWorkspace/agents/pkg/features/features.go:113`（`SandboxRouteSync` 默认 false，可由部署打开）
- `/Users/sophon/Workspace/OKAWorkspace/ack-components/addons/ack-sandbox-manager/main/v0.6.15-release.1/charts/ack-sandbox-manager/templates/_runtime_config.tpl:13-18`（共享 config secret 只由 Manager chart 渲染）
- `/Users/sophon/Workspace/OKAWorkspace/ack-components/addons/ack-agent-sandbox-controller/main/v0.6.9-release.1/CONFIGURATION.md:13`（KDM 不读取、复制、渲染该 Secret）
- 被引用材料的存在与授权同样挂在两个开关上：`templates/peer-key-secret.yaml:3`、`dependencies.yaml:17`、`templates/peer-rbac.yaml:1,33`
- `/Users/sophon/Workspace/OKAWorkspace/agents/pkg/peersecurity/load.go:44-48`（空输入不读 Secret，直接返回明文材料）

**不确定性**：KDM 模板不可见，无法核实今天 controller 的 peer 参数是否按 route sync 条件渲染。设计自身（`spec.md:173`、`decision.md` v5 段、v4 评审 F-2）已把这一点作为前提，在该前提下本发现成立。若前提不成立，基线已是明文，则 `spec.md:173` 的授权条件也缺少依据。

**需要的结果**：写明 controller 线上 peer 保护由哪个条件决定。当前实际由 Manager chart 的两个开关决定。写明「route sync 开启而两个 peer 开关为假或 Manager chart 未安装时，controller 永久明文」，写入接受的限制并由用户决定；或让 controller 的键渲染条件与授权条件同它的启用条件一致。

### 发现 2 — Medium｜本次引入｜线上清单把 controller 的三项改动归到 `ack-components`，同批发布要求未覆盖 KDM 模板

**设计章节**：编排·线上（`spec.md:189`、`191`、`192`、`194`）、权限（`spec.md:175`）。

**触发场景**：按清单交付 `ack-components`；或 KDM 模板与镜像、chart 不同批发布。

**后果**：三项 controller 改动在 `ack-components` 内无处可改，分别是移除 peer 参数、新增 `--secret-config`、按名字授权 Secret。同批发布要求只覆盖 chart 与镜像，不覆盖第三个工件。KDM 模板先于镜像更新时，controller 以明文启动且不再 fail-fast。清单与 `spec.md:175` 的 KDM 披露互相矛盾。

**证据**：

- `/Users/sophon/Workspace/OKAWorkspace/ack-components/addons/ack-agent-sandbox-controller/main/v0.6.9-release.1/component.yaml:18-24`（`manifests: type: kdm, location: meta-cluster`）
- 该目录只有 `configs/default.yaml`、`CONFIGURATION.md`、`config_schema.json`、`dependencies.yaml`、`component.yaml`，没有部署模板与 RBAC

**不确定性**：KDM 模板内容不可见。

**需要的结果**：把这三项标注为 KDM meta-cluster 模板改动，并把 KDM 模板纳入同批发布要求。

### 发现 3 — Low｜本次引入｜接受的限制遗漏可重试失败导致的持续明文

**设计章节**：启动门禁（`spec.md:103`）、接受的限制（`spec.md:235`）、可观察示例（`spec.md:211`）。

**触发场景**：开关为真，config secret 已被观察到，但被引用的 Secret 不存在、读取失败（含无权限）或数据键缺失或为空。

**后果**：组件保持明文并按退避重试。读者按「直到观察到 config secret」理解，会以为保护已经开启。v4 的对应句子（「被引用 Secret 缺失或无效时组件持续以明文运行并重试」）在 v5 中被整句删除，只留确定性拒绝。

**证据**：

- `/Users/sophon/Workspace/OKAWorkspace/agents/pkg/configreload/controller.go:94-101`（可重试失败置 pending 并返回错误，触发重排）、`:116-117`（`Rejected` 不重排）
- `/Users/sophon/Workspace/OKAWorkspace/agents/pkg/peersecurity/load.go:87-100`（读取失败）、`:180-186`（数据键缺失或为空）

**需要的结果**：在接受的限制中补回可重试失败时的持续明文与重试。

### 发现 4 — Low｜本次引入｜残余权限披露与仓库现状不符，controller 的按名字授权是新增还是收窄未写明

**设计章节**：接受的限制（`spec.md:238`）、权限（`spec.md:171`）。

**后果**：披露对线上 manager 高估（写成集群级，实际是 release namespace 级 Role 加 `ack-agent-identity` 的条件 Role），对社区 controller 低估（写成只读那一个 config secret，实际有集群级 `get`/`list` 与 `sandbox-system` 的全动词 Role）。若实现按「权限只覆盖那一个 Secret」收窄社区 controller 的 Role，会破坏它对 `e2b-key-store` 等 Secret 的现有管理。

**证据**：

- 线上 manager：`/Users/sophon/Workspace/OKAWorkspace/ack-components/addons/ack-sandbox-manager/main/v0.6.15-release.1/charts/ack-sandbox-manager/templates/rbac.yaml:7-25`（ClusterRole 无 secrets）、`:27-37`（release namespace 的 Role）、`templates/peer-rbac.yaml:33-67`（`ack-agent-identity` 的条件 Role）
- 社区 manager：`/Users/sophon/Workspace/OKAWorkspace/agents/config/sandbox-manager/rbac.yaml:30-32`（ClusterRole 含 secrets `get`/`list`/`watch`）
- 社区 controller：`/Users/sophon/Workspace/OKAWorkspace/agents/config/rbac/role.yaml:47-53`（ClusterRole secrets `get`/`list`）、`:177-195`（`sandbox-system` Role 含 `create`/`delete`/`patch`/`update`）

**需要的结果**：分别写明线上与社区的残余权限。写明 controller 的按名字授权是新增，不收窄现有 Role。

### 发现 5 — Low｜本次引入｜两个 peer 开关的新描述不完整

**设计章节**：编排·线上（`spec.md:193`）。

**后果**：描述只写「决定是否渲染三个键，不再决定是否渲染参数」。操作者可能认为打开开关即获得保护，而实际启动仍为明文。开关仍决定被引用材料的授权、peer key Secret 的创建与 `ack-agent-identity` 依赖。`NOTES.txt` 仍把它们描述为启用加密与 mTLS，未列入更新清单。

**证据**：`templates/peer-rbac.yaml:1,33`、`templates/peer-key-secret.yaml:3`、`dependencies.yaml:17`、`templates/NOTES.txt:25-32`（均在 `/Users/sophon/Workspace/OKAWorkspace/ack-components/addons/ack-sandbox-manager/main/v0.6.15-release.1/charts/ack-sandbox-manager/` 下）。

**需要的结果**：描述中写明开关仍决定被引用材料的授权、peer key Secret 的创建与 `ack-agent-identity` 依赖，并写明开关为真时保护取决于 config secret 被观察到。把 `NOTES.txt` 列入更新清单。

### 记录警告（不是设计发现）

`workitems/B-peer-config-hot-reload/metadata.yaml` 与 `.project/state/B-peer-config-hot-reload.yaml` 已预先登记 v5 评审的 `reviewer`、`reviewed_at` 与 `report`，其中 `report` 指向 v4 报告。该登记不是独立评审，应由项目操作者更正。

## 二、前四轮发现的处置结论

### v1（F1–F9、W1–W4）

| 发现 | 结论 | 说明 |
| --- | --- | --- |
| F1（High） | 已解决 | v2 引入重新入组，v3 补上成立的成功判据，v5 的 F-5 关闭最后一个交错 |
| F2（High） | 已解决 | 解析层输出生效值，组件只看生效值 |
| F3（Medium） | 已解决 | flag 与环境变量保持 fail-fast，不门禁只适用于 config secret |
| F4（Medium） | 已解决 | 重建失败的状态、信号与退避重试已写明 |
| F5（Medium） | 部分解决 | 线上清单仍把 controller 的改动归到错误的仓库，见发现 2 |
| F6（Medium） | 已解决 | 分类规则与 `peersecurity` 失败点对应，落地依赖 N6 |
| F7（Low） | 已解决 | `/healthz` 与 `pkg/sandbox-gateway/server/server.go:49` 一致 |
| F8（Low） | 已解决 | 重建窗口与 gossip 分区窗口的路由丢失都已披露 |
| F9（Low） | 已解决 | 原子发布、在途请求、空闲连接与停止路径已写明 |
| W1–W4 | 既有警告 | W1 的发现循环停止、W2 的观察器重建、W3 的每进程第二个 controller-runtime Manager 仍存在；W4 的 `RemoveKey` 原地改写由 v5 的两键不变量避开 |

### v2（N1–N8）

| 发现 | 结论 | 说明 |
| --- | --- | --- |
| N1（High） | 已解决 | 判据成立，v5 的 F-5 覆盖初始发现交错 |
| N2（Medium） | 已解决 | 已写入接受的限制与可观察示例 |
| N3（Medium） | 部分解决 | controller 的 KDM 权限仍是证据缺口，且新增发现 2 |
| N4（Low） | 已解决 | 待用状态由同一所有者在启动路径读取之前安装 |
| N5（Low） | 已解决 | 引用值去除首尾空白 |
| N6（Low） | 已解决 | 错误类别与 allowed CNs 组合都已分类 |
| N7（Low） | 已采纳并更正 | 见 v4 的 L2 与本轮 F-6 核实 |
| N8（Low） | 已解决 | 单一所有者，不与启动路径并发写读 |

### v3（H1、M1、L1–L4）

| 发现 | 结论 | 说明 |
| --- | --- | --- |
| H1（High） | 已解决 | 三个键按开关条件渲染，参数不再渲染，升级与全新安装都不再静默开启保护。补救方式的副作用见发现 1、3、5 |
| M1（Medium） | 已解决 | namespace 级授权已改为按名字授权。表述准确性残留见发现 4 |
| L1（Low） | 已解决 | 初始发现结束后复核一次，未恢复则进入重新发现 |
| L2（Low） | 已解决 | v4 的更正正确，v5 补上两键不变量 |
| L3（Low） | 已解决 | 白名单统一，v5 限定到重载路径 |
| L4（Low） | 已解决 | 已加密副本与新启动 Pod 的表述分开 |

### v4（F-1 至 F-7）

| 发现 | 结论 | 说明 |
| --- | --- | --- |
| F-1（High） | 部分解决 | 用户已在被告知替代方案后决定移除，v5 写明无启动门禁、明文窗口、确定性拒绝不重试、chart 与镜像同批、schema 与 values 描述更新。缺口是发现 1（controller 条件）、发现 2（KDM 同批）、发现 3（可重试失败）、发现 5（描述不完整） |
| F-2（Medium） | 部分解决 | 已写明 controller 的启用条件并移除其参数，但键渲染条件与授权条件不一致，见发现 1；清单位置错误见发现 2 |
| F-3（Medium） | 已解决 | 本轮独立核实成立，见覆盖说明 |
| F-4（Low） | 已解决 | 表述已分开。残留发现 3 |
| F-5（Low） | 已解决 | 复核一次后升级为重新发现，交错已封闭 |
| F-6（Low） | 已解决 | 两键不变量成立，见覆盖说明 |
| F-7（Low） | 已解决 | 白名单只作用于重载路径，与「未配置时行为与现状一致」不冲突 |

## 三、覆盖说明

**复用的覆盖**：需求与项目指令；三个组件的 peer 现状与启动路径；`peersecurity` 的加载与校验；`configreload` 的 `Apply`、`Reconcile`、`NewWatcher`、`RunWatcher`；路由同步的有界重试；线上 chart 的 peer 参数、探针与权限；社区 `config/` 的探针与权限；memberlist 的 Keyring 与加解密路径；N1 的重新入组交错。

**检查的改动**：v4 与 v5 的完整 diff；`decision.md`、`context.md`、`metadata.yaml` 与状态文件的 v5 记录；两个 sha256。

**本轮新核实的事实**：

- F-3 的技术前提成立。`sigs.k8s.io/controller-runtime@v0.25.2/pkg/cache/internal/informers.go:380-391` 对 List 与 Watch 都调用 `selector.go:31-39` 的 `ApplyToList`；`k8s.io/apiserver@v0.37.2/pkg/endpoints/request/requestinfo.go:245-252` 在 list/watch 带 `metadata.name` 精确 field selector 时设置 `requestInfo.Name`；`k8s.io/kubernetes@v1.37.2/plugin/pkg/auth/authorizer/rbac/rbac.go:192-196` 与 `pkg/apis/rbac/v1/evaluation_helpers.go:80-92` 按 `GetName()` 匹配 `resourceNames`，不区分动词。
- manager 无条件建立 peers：`/Users/sophon/Workspace/OKAWorkspace/agents/pkg/servers/e2b/core.go:163`、`cmd/sandbox-manager/main.go:276`（`--peer-selector` 必需）。空输入时 `load.go:44-48` 不读 Secret 直接返回明文材料。
- F-6 的两键不变量充分：`memberlist@v0.5.4/keyring.go:81-127` 的 `AddKey`、`UseKey`、`RemoveKey` 在两键流程中不写入共享底层数组；`NewKeyring(nil, nil)`（`keyring.go:43-62`）可创建空 Keyring；`memberlist.go:209-210` 保留 `*Config` 指针，`net.go:399`、`801`、`1161` 逐包读取 Keyring。
- F-4 成立：`controller.go:116-117` 的 `Rejected` 不置 pending、不返回错误，因此不重排；`confirmed` 不更新，所以下一次 config secret 变化会重新评估被拒绝的键。
- F-7 成立：`/Users/sophon/Workspace/OKAWorkspace/agents/pkg/utils/controllerutils.go:168-186` 的错误内嵌引用原值，`cmd/sandbox-manager/main.go:281-292` 在启动路径打印它；白名单限定到重载路径后与不变量不冲突。
- 旧镜像容忍三个新键：`cmd/sandbox-manager/secretconfig.go:45-63` 只检查必需键，忽略未知键。
- 线上 chart 中除模板外没有其他地方引用被移除的参数与环境变量。`PEER_ALLOWED_CLIENT_CNS` 与 `--peer-allowed-client-cns` 在线上 chart 中都没有渲染，因此移除 TLS 参数不会触发 allowed CNs 的启动校验失败。

**受影响的交互**：启动路径与待用状态；初始发现与重新发现；Keyring 不变量与 `RemoveKey`；重载路径与启动路径的日志；按名字授权与 controller 现有 Role；两个开关与被引用材料的授权、Secret 创建、组件依赖。

**未核实的假设**：agent-sandbox-controller 的 KDM 部署模板与权限（已知证据缺口）；`resourceNames` 对 list/watch 的约束未在真实集群验证；`ack-agent-identity` 的证书 Secret 在开关关闭时是否存在；未执行构建、测试或运行时验证；未刷新上游 `master`。

**未决的关键问题**：controller 线上 peer 保护由哪个条件决定，以及用户是否接受永久明文配置；KDM 模板是否纳入同批发布；controller 的按名字授权是新增还是收窄。

**可删除的机制**：未发现新的可删除机制。独立 Dispatcher、待用状态、初始发现后的复核一次都对应已确认的需求或失败模式。

## 四、独立性声明

本次评审会话没有参与本设计 v1 至 v5 的编写或任何修订。评审只读取文件与 git 对象，没有写入、修改、提交或推送，没有创建分支或 worktree，没有派生子代理。前四轮评审报告由另外的独立评审会话出具；本轮复用其覆盖，每条结论独立判断。评审者与作者同属一个模型家族，本报告不声称跨模型评审。
