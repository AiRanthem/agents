# 设计决定

整份设计的批准来源见 [metadata.yaml](metadata.yaml)。

## 2026-12-28 评审后确认的取舍

用户逐项讨论了 [v1 评审](records/design-review-v1.md)的三个问题，并批准以下修订。

- Team 共享适用于 E2B 卷操作和按名解析。保留直接 CSI 配置及快照继承，不给集群级 PV 新增 API Key 或 Team 鉴权。因此克隆历史快照仍可能重新挂载其他 Namespace 中 PVC 绑定的 PV。
- 默认模式保留已知 ID 跨 Key 克隆用户快照、按 ID 查询已绑定无 owner PVC 的既有行为。沿用原有查找路径，避免在共享改造中改变已有权限或给通用选择器添加特例。
- Native 管理员以实际 Namespace 选择资源范围。删除最后一把 Key 后，Secret 和 MySQL 中的 Team 记录可能不同，系统 Namespace 也可能从未有对应的 Key。资源操作不依赖这些记录。中立接口沿用多 Infra 的 `Namespace` 命名。

## 2026-12-22 确认并沿用的取舍

- 用户要求存量集群直接启用，选择资源按 Team 共享、配额按创建 Key 计量。不同 Key 的额度可能不同，合并额度和迁移旧账不在本次范围内。
- 用户确认按创建者和按资源所在 Namespace 两种授权范围。同一 Namespace 内 Admin 或 SandboxClaim 交付的实例与其他成员交付的实例同样可共享。按 Namespace 授权已经满足 Key 轮换需求，取消保存撤销 Key 归属历史的方案。
- 用户选择用 Team Name 表达 `X-Team-ID`，沿用 OKA 的名称身份。管理员对资源逐次选定 Team，避免一次操作覆盖所有 Team。用户接受 Native 资源接口不再允许把 Admin Key 当普通 SDK API Key 使用。
- 用户要求保留自部署管理权限，两种管理入口对管理员完全等价。管理 API 不随资源模式切换，也不引入新的 SaaS 账户模型。
- 用户优先选择实际创建快照的 Key 作为 owner。现有存储字段可承载该身份，切回默认模式后创建者仍可管理自己的快照。
- 用户确认本次只交付 OpenKruise 对 Native 模式的支持，其他 Infra 复用中立契约，具体适配另行安排。
