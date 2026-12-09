# 工作项 B 的设计决定

## 当前决定

2026-12-08，用户在收到完整设计摘要后回复“批准”。批准对象为[正式设计 v1](spec.md)，作者为用户与 Qoder。设计状态登记为 `review-pending`，尚未进行独立设计评审。

## 范围与取舍的来源

2026-12-08，用户在设计探索中逐项作出下列选择。

- **参数范围**：只做 peer 密钥加密与 peer mTLS 两项。用户指出编排里主要是这两个值（`peerMemberlistEnabled` 与 `peerMTLSEnabled`），并明确 peer selector、memberlist 端口与种子 namespace 不纳入。
- **组件范围**：sandbox-gateway 一并纳入；它通过环境变量指定 config secret。
- **存放形态**：config secret 只存引用，不改变现有配置形式；不额外观察被引用的 Secret。
- **mTLS 生效方式**：在线生效，仅随 config secret 变化触发。
- **gossip 密钥切换**：立即切换，不保留旧密钥。用户先询问“现有是否有密钥轮换机制”，Qoder 核实后确认当前没有任何轮换机制，用户随后选择立即切换。
- **启动门禁**：选择最小变更，不为 controller 与 gateway 新增启动门禁。
- **关闭 mTLS**：允许在线重建监听。用户在 Qoder 提出“重建会影响 manager 就绪探针”后要求核实编排；核实结果是线上 manager 探针不涉及 peer 监听，只有社区 E2E 编排涉及，需要与线上对齐。
- **gateway 探针**：改造 gateway 探针，解除与 peer 监听 TLS 状态的耦合。
- **gateway 权限**：固定 config secret 名称，按最小要求授权，只观察那一个 Secret，做法与线上 manager 一致。
- **E2E 编排**：本次任务同步更新 E2E 测试编排。

## v2 修订批准

2026-12-08，用户在收到 v2 修订摘要后回复“批准”。批准对象为[正式设计 v2](spec.md)。v2 由 Qoder 在本次修订会话中编写；该会话是 v1 与 v2 的实质作者，不能独立批准 v2。v2 状态为 `review-pending`，需要重新独立评审。

v2 相对 v1 的决定：

- **gossip 密钥切换后的收敛**（评审 F1）：密钥变更成功应用后，peers 重新进入发现并对当前种子集合重新 Join。其他原因导致的分区不在范围。
- **解析边界**（评审 F2）：解析层对三个键始终输出生效值，组件只看到生效值。
- **启动门禁**（评审 F3）：flag 与环境变量提供的 peer 材料加载失败仍终止启动；config secret 提供的引用不门禁启动。用户先回答“与当前的 manager 行为对齐”，经澄清后确认为这一读法。`requirement.md` 验收第 3 条据此改写。
- **重建 peer 监听失败**（评审 F4）：进程继续服务并保持就绪，输出错误日志与指标，按退避重试。
- **线上编排归属**（评审 F5）：列入本工作项。`ack-components` 不在项目配置的源码仓库内，其交付需要单独授权。
- **材料失败分类**（评审 F6）：被引用 Secret 不存在、读取失败、数据键缺失或为空为可重试；引用格式非法、密钥长度不符、证书校验失败、引用未成对为确定性拒绝。
- **机械修正**（评审 F7）：gateway 健康路径改为 `/healthz`。
- **补充**：mTLS 引用在 peer 监听尚未建立时记录为待用状态；出站客户端的发布必须原子。

## v3 修订批准

2026-12-08，用户在收到 v3 修订摘要后回复“批准”。批准对象为[正式设计 v3](spec.md)。v3 由 Qoder 在本次修订会话中编写；该会话是 v1、v2 与 v3 的实质作者，不能独立批准 v3。v3 状态为 `review-pending`，需要重新独立评审。

v3 相对 v2 的决定，依据[独立增量评审 v2](records/design-review-v2.md)：

- **重新入组的成功判据**（评审 N1）：以本节点在 peer 列表中观察到对端恢复为存活为准，不再以任一次 Join 返回成功为准；重新发现持续到观察到的恢复或进程退出。写明一次状态交换不足以互相复活、不需要先 Leave、重复 Join 安全。
- **gossip 分区窗口的路由丢失**（评审 N2）：写入接受的限制，可观察示例同步修正。
- **线上清单补全**（评审 N3）：controller 的线上 Secret 权限必须核实并按需补充；被引用材料必须位于已获授权的 namespace；线上 chart 需要渲染三个新键。
- **日志规则**（评审 N3）：允许输出被引用 Secret 的 `namespace/name`，不输出材料内容与后端错误文本。
- **待用状态与 `Accepted`**（评审 N4）：待用状态由同一所有者在启动路径读取之前安装，满足 `Accepted`。
- **引用值去除首尾空白**（评审 N5）。
- **错误类别**（评审 N6）：`peersecurity` 需要暴露可区分的错误类别；补上 allowed CNs 与显式关闭 TLS 的组合，判为确定性拒绝。
- **`RemoveKey` 竞争**（评审 N7）：本设计确实调用 `RemoveKey`，接受其与并发解密读者的竞争并限定在收敛窗口内。v1 评审报告的 W4 判断与此不符，以 v3 为准。
- **待用状态与 `SetSecretKey`**（评审 N8）：由同一所有者安装，不与启动路径并发写读。

## v4 修订批准

2026-12-09，用户在收到 v4 修订摘要后回复“批准”。批准对象为[正式设计 v4](spec.md)。v4 由 Qoder 在本次修订会话中编写；该会话是 v1 至 v4 的实质作者，不能独立批准 v4。v4 状态为 `review-pending`，需要重新独立评审。

v4 相对 v3 的决定，依据[独立增量评审 v3](records/design-review-v3.md)：

- **三个新键的渲染条件**（评审 H1）：按两个 peer 开关条件渲染；开关为假时不渲染该键。
- **线上不再渲染 peer 参数**（评审 H1）：线上不再渲染 `--peer-key-secret`、`--peer-tls-server-secret`、`--peer-tls-client-secret` 及 gateway 对应环境变量，peer 安全输入只来自 config secret。
- **启动窗口**（上述决定的后果）：接受。开关为真时组件以明文 peer 通道启动，直到观察到 config secret；被引用 Secret 缺失或无效时持续以明文运行并重试。
- **被引用材料的权限**（评审 M1）：保持按名字精确授权，只在对应开关为真时授予；引用指向其他 Secret 时得到可重试失败。gateway 在 config secret 所在 namespace 的 `get`、`list`、`watch` 仍然无条件授予。
- **初始发现与重新发现**（评审 L1）：初始发现仍在运行时，密钥变更直接作用于 Keyring，初始发现按现有判据继续；初始发现已结束后才启动重新发现。
- **`RemoveKey` 竞争**（评审 L2）：本设计在 Keyring 只有两个键时调用 `RemoveKey`，该路径不改动共享底层数组，不产生与并发解密读者的竞争。v1 评审的 W4 判断正确；v3 中「v1 的 W4 判断与此不符，以 v3 为准」的更正是错的，此处更正。
- **日志规则**（评审 L3）：统一为白名单，只输出键名、格式合法的被引用 Secret 的 `namespace/name` 与固定类别；`peersecurity` 自身的校验原因可以输出。
- **拒绝密钥变更的副本被隔离**（评审 L4）：写入接受的限制与可观察示例。

## v5 修订批准

2026-12-09，用户在收到 v5 修订摘要后回复“批准”。批准对象为[正式设计 v5](spec.md)。v5 由 Qoder 在本次修订会话中编写；该会话是 v1 至 v5 的实质作者，不能独立批准 v5。v5 状态为 `review-pending`，需要重新独立评审。

v5 相对 v4 的决定，依据[独立增量评审 v4](records/design-review-v4.md)：

- **线上 peer 参数**（评审 F-1）：坚持移除，接受安全降级。线上不再渲染 manager、gateway 与 controller 的 peer 参数与环境变量，peer 安全输入只来自 config secret；线上启动没有 peer 安全门禁，每次 pod 启动以明文 peer 通道开始，确定性拒绝后保持明文且不重试。chart 与镜像必须同批发布，并更新 `config_schema.json` 与 `values.yaml` 的开关描述。评审指出保留 flag 的条件渲染即可满足 H1；用户在被告知该替代方案后仍选择移除。
- **controller 的 peer 参数**（评审 F-2）：线上移除。controller 的启用条件是 route sync 特性开关与 `--peer-selector`，被引用材料按该条件授权，不按 Manager chart 的两个 peer 开关。
- **config secret 的权限**（评审 F-3）：按名字精确授权 `get`、`list`、`watch`。观察器对 List 与 Watch 都带 `metadata.name` 精确 field selector，RBAC 的 `resourceNames` 因此对 list 与 watch 生效。这与 v1 的决定「固定 config secret 名称，按最小要求授权，只观察那一个 Secret」一致；v2 至 v4 的 namespace 级授权依据的前提不成立。
- **确定性拒绝的表述**（评审 F-4）：确定性拒绝不重试；已加密的副本保留旧密钥，线上新启动的 Pod 保持明文。
- **初始发现结束后复核一次**（评审 F-5）：初始发现结束后仍按重新发现的判据复核一次。
- **Keyring 不变量**（评审 F-6）：启动路径只安装生效值这一个键，Keyring 任何时刻不超过两个键。
- **日志白名单的作用域**（评审 F-7）：只适用于 config secret 驱动的重载路径，启动路径保持现状。

## v6 修订批准

2026-12-09，用户在收到 v6 修订摘要后回复“批准”，并明确不要求后续增量评审。批准对象为[正式设计 v6](spec.md)。v6 由 Qoder 在本次修订会话中编写；该会话是 v1 至 v6 的实质作者，不能独立批准 v6。v6 未经独立设计评审。

v6 相对 v5 的决定，依据[独立增量评审 v5](records/design-review-v5.md)：

- **controller 线上保护条件**（评审发现 1）：接受并披露。线上 peer 保护由 Manager chart 的两个 peer 开关决定；route sync 开启而这两个开关为假或 Manager chart 未安装时，controller 的 memberlist 与出站 peer HTTP 永久明文，没有启动门禁，也没有重试，写入接受的限制。KDM 今天是否渲染 controller 的 peer 参数列为交付前置核实项；若今天渲染了，该配置下的明文是本次引入的降级，须在交付记录中披露。
- **controller 三项改动的归属**（评审发现 2）：只记录为外部依赖。设计写明移除 peer 参数、新增 `--secret-config` 与按名字授权 Secret 都在 KDM meta-cluster 模板，同批发布要求扩展为 chart、镜像与 KDM 模板三者；本工作项的交付义务不包含 KDM 模板。
- **可重试失败的披露**（评审发现 3）：补回接受的限制与可观察示例：被引用的 Secret 不存在、读取失败或数据键缺失或为空时，组件保持明文并按退避重试。
- **残余权限**（评审发现 4）：按线上与社区分别写明；controller 的按名字授权是新增，不收窄现有 Role。
- **两个 peer 开关的描述**（评审发现 5）：补全它们仍决定被引用材料的授权、peer key Secret 的创建与 `ack-agent-identity` 依赖，并写明开关为真时保护取决于 config secret 被观察到；`NOTES.txt` 列入更新清单。

## 待确认事项

v6 未经独立设计评审，用户已明确不要求后续增量评审。源码实现尚未授权。
