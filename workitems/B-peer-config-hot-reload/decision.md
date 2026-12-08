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

## 待确认事项

无。独立设计评审尚未授权执行。
