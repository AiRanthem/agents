# 工作项 B 上下文

2026-12-08，用户以“peer 相关配置偏移导致组网失败”为由提出新需求，经设计探索后批准[正式设计 v1](spec.md)。同日完成[独立设计评审 v1](records/design-review-v1.md)，结论为 `changes-required`；用户就四项决定作出选择并批准 v2；随后完成[独立增量评审 v2](records/design-review-v2.md)，结论仍为 `changes-required`（阻塞项 N1：重新 Join 的成功判据不成立）。用户批准[正式设计 v3](spec.md)，v3 状态为 `review-pending`，需要重新独立评审。尚未授权实现，未创建源码分支或 worktree，源码无改动。

2026-12-09，用户批准[正式设计 v5](spec.md)。同日完成[独立增量评审 v5](records/design-review-v5.md)，结论为 `changes-required`：阻塞项为发现 1（controller 线上 peer 保护条件与三个键的渲染条件不一致，永久明文配置未披露），发现 2 为 Medium（controller 的三项线上改动归属 KDM meta-cluster 模板，同批发布要求未覆盖），发现 3 至 5 为 Low。用户随后作出两项决定：controller 线上保护按“接受并披露”处理；KDM 模板只记录为外部依赖，不纳入本工作项交付义务。用户批准[正式设计 v6](spec.md)，并明确不要求后续增量评审。v6 未经独立设计评审。尚未授权实现，未创建源码分支或 worktree，源码无改动。

记录更正：`metadata.yaml` 与 `.project/state/B-peer-config-hot-reload.yaml` 曾预先登记 v5 评审的评审者、时间与报告路径（指向 v4 报告）。该登记已在保存 v5 评审报告时更正为实际结论与 `records/design-review-v5.md`。

v2 相对 v1 的改动：

- 密钥变更成功应用后，peers 重新进入发现并重新 Join（评审 F1）。
- 解析层对三个键始终输出生效值，组件只看到生效值（评审 F2）。
- flag 与环境变量的 peer 材料加载失败仍终止启动；config secret 提供的引用不门禁启动（评审 F3）。`requirement.md` 验收第 3 条据此改写。
- 重建 peer 监听失败时继续服务、输出日志与指标并重试（评审 F4）。
- 线上编排的必需改动列入本工作项（评审 F5）。`ack-components` 不在项目配置的源码仓库内，其交付需要单独授权。
- 材料失败分类补全（评审 F6）；gateway 健康路径修正为 `/healthz`（评审 F7）。
- 补齐 mTLS 引用在 peer 监听尚未建立时的待用状态，以及出站客户端发布的原子性要求。

v3 相对 v2 的改动：

- 重新入组的成功判据改为本节点在 peer 列表中观察到对端恢复为存活；重新发现持续到观察到的恢复或进程退出（评审 N1）。
- 披露 gossip 分区窗口内丢失的路由不会回填，并修正可观察示例（评审 N2）。
- 线上清单补上 controller 的 Secret 权限核实、被引用材料的授权 namespace、三个新键的渲染方式（评审 N3）。
- 日志允许输出被引用 Secret 的 `namespace/name`（评审 N3）。
- 待用状态满足 `Accepted`、引用值去除首尾空白、`peersecurity` 暴露错误类别、allowed CNs 与显式关闭 TLS 的组合、`RemoveKey` 竞争、待用状态与 `SetSecretKey` 的顺序（评审 N4 至 N8）。

v4 相对 v3 的改动，依据[独立增量评审 v3](records/design-review-v3.md)：

- 三个新键按两个 peer 开关条件渲染；线上不再渲染 peer 命令行参数与环境变量（评审 H1）。
- 接受由此产生的启动窗口：开关为真时组件以明文 peer 通道启动，直到观察到 config secret。
- 被引用材料保持按名字精确授权；gateway 在 config secret 所在 namespace 的 `get`、`list`、`watch` 无条件授予（评审 M1）。
- 写明初始发现与重新发现的合并规则（评审 L1）。
- 更正 v3 的错误：本设计调用 `RemoveKey` 但不产生原地改写竞争，v1 评审的 W4 判断正确（评审 L2）。
- 日志规则统一为白名单（评审 L3）。
- 披露确定性拒绝密钥变更的副本会被隔离（评审 L4）。

v5 相对 v4 的改动，依据[独立增量评审 v4](records/design-review-v4.md)：

- 线上坚持移除 manager、gateway 与 controller 的 peer 参数，接受由此产生的安全降级；chart 与镜像必须同批发布，并更新 `config_schema.json` 与 `values.yaml` 的开关描述（评审 F-1）。
- controller 的启用条件是 route sync 特性开关与 `--peer-selector`，被引用材料按该条件授权（评审 F-2）。
- config secret 的权限改为按名字精确授权 `get`、`list`、`watch`；v2 至 v4 的 namespace 级授权依据的前提不成立（评审 F-3）。
- 确定性拒绝不重试的表述分开写明：已加密的副本保留旧密钥，线上新启动的 Pod 保持明文（评审 F-4）。
- 初始发现结束后仍按重新发现的判据复核一次（评审 F-5）。
- 写明 Keyring 任何时刻不超过两个键（评审 F-6）。
- 日志白名单只适用于 config secret 驱动的重载路径（评审 F-7）。

## v6 相对 v5 的改动

依据[独立增量评审 v5](records/design-review-v5.md)：

- controller 线上 peer 保护由 Manager chart 的两个 peer 开关决定；route sync 开启而两个开关为假或 Manager chart 未安装时，controller 永久明文且无启动门禁。用户选择接受并披露，写入接受的限制（评审发现 1）。
- controller 的三项线上改动位于 KDM meta-cluster 模板，不在 `ack-components`。用户选择只记录为外部依赖：设计写明归属与同批要求，交付义务不包含 KDM 模板（评审发现 2）。
- 可重试失败导致的持续明文与重试补回接受的限制（评审发现 3）。
- 残余权限按线上与社区分别写明；controller 的按名字授权是新增，不收窄现有 Role（评审发现 4）。
- 两个 peer 开关的描述补全：仍决定被引用材料的授权、peer key Secret 的创建与 `ack-agent-identity` 依赖；开关为真时保护取决于 config secret 被观察到；`NOTES.txt` 列入更新清单（评审发现 5）。

## 需求与决定

需求：把 peer 密钥加密与 peer mTLS 加入共享 config secret，由 peers 系统实现热加载；controller 与 gateway 接入同一套热加载。范围与取舍见[决定](decision.md)。

## 核查基线

- 源码：`/Users/sophon/Workspace/OKAWorkspace/agents` 本地检出 `develop`，HEAD `8f3a338d25aedc7ab8fe362ad15e5086328234b6`（2026-12-02）。本地 `upstream/master` 引用为 `3008a6bf83a25f255930c85fe49e0641a8ee5295`。本次未执行 `git fetch`，未创建开发分支。
- 依赖：`github.com/hashicorp/memberlist v0.5.4`，读取模块缓存中的源码。
- 编排：`/Users/sophon/Workspace/OKAWorkspace/ack-components` 本地检出，HEAD `e3349f77a8f1bb9506ee178cb4520add0a2501ba`。读取 `addons/ack-sandbox-manager/main/v0.6.15-release.1` 与 `addons/ack-agent-sandbox-controller/main/v0.6.9-release.1`。

## 源码证据

### peers 与 memberlist

- `pkg/peers/memberlist.go:134` 的 `Start` 只创建一次 memberlist，绑定地址、端口与密钥在创建时固定；`pkg/peers/peers.go:34` 的契约是 Start 恰好一次、Stop 至多一次。
- `pkg/peers/memberlist.go:223` 的发现循环每 10 秒按 namespace 与 selector 列 Pod，一旦 join 成功即停止发现。种子地址用本机 bindPort 拼 `podIP:port`（`memberlist.go:311`）。
- `pkg/peers/memberlist.go:113` 的 `SetSecretKey` 必须在 Start 之前调用；当前只使用 `config.SecretKey`。
- memberlist v0.5.4：`keyring.go` 提供 `AddKey`、`UseKey`、`RemoveKey`，加解密在每个包上读取当前密钥（`net.go:873`、`net.go:1161`）；`config.go:395` 的 `EncryptionEnabled()` 要求 Keyring 非空；`keyring.go:116` 的 `RemoveKey` 不允许移除主密钥；`DefaultLANConfig` 的 `GossipVerifyIncoming` 与 `GossipVerifyOutgoing` 为 true；`memberlist.go:109` 只在 `SecretKey` 非空时初始化 Keyring。

### 现有配置观察

- `pkg/configreload/controller.go`：`Component` 拥有若干键并以 `Reload` 原子应用；`Dispatcher` 只在全部键确认后关闭 `Initialized()`；`NewWatcher` 的 informer 按 namespace 与 `metadata.name` 精确限定，不启用 leader election；Secret 缺失或形状无效时保持当前配置。
- `cmd/sandbox-manager/secretconfig.go:45`：现有解析要求四个键，忽略未知键；`pkg/servers/e2b/core.go:197` 把 quota 与 api-keys 注册进同一个 Dispatcher，并在默认模式下等待初始化完成后才启动 manager。
- `docs/proposals/20261103-config-secret-reload.md:106` 明确把 TLS、peer 与 IdP 热加载排除在外。

### 三个组件的 peer 现状

- sandbox-manager：`pkg/sandbox-manager/core.go:505` 的 `applyPeerSecurity` 在 `StartTransports` 中一次性加载 peer 材料；`core.go:451` 在 `Run` 中启动 memberlist，晚于配置确认。
- agent-sandbox-controller：`cmd/agent-sandbox-controller/main.go:442` 一次性加载 peer 材料，`main.go:499` 在 `mgr.Start` 之前启动 memberlist；只使用出站客户端，忽略服务端 TLS。
- sandbox-gateway：`pkg/sandbox-gateway/server/server.go:293` 一次性加载 peer 材料；`server.go:355` 的同一个 mux 同时服务 `/refresh`、`/health` 与 `/readyz`；`server.go:319` 从环境变量读取 namespace 与 selector。
- `pkg/sandboxroute/refresh/outbound.go:41` 的路由同步是 10 次、每次 100 毫秒的有界重试，没有持久重试。

### 编排证据

- `ack-components/addons/ack-sandbox-manager/main/v0.6.15-release.1/charts/ack-sandbox-manager/values.yaml:25-26`：`peerMemberlistEnabled` 与 `peerMTLSEnabled`，注释写明由 Manager 与 Gateway 共用。
- 同目录 `templates/_peer_security.tpl`：peer key Secret 固定为 `sandbox-system/ack-sandbox-manager-peer-key`；mTLS 引用 `ack-agent-identity` 下两个证书 Secret。
- 同目录 `templates/peer-key-secret.yaml`：首次用 `randBytes 32` 生成，之后按 `lookup` 保留原值，注释写明轮换不在范围内。
- 同目录 `templates/_runtime_config.tpl`：共享 Secret `sandbox-system/ack-sandbox-manager-runtime-config`，含五个现有键，带 `helm.sh/resource-policy: keep`。
- 同目录 `templates/sandbox-manager.yaml:24`：pod 模板带 `checksum/runtime-config` 注解；`:66-74` 渲染 peer 参数与 `--secret-config`；探针全部打在 8080，envoy 容器探 7788。
- 同目录 `templates/sandbox-gateway.yaml:94-102` 渲染 peer 环境变量；`:138` 把就绪探针 scheme 按 `peerMTLSEnabled` 在 HTTP 与 HTTPS 之间切换；`values.yaml:296` 的就绪探针打在 `system` 端口 7789。
- 同目录 `templates/peer-rbac.yaml`：gateway 对 peer key 与证书 Secret 只有精确到 `resourceNames` 的 `get`。
- `addons/ack-agent-sandbox-controller/main/v0.6.9-release.1/configs/default.yaml`：托管 API 默认复用 `sandbox-system/ack-sandbox-manager-runtime-config`；该组件的部署模板在 meta-cluster，本地不可见。
- 社区 `config/sandbox-manager/deployment.yaml`：controller 容器的 readiness 与 startup 探 7789，是 E2E 测试编排。

## 未核实的事实

- agent-sandbox-controller 的实际部署模板及其 peer 参数取值未核实，模板不在本地仓库。
- 未执行任何 Go 构建、测试或运行时验证；设计可行性来自源码与依赖库阅读。
- 未核实 cert-manager 的轮换周期与现场证书字段。
- 未刷新上游 `master`，本次证据来自本地检出。

## 交付边界

本项当前只有需求与设计记录。源码实现、独立设计评审、独立实现评审、人工验收与发布按各自实际进展另行记录。
