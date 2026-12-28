# Native E2B API Key 与 Team 资源共享

让存量 OpenKruise 集群可以选择按 Team 共享 Sandbox、用户快照和卷。开发者更换或撤销一把 Key 后，其他同 Team 的 Key 仍可操作已有资源。保留按创建 Key 计量的配额和现有自部署管理能力。

## 范围与验收

- 默认部署和关闭 Native 后保留现有资源权限，包括在原查找范围内用已知 ID 跨 Key 克隆用户快照、按 ID 查询已绑定但无 owner 的 PVC。
- 开启 Native 后，普通 Key 只能管理本 Team 的资源。Admin 操作资源时必须明确指定实际存在的 Namespace，包括系统 Namespace 和已无活跃 Key 的 Namespace。原生路径与对应的 `/kruise/api` 路径行为一致。
- 验证同 Team 的跨 Key 访问、跨 Team 拒绝、Key 轮换和关闭开关后的行为。覆盖管理员创建、SandboxClaim 已交付和升级前已撤销创建 Key 的实例。内部资源不得进入共享范围。
- Native 下同一资源的查询和操作使用一致的授权范围。卷的授权范围适用于 E2B 卷 API 和 `volumeMounts` 按名解析。两种模式均不新增 PV 级鉴权，保留直接指定 CSI 挂载和克隆时继承挂载的行为。
- 跨 Key 删除不能释放调用者的其他配额。快照和克隆分别记录各自的实际创建者。
- 两种模式保留原有 Team 和 Key 管理权限，管理员通过两种认证头选择同一 Team 时结果一致。
- 不改 Sandbox 存储协议，不迁移存量资源或 Redis 账目。公共契约遵守多 Infra 分层，本次只实现 OpenKruise 后端的 Native 能力。

具体行为见[设计](spec.md)。本次交付为项目设计记录。源码开发遵循[前置依赖](context.md)，评审、源码交付、部署和验收分别记录实际结果。
