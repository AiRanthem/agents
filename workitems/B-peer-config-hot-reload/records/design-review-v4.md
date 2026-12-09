# 工作项 B 独立增量设计评审 v4

- 评审对象：`workitems/B-peer-config-hot-reload/spec.md` v4，sha256 `7dc2807a2ad166f61440a86b78f466f42e3140baa84c96ca10cb49dce4fc7f40`
- 需求：`workitems/B-peer-config-hot-reload/requirement.md`，sha256 `2612f067db878be36fd8fb841d8390a208e754799e314f5ad7be1cc4a044bedd`
- 源码基线：`8f3a338d25aedc7ab8fe362ad15e5086328234b6`；编排基线：`e3349f77a8f1bb9506ee178cb4520add0a2501ba`
- 项目候选提交：`8dcf7da`
- 评审者：Qoder 独立评审子代理（general-purpose，2026-12-09 独立评审会话）。该上下文未参与本设计任何版本的编写或修订。评审者与作者同属一个模型家族，本记录不声称跨模型评审。
- 评审方式：只读增量评审。未执行构建、测试或运行时验证。

## 结论

**Design changes required**

阻塞项为 F-1。F-2 与 F-3 按共享判据应在 Pass 前修正。F-4 至 F-7 为低优先级。

## 发现

### F-1 — High｜本次引入（v4 新决定）｜线上移除 peer 参数把已有的启动门禁换成明文窗口，而该移除不是 H1 所必需

设计章节：摘要、启动门禁、编排（线上）、接受的限制。

机制：

- v4 决定线上不再渲染 `--peer-key-secret`、`--peer-tls-server-secret`、`--peer-tls-client-secret` 与 gateway 的 `PEER_KEY_SECRET`、`PEER_TLS_SERVER_SECRET`、`PEER_TLS_CLIENT_SECRET`。开关为真时，进程启动时没有任何 peer 材料。
- gateway 的启动路径不等待任何配置：`cmd/sandbox-gateway/main.go:93-105` 直接启动 peer 服务；`pkg/sandbox-gateway/server/server.go:286-297` 在空输入时得到明文材料（`pkg/peersecurity/load.go:44-48`），随后绑定 7789 并以明文提供 `/refresh`，`server.go:355-361` 的 mux 在无 TLS 时不要求客户端证书。manager 侧同理：`pkg/sandbox-manager/core.go:505-534` 在无材料时使用明文出站，`pkg/proxy/server.go:126-139` 绑定明文监听。
- 窗口不是只发生在升级：每次 pod 启动（扩容、重启、节点迁移、滚动更新）都会重现。gateway 没有 `checksum/runtime-config` 注解，不会因 config secret 变化而滚动。
- 失败后不会自愈：`pkg/configreload/controller.go:116-117` 对确定性拒绝不置 pending、不返回错误，`Reconcile` 不重排；可重试失败按指数退避重排。
- 今天的保护消失：三个组件现在都会在材料缺失或无效时终止启动（`pkg/sandbox-manager/core.go:505-534`、`pkg/sandbox-gateway/server/server.go:286-297`、`cmd/agent-sandbox-controller/main.go:441-451`）。

后果：`peerMemberlistEnabled` 与 `peerMTLSEnabled` 为真不再保证进程启动即加密与互相认证。gossip 明文收发（memberlist `net.go:399-410` 在未启用加密时接受明文包），7789 上的 `/refresh` 可被同网段任意 Pod 无证书调用并写入路由表。配置错误时不再 crash-loop，只留一条固定类别日志。

为什么不是 H1 所必需：H1 要求的是写明三个键的渲染条件与两个开关的关系，并说明它与权限改动如何配合。保留按开关条件渲染 flag 与环境变量，同时按开关条件渲染三个新键即可满足：启动时 flag 材料 fail-fast 加载，config secret 的首次增量指向同一个 Secret，判为无需变更；开关为假时两者都不渲染。

附带遗漏：线上清单没有包含更新 `config_schema.json:46-52` 与 `values.yaml:24-26` 的描述。

需要的结果：保留线上 flag 与环境变量的条件渲染，只按开关条件渲染三个新键。若坚持移除，必须写明线上启动不再有任何 peer 安全门禁、确定性拒绝不重试且状态是明文、以及 chart 与镜像必须同批的顺序要求，并由用户就该安全降级作出明确决定。

### F-2 — Medium｜本次引入｜controller 的 peer 安全输入改由 Manager chart 的两个开关决定，而 controller 没有这两个开关

证据：

- `cmd/agent-sandbox-controller/main.go:428` 决定是否建立 peers 的条件是 `SandboxRouteSyncGate` 与 `--peer-selector`，不是两个 peer 开关；controller 的三个 peer 参数在 `main.go:157-159` 声明，由 KDM 模板渲染。
- 共享 config secret 只由 Manager chart 渲染（`templates/_runtime_config.tpl:13-18`）；`addons/ack-agent-sandbox-controller/main/v0.6.9-release.1/CONFIGURATION.md:13` 写明 KDM 不读取、复制、渲染该 Secret。

后果：v4 写「只在对应 peer 开关为真时授予」被引用材料的 `get`，对 controller 没有对应开关；v4 同时声称「线上 peer 安全输入只来自 config secret」，若 KDM 保留 controller 的参数，该声称对 controller 不成立。

需要的结果：写明 controller 的 peer 启用条件与被引用材料授权条件，并明确线上是否移除 controller 的 peer 参数。

### F-3 — Medium｜本次引入（namespace 级授权自 v2 起存在）｜gateway 的 namespace 级 Secret 权限所依据的技术前提不成立

设计写「Kubernetes 不能把 `list` 与 `watch` 限制到单个名字」。对该观察器，这个前提不成立：

- `pkg/configreload/controller.go:195-200` 使用 `ByObject: {Secret: {Field: fields.OneTermEqualSelector("metadata.name", ref.Name)}}`。
- controller-runtime v0.25.2 把该 selector 应用到 List 与 Watch：`pkg/cache/internal/informers.go:380-391` 调用 `pkg/cache/internal/selector.go:31-39` 的 `ApplyToList`。
- apiserver 在 list/watch 带 `metadata.name` 精确 field selector 时设置 `requestInfo.Name`：`k8s.io/apiserver@v0.37.2/pkg/endpoints/request/requestinfo.go`。
- RBAC 的 `resourceNames` 按 `GetName()` 匹配，不区分动词：`k8s.io/kubernetes@v1.31.2/plugin/pkg/auth/authorizer/rbac/rbac.go:188`。

因此 `resourceNames: [ack-sandbox-manager-runtime-config]` 加 `get`、`list`、`watch` 足以只观察那一个 Secret。

后果：v4 把这份授权改为无条件授予。默认安装下 gateway 也能读取 `sandbox-system` 的全部 Secret，包括 `e2b-key-store` 与 runtime config 中的 MySQL DSN、Redis 密码、E2B admin key 与 peer key。用户在 v1 的决定记录是「固定 config secret 名称，按最小要求授权，只观察那一个 Secret」。

不确定性：未在真实集群验证。

需要的结果：改为按 `resourceNames` 授权；或更正前提并让用户就该限制重新决定。

补充核实（评审后由作者复核）：apiserver 的 `requestinfo.go` 确实在 list/watch 带 `metadata.name` 精确 field selector 时设置 `requestInfo.Name`；controller-runtime 的 informer 对 List 与 Watch 都调用 `ApplyToList` 填入该 selector；RBAC 按 `GetName()` 匹配。F-3 成立。

### F-4 — Low｜本次引入｜L4 与启动窗口两条限制的表述与确定性拒绝语义不一致

`Rejected` 不重试（`pkg/configreload/controller.go:116-117`）。「被引用 Secret 缺失或无效时组件持续以明文运行并重试」对确定性拒绝不成立；「确定性拒绝 gossip 密钥变更的副本保留旧密钥」对线上新 pod 不成立，它从未加密，结果是明文。

### F-5 — Low｜本次引入｜L1 的规则留下一个未覆盖交错

两个节点的初始发现都仍在运行时密钥变更到达，且双方已通过第三方 gossip 互相知道对方。v4 规定此时双方都不启动重新发现，各自按「任一次 Join 成功」停止，可能留下互相 dead。

### F-6 — Low｜实施提醒｜L2 的更正成立，但依赖「Keyring 任何时刻不超过两个键」这一未写明的不变量

L2 核实正确：`memberlist@v0.5.4/keyring.go:116-127` 的 `RemoveKey` 在两键流程中执行 `append(k.keys[:1], k.keys[2:]...)`，不写入任何元素；`installKeys` 每次新分配数组；`GetKeys` 与 `GetPrimaryKey` 持锁返回切片；读取方在锁外遍历。v1 评审的 W4 判断正确，v3 的更正是错的。残留：`RemoveKey` 在三键及以上时会原地改写共享数组；若启动路径同时安装 flag 键与待用键，Keyring 会以两键启动，之后一次变更就变成三键。

### F-7 — Low｜本次引入｜日志白名单的作用域与「未配置 config secret 时行为与现状完全一致」冲突

`pkg/utils/controllerutils.go:176` 的 `ParseSecretRef` 错误内嵌引用原值；`pkg/sandbox-gateway/server/server.go:193-203` 与 `cmd/sandbox-manager/main.go:281-292` 在启动路径打印该错误并终止启动。白名单若适用于全部 peer 日志，就要改掉今天启动路径的错误文本。

## 前三轮发现的处置结论

v1：F1 已解决（残留 F-5 的交错）；F2、F3、F4、F6、F7、F8、F9 已解决；F5 部分解决（残留 F-1 的 schema 描述遗漏与 F-2）。

v2：N1、N2、N4、N5、N6、N8 已解决；N3 部分解决（controller 的 KDM 权限仍是证据缺口，且新增 F-2）；N7 已采纳并更正（见 F-6）。

v3：H1 部分解决（渲染条件已写明，升级与全新安装都不再静默开启保护，但选定的补救超出 H1 的需要，引入 F-1）；M1 部分解决（披露已补全，但 namespace 级授权的前提不成立，见 F-3）；L1 部分解决（残留 F-5）；L2 已解决；L3 已解决（残留 F-7 的作用域）；L4 部分解决（表述不一致，见 F-4）。

前三轮未解决且本轮仍未解决：N3 的 controller 线上权限证据缺口。

## 覆盖说明

复用的覆盖：需求与项目指令；三个组件的 peer 现状与启动路径；`peersecurity` 的加载与校验；`configreload` 的 `Apply`、`Reconcile`、`NewWatcher`、`RunWatcher`；路由同步的有界重试与无目标跳过；线上 chart 的 peer 参数、探针与权限；社区 `config/` 的探针与权限；memberlist 的 Keyring 与加解密路径；N1 的重新入组交错核实。

本次检查的改动：v3 与 v4 的完整 diff；`decision.md`、`context.md`、`metadata.yaml` 与状态文件的 v4 记录；两个 sha256 与前三轮的工件哈希。

本次新核实的事实：保留 flag 与环境变量并同时按开关条件渲染三个新键即可满足 H1；gateway 启动不等待任何配置，明文窗口无条件存在；确定性拒绝不重排，可重试失败按指数退避重排；观察器对 list 与 watch 都带 `metadata.name` 精确 field selector，RBAC `resourceNames` 可以约束它；controller 的 peer 启用条件是 `SandboxRouteSyncGate` 与 `--peer-selector`；线上 chart 中除模板外没有其他地方引用这些参数；`dependencies.yaml:14-21` 对 `ack-agent-identity` 的依赖仍以 `peerMTLSEnabled` 为条件；社区 E2E 保留 flag 与环境变量并另增 config secret 编排，与不变量一致；社区 controller 的权限断言成立；L2 的更正正确。

未核实的假设：agent-sandbox-controller 的 KDM 部署模板与权限；`ack-agent-identity` 中的证书 Secret 在两个开关关闭时是否存在；RBAC `resourceNames` 对 list/watch 的约束未在真实集群验证；未执行任何构建、测试或运行时验证；未刷新上游 `master`。

未决的关键问题：F-1 的线上 peer 参数策略需要作者或用户决定；F-2 的 controller 条件需要作者决定；F-3 的 gateway 授权范围需要更正或由用户重新决定。

未发现可删除的机制。

## 独立性声明

本次评审会话没有参与本设计 v1 至 v4 的编写或任何修订，只读取文件与 git 对象，没有写入、修改、提交或推送，没有创建分支或 worktree，没有派生子代理。前三轮评审报告由另外的独立评审会话出具；本轮复用其覆盖，每条结论独立判断。
