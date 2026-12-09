---
design_version: 6
design_status: approved
---

# peer 密钥加密与 peer mTLS 的共享配置与热加载 · 正式设计 v6

## 摘要

sandbox-manager、agent-sandbox-controller 与 sandbox-gateway 从同一个 config secret 读取 peer 密钥加密与 peer mTLS 的引用，并在运行中生效。修改 config secret 就能让三个组件的 peer 通道收敛到同一套材料，不需要重启。

config secret 只新增三个引用键，不放材料，也不改变 flag 与环境变量本身的形式。config secret 提供的 peer 配置不门禁任何组件的启动或就绪；flag 与环境变量提供的 peer 材料在启动时加载，加载失败仍然终止启动。

线上编排按两个 peer 开关条件渲染这三个键，并且不再渲染 manager、gateway 与 controller 的 peer 参数与环境变量，线上 peer 安全输入只来自 config secret。代价是线上启动不再有 peer 安全门禁：每次 pod 启动以明文 peer 通道开始，直到观察到 config secret。线上 peer 保护因此由 Manager chart 的两个 peer 开关决定：route sync 开启而这两个开关为假或 Manager chart 未安装时，controller 的 peer 通道永久明文。

gateway 的健康与就绪移到独立的明文监听，就绪探针不再依赖 peer 监听的 TLS 状态。

## 背景

### 问题与影响

三个组件通过 memberlist 组网，并通过 peer HTTP 同步沙箱路由。组网要求 gossip 密钥一致；路由同步要求 peer mTLS 材料互相匹配。

三个组件的 peer 参数来自三套不同的编排：

- sandbox-manager 与 sandbox-gateway 由同一个 Helm chart 渲染，peer 参数来自 `sandboxManager.peerMemberlistEnabled` 与 `sandboxManager.peerMTLSEnabled` 两个值。
- agent-sandbox-controller 由另一个组件以 KDM 模板部署，peer 参数不在同一套值里。
- 社区 `config/` 目录是 E2E 测试编排，参数又是另一份。

部署或升级时这些来源可能彼此偏移。gossip 密钥不一致时，memberlist 默认要求收发都加密，密钥不同的节点互相丢包，组网失败。mTLS 材料不一致时，路由同步失败。漂移发生后只能逐个组件改参数并重启。

### 现有共享配置与缺口

sandbox-manager 已经通过 `--secret-config` 观察一个共享 config secret，托管 API 也默认复用同一个 Secret。该 Secret 目前只承载 E2B 与 Redis 凭据。引入它的提案明确把 peer 与 TLS 热加载排除在外。

peer 密钥与 mTLS 材料只在进程启动时读取一次。修正漂移或证书轮换都要重启。

gossip 密钥目前没有任何轮换机制：Helm 首次生成后按原值保留，代码只在启动时读取一次。memberlist 自身提供 Keyring，加解密在每个包上读取当前密钥，因此运行中更换密钥是可行的；仓库目前没有使用它。

### 为什么切换后必须重新入组

peers 在首次 Join 成功后停止发现。memberlist 的探测跳过已死节点，状态交换只选存活节点，gossip 排除死亡超过 30 秒的节点。因此密钥不一致超过怀疑超时（节点数不超过 3 时约 2 秒）后，节点互相标记为 dead，且没有路径重新入组。落后的副本只看到空的 peer 列表，路由同步跳过，继续对外服务并保持就绪。

只换密钥而不重新入组，会让「修改 config secret 即可修复」在收敛窗口之外不成立。因此密钥变更后必须重新发现并 Join。

一次状态交换不足以恢复入组：节点先发送本地状态，再合并对端状态；合并时若发现对端认为本节点已死，本节点会反驳并抬高自己的 incarnation，但同一次交换里双方发出的都是反驳前的 incarnation，对端在 incarnation 不高于已记录值时直接忽略。因此恢复需要多次交换，成功判据必须是对端在本节点的 peer 列表中恢复为存活，而不是任一次 Join 返回成功。

### 为什么必须解耦 gateway 探针

gateway 的就绪探针打在 peer 监听所在的端口上，scheme 由 Helm 值决定。peer 监听的 TLS 状态一旦可以脱离 Helm 值在线变化，探针就会与监听不一致，副本变成未就绪并被摘出服务。因此健康与就绪必须先从 peer 监听移走。

sandbox-manager 不存在这个问题：线上编排的探针打在其控制 API 端口上，peer 监听既不声明端口也不被探针使用。社区 E2E 编排的探针打在 peer 监听上，需要与线上对齐。

## 设计终态

### 配置来源与键语义

三个组件观察同一个 config secret，引用由启动参数给出：

- sandbox-manager 沿用 `--secret-config`。
- agent-sandbox-controller 新增 `--secret-config`，语义与 sandbox-manager 相同。
- sandbox-gateway 新增环境变量 `RUNTIME_CONFIG_SECRET`。

每个进程使用现有的 `configreload` 观察器，作用域限定到该 Secret 的 namespace 与 `metadata.name`，只观察这一个对象。

config secret 新增三个可选数据键，值是 `namespace/name` 引用：

| 键 | 指向的材料 |
| --- | --- |
| `PEER_KEY_SECRET` | 32 字节 memberlist gossip 密钥所在 Secret，数据键 `key` |
| `PEER_TLS_SERVER_SECRET` | peer mTLS 服务端证书 Secret |
| `PEER_TLS_CLIENT_SECRET` | peer mTLS 客户端证书 Secret |

解析层对三个键始终输出**生效值**，组件只看到生效值：

- Secret 键存在且非空：生效值是该引用，覆盖 flag 与环境变量。
- Secret 键存在但为空：生效值是空字符串，表示显式关闭该能力，覆盖 flag 与环境变量。
- Secret 键缺失：生效值是 flag 与环境变量的值。

组件把空字符串一律当作未配置。解析层是唯一合并 flag、环境变量与 Secret 的地方，组件不自行读取 flag 或环境变量。这不改变 E2B 与 Redis Dispatcher 的现有解析。

config secret 只放引用，不放材料。引用值去除首尾空白。组件不观察被引用的 Secret；被引用 Secret 的内容原地变化不会生效，只有 config secret 变化才触发重新加载。材料的读取沿用现有 `peersecurity` 的加载与校验，通过直连 API 完成，不经缓存；`peersecurity` 需要为组件暴露可区分的错误类别，用于按下一节的规则分类。

### 组件与所有权

peer 配置在每个进程里使用独立的 `configreload` Dispatcher，与承载 E2B 与 Redis 凭据的 Dispatcher 分开。config secret 提供的 peer 配置因此不参与任何组件的启动门禁，也不影响就绪：config secret 缺失、形状无效或被删除时，组件按当前生效状态继续运行。

Dispatcher 下有两个组件：

- `peer-key` 拥有 `PEER_KEY_SECRET`，由 peers 系统实现，负责 gossip 密钥。
- `peer-mtls` 拥有 `PEER_TLS_SERVER_SECRET` 与 `PEER_TLS_CLIENT_SECRET`。两者必须成对生效，因此作为一个原子增量；由各组件提供应用回调，负责自己的入站监听与出站客户端。

每个进程只有一个 peer 安全所有者。flag 与环境变量是初始状态，config secret 的增量覆盖它；应用串行执行，不并发。进程退出后不再应用。

组件在 peers 或 peer 监听尚未就绪时记录待用状态。待用状态由同一个所有者在启动路径读取之前安装，不与启动路径并发写读。待用状态是本进程内已安装、后续启动路径会读取的状态，因此满足 `Accepted` 的「效果已发布并验证」要求。

### 启动门禁

flag 与环境变量提供的 peer 材料在启动时加载。加载失败终止启动，与今天的三个组件一致。

config secret 提供的引用不门禁启动：缺失、形状无效或材料校验失败时，组件保持当前生效状态，进程继续运行。

线上不再渲染 peer 参数，因此线上启动没有任何 peer 安全门禁。每次 pod 启动都以明文 peer 通道开始，直到观察到 config secret；确定性拒绝后保持明文且不重试；可重试失败时保持明文并按退避重试。

### gossip 密钥的在线行为

peers 在启动 memberlist 时始终创建自己的 Keyring，即使当前没有密钥。memberlist 因此可以在运行中接收新密钥。

引用变更后，组件读取被引用的 Secret、校验密钥长度，然后让 Keyring 只保留新密钥，不保留旧密钥。

- 从无密钥到有密钥：在线启用加密。
- 从有密钥到无密钥：拒绝，保持现状并记录需要重启。memberlist 不允许移除主密钥，Keyring 无法清空，加密无法在线关闭。
- 密钥相同：无需变更。

密钥变更成功应用后，peers 重新进入发现并对当前种子集合重新 Join：

- 成功判据是本节点在 peer 列表中观察到本次种子集合的对端恢复为存活，不是任一次 Join 返回成功。
- 重新发现持续到观察到的恢复，或进程退出。已恢复的种子不再重复 Join；未恢复的种子按现有重试间隔继续重试，并输出错误日志与指标。
- 重新 Join 由生命周期所有者执行，与 Stop 互斥；Stop 之后不再重新发现。
- 重新 Join 不需要先 Leave。Leave 会让本节点无法反驳对自己的指控，也无法重新入组。重复 Join 安全。
- 对端尚未切换时，Join 因密钥不匹配失败，随后重试直到双方收敛。
- mTLS 变更不触发重新发现。
- 初始发现仍在运行时，密钥变更直接作用于 Keyring，初始发现按现有判据继续。初始发现结束后，仍需按重新发现的判据复核一次，确认本节点在 peer 列表中观察到对端恢复为存活；未恢复则进入重新发现。
- 启动路径只向 Keyring 安装生效值这一个键，Keyring 任何时刻不超过两个键。

peers 尚未启动时，组件读取并校验密钥、记录为待用状态并确认；启动时使用该密钥。

### peer mTLS 的在线行为

引用变更后，组件读取两个被引用的 Secret，按现有 `peersecurity` 规则校验，然后应用：

- 出站：发布新的 peer 客户端。发布是原子的；在途请求在旧客户端上完成，旧客户端的空闲连接在在途请求完成后关闭；停止路径关闭当前客户端。
- 入站：TLS 保持启用时，新连接使用新材料，已建立的连接保持旧会话，不重建监听。
- 入站：启用或关闭状态变化时，重建 peer 监听。
- agent-sandbox-controller 只提供出站，不提供入站 peer 服务，因此不重建监听。

peer 监听尚未建立时，组件记录为待用状态并确认；监听建立时使用该状态。

重建窗口内该节点的 peer 监听不可用。期间推向它的路由同步会失败：现有同步是有界重试的尽力而为，没有持久重试。丢失的路由更新在该沙箱下一次事件之前一直缺失。

重建失败时，进程继续服务并保持就绪，输出错误日志与指标，并按退避重试。期间该节点不接收 peer 路由刷新，可能用陈旧路由表对外服务。

### 失败与结果语义

可重试失败，保持当前生效状态并在后续观察中重试：

- 被引用的 Secret 不存在。
- 被引用的 Secret 读取失败，包括组件没有该 Secret 所在 namespace 的读取权限。
- 被引用的 Secret 存在，但所需数据键缺失或为空。

确定性拒绝，保持当前生效状态，不重试；下一次 config secret 变化时重新评估：

- 引用格式非法。
- 密钥长度不是 32 字节。
- 证书校验失败。
- 服务端与客户端引用未成对。
- flag 或环境变量设置了允许的客户端身份列表，而 config secret 显式关闭了 peer mTLS。

config secret 被删除或形状无效时保持当前生效状态。

日志白名单只适用于 config secret 驱动的重载路径：只输出键名、格式合法的被引用 Secret 的 `namespace/name`，以及固定类别。不输出材料内容、格式非法的引用原值与后端错误文本。`peersecurity` 自身的校验原因（例如证书的 subject、issuer、serial 与有效期）可以输出，用于确定性拒绝的诊断。启动路径的日志保持现状。

### gateway 探针

gateway 的 `/healthz` 与 `/readyz` 移到新的明文监听，端口 7790。peer 监听 7789 只保留 `/refresh`。就绪探针指向 7790，scheme 固定为 HTTP，不再由 Helm 值决定。

这是破坏性变更。线上与社区两套编排的探针必须与二进制同批更新。

### 权限

- sandbox-gateway 与 agent-sandbox-controller 对 config secret 按名字精确授权 `get`、`list`、`watch`。观察器对 List 与 Watch 都带 `metadata.name` 精确 field selector，apiserver 据此设置请求名，RBAC 的 `resourceNames` 因此对 `list` 与 `watch` 同样生效，权限只覆盖那一个 Secret。这是新增授权，不收窄任何现有 Role。
- 被引用材料按名字精确授权 `get`，只对编排预置的 Secret 授予。引用指向其他 Secret 时，组件得到可重试失败并保持当前生效状态。
- 被引用材料的授权条件：sandbox-manager 与 sandbox-gateway 按两个 peer 开关。agent-sandbox-controller 没有这两个开关；它的授权在 KDM 模板中按它自己的启用条件授予，即 route sync 特性开关与 `--peer-selector`。
- 线上 peer 保护由 Manager chart 的两个 peer 开关决定：共享 config secret 的三个键、被引用材料的存在与授权都挂在这两个开关上。controller 的保护生效需要两个条件同时成立；材料不存在或未获授权时，controller 得到可重试失败并保持明文。
- 线上 sandbox-manager 的现有 Secret 权限是 release namespace 级 Role 加 `ack-agent-identity` 的条件 Role，不是集群级 Secret 读取；本次不改变它。
- 社区 sandbox-manager 的 ClusterRole 已含 secrets 的 `get`、`list`、`watch`；本次不改变它。
- 社区 agent-sandbox-controller 已有集群级 secrets 的 `get`、`list` 与 `sandbox-system` 的全动词 Role；本次只新增按名字的授权，不收窄现有 Role。
- agent-sandbox-controller 的线上部署模板与权限在 KDM meta-cluster，本地不可核实。线上必须与平台确认并按上述范围授予，并核实今天 KDM 是否渲染 controller 的 peer 参数。

### 编排

社区 E2E 编排（`agents` 仓库的 `config/`）：

- `config/sandbox-manager/deployment.yaml`：controller 容器的 readiness 与 startup 探针从 peer 监听端口改为控制 API 端口上的 `/health`，与线上一致。
- `config/sandbox-gateway/deployment.yaml`：就绪探针改指 7790。
- 保留 flag 与环境变量作为 peer 输入来源，覆盖未配置 config secret 的路径；另增一组用 config secret 提供引用的编排，覆盖热加载路径。
- 补上新增的启动参数、环境变量、config secret 键与权限。

线上编排分两处。

`ack-components` 仓库的 Manager chart：

- 三个新键按两个 peer 开关条件渲染进共享 config secret：开关为真时渲染引用，开关为假时不渲染该键。
- 不再渲染 sandbox-manager 的 `--peer-key-secret`、`--peer-tls-server-secret`、`--peer-tls-client-secret`，也不再渲染 sandbox-gateway 的 `PEER_KEY_SECRET`、`PEER_TLS_SERVER_SECRET`、`PEER_TLS_CLIENT_SECRET`。线上 peer 安全输入只来自 config secret。
- gateway 就绪探针改指 7790，scheme 固定 HTTP，去掉按 `peerMTLSEnabled` 切换 scheme 的逻辑。
- gateway 新增 `RUNTIME_CONFIG_SECRET` 环境变量。
- gateway 的 Secret 权限按上一节按名字精确授予。
- 更新 `config_schema.json`、`values.yaml` 与 `templates/NOTES.txt` 中两个 peer 开关的描述：它们决定是否渲染 config secret 的三个键，不再决定是否渲染参数；它们仍决定被引用材料的授权、peer key Secret 的创建与 `ack-agent-identity` 依赖；开关为真时保护取决于 config secret 被观察到，启动仍是明文。

KDM meta-cluster 的 agent-sandbox-controller 模板：

- 不再渲染 agent-sandbox-controller 的三个 peer 参数。
- 新增 `--secret-config` 参数。
- Secret 权限按上一节按名字精确授予。

chart、镜像与 KDM 模板必须同批发布。旧镜像不读 config secret 的 peer 键，新 chart 与新模板不再渲染参数，单独升级任一侧都会让 peer 保护静默关闭。

交付边界：`ack-components` 不在本项目配置的源码仓库内，其交付需要单独授权，按本工作项的交付义务跟踪。KDM meta-cluster 模板只记录为外部依赖，不纳入本工作项的交付义务。KDM 今天是否渲染 controller 的 peer 参数必须在交付前核实；若今天渲染了，则「route sync 开启而两个 peer 开关为假」下的明文是本次引入的降级，须在交付记录中披露。

### 不变量

- 未配置 config secret 时，三个组件的 peer 行为与现状完全一致，包括 flag 与环境变量的启动加载失败终止启动。
- config secret 提供的 peer 配置不门禁任何组件的启动或就绪。
- config secret 中非 peer 键的语义不变；sandbox-manager 与托管 API 的解析忽略未知键。
- config secret 中的材料内容不出现在日志中；格式合法的被引用 Secret 的 `namespace/name` 可以出现。
- gateway 的就绪探针不依赖 peer 监听的 TLS 状态。

### 可观察示例

- 三个组件以不同 gossip 密钥启动，无法组网。把 config secret 的 `PEER_KEY_SECRET` 指向同一个 Secret 后，三个组件各自切换并重新入组；peer 列表与后续路由同步恢复，全程不重启。分区期间丢失的路由更新不会回填，要等该沙箱下一次事件。
- 对端尚未切换密钥：本节点的重新 Join 失败并按间隔重试，直到对端收敛。
- 某个副本的引用非法：该副本保持当前 peer 状态并记录一次拒绝，且不重试；同一 Secret 中的其他键照常更新。若被拒绝的是 gossip 密钥变更，已加密的副本保留旧密钥并与已切换的副本互相丢包；线上新启动的 Pod 从未加密，结果是明文 peer 通道。两种情况都要等下一次 config secret 变化被接受。
- 线上开关为真：Pod 启动时以明文 peer 通道开始，观察到 config secret 后切换为加密与 mTLS。
- 线上开关为真但被引用的 Secret 不存在或组件无读取权限：组件保持明文并按退避重试，直到材料可读。
- route sync 开启而两个 peer 开关为假：controller 的 memberlist 与出站 peer HTTP 永久明文，没有启动门禁，也没有重试。
- config secret 缺失：三个组件按 flag 与环境变量启动并组网，与现状一致。
- flag 或环境变量指向的 Secret 缺失：进程启动失败并退出，与现状一致。
- mTLS 从一组证书切到另一组：新连接使用新证书，在途刷新不中断，监听不重建。
- mTLS 从关闭到启用：peer 监听重建，窗口内该节点不可达。
- 关闭 gossip 加密：被拒绝并保持加密，需要重启。
- gateway 在 mTLS 开启时就绪：就绪探针走明文健康监听，不受 peer 监听 TLS 状态影响。

### 非目标

- peer selector、memberlist 端口、种子 namespace 不进入 config secret。
- `PEER_ALLOWED_CLIENT_CNS` 不进入 config secret。
- 不观察被引用的 Secret。
- 不做两阶段密钥轮换。
- 不做跨组件的配置版本事务。
- 其他原因（如网络分区）导致的 memberlist 分区不在本次范围。

### 接受的限制

- gossip 密钥切换存在收敛窗口，窗口内新旧节点互相丢包。
- gossip 分区期间新增或变更的沙箱路由不会回填，要等该沙箱下一次事件。
- 重新入组在观察到对端恢复之前持续重试；这段时间该节点的 peer 列表可能为空或不全。
- 确定性拒绝 gossip 密钥变更的副本保持当前生效状态且不重试：已加密的副本保留旧密钥并与已切换的副本互相丢包；线上新启动的 Pod 保持明文 peer 通道。信号只有一次拒绝日志；恢复要等下一次 config secret 变化被接受。
- 在线关闭 gossip 加密需要重启。
- 线上启动没有 peer 安全门禁：每次 pod 启动以明文 peer 通道开始，直到观察到 config secret；确定性拒绝后保持明文且不重试；可重试失败时保持明文并按退避重试。
- 线上 peer 保护由 Manager chart 的两个 peer 开关决定：route sync 开启而这两个开关为假或 Manager chart 未安装时，controller 的 memberlist 与出站 peer HTTP 永久明文，没有启动门禁，也没有重试。
- 启用或关闭 mTLS 会重建 peer 监听，窗口内推向该节点的路由更新会丢失，并在该沙箱下一次事件之前一直缺失。
- 重建失败期间该节点用陈旧路由表对外服务，直到重试成功。
- gateway 只对那一个 config secret 与编排预置的被引用材料有读取权限。agent-sandbox-controller 的按名字授权是新增，不收窄它现有的集群级 secrets `get`、`list` 与 `sandbox-system` 全动词 Role。线上 sandbox-manager 保留 release namespace 级 Role 加 `ack-agent-identity` 的条件 Role；社区 sandbox-manager 保留集群级 secrets `get`、`list`、`watch`。
- Helm 升级仍会因 `checksum/runtime-config` 注解滚动重启 sandbox-manager。
- 被引用 Secret 的内容原地轮换不会生效。
