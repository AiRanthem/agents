---
design_version: 1
---

# Native E2B API Key 设计

## 摘要

`--native-e2b-api-key` 默认关闭。开启后，同一 Team 的 Key 可以共同管理用户资源，创建者身份和按 Key 计量的配额继续保留。OpenKruise 直接以资源所在 namespace 判断 Group。管理 API 在两种模式下提供相同的认证入口和 Team 过滤能力。

## 背景

按创建 Key 授权时，换一把 Key 就可能失去对原有实例的管理能力。存量 Sandbox 已有资源位置和 owner，原生 SandboxClaim 交付的实例还可能以 Claim UID 为 owner。以 Group 表达共享范围，可以覆盖这些实例和创建 Key 已被删除的资源，无需枚举 Team 的 Key。

共享行为参考 E2B 的 [Project 资源模型](https://docs.e2b.dev/projects)和 [OpenAPI](https://github.com/e2b-dev/E2B/blob/main/spec/openapi.yml)。OKA 保留自部署的 Key 管理权限和按 Key 配额。取舍见[设计决定](decision.md)。

## 设计终态

### 认证与目标 Team

原生 E2B 路径和对应的 `/kruise/api` 路径使用相同规则。关闭认证时沿用既有匿名身份及访问范围，不根据请求头授予新的跨组能力。

启用认证时，复用 Secret 或 MySQL 的 Key 认证、撤销和兼容编码处理。沿用既有 Admin 身份判定，包括内置 Admin Key、其他 admin Team Key 和按现有规则归入 admin 的历史 Key。`X-Admin-Token` 仅接受 Admin 凭据。支持两种认证头的接口拒绝同时携带两者的请求，不能在认证失败后改用另一种身份。

`X-Team-ID` 在 OKA 中填写 **Team Name**，例如 `foo`。Team UUID 仍用于兼容展示。目标 Team 与认证身份分开保存，选择目标不会更改调用者的 Key ID、管理员权限或配额。普通 Key 无法通过该头进入其他 Team。

### 管理 API

管理接口不读取 Native 开关。保留普通 Key 使用 `X-API-Key` 管理本 Team 的现有权限。Admin 使用 `X-API-Key` 或 `X-Admin-Token` 完全等价，两种入口均支持可选的 `X-Team-ID`。不传时沿用原行为。

| 操作 | 指定 `X-Team-ID: foo` 时 |
|---|---|
| `GET /teams` | 从调用者原本可见的 Team 中只返回 foo |
| `GET /api-keys` | 在授权范围内列出 foo 的 Key |
| `POST /api-keys` | 目标为 foo。请求体也传入非空 `teamName` 且与头冲突时返回 400 |
| `DELETE /api-keys/{apiKeyID}` | 只可删除属于 foo 且原本允许删除的 Key |

保留原有配额设置权限、创建时的目标校验和内置 Admin Key 删除保护。`GET /api-keys/compatible` 仅转换本次认证的凭据，不能借助 Team 选择取得其他凭据。不新增 Project API、字段别名或 SaaS 用户身份体系。

### 资源 API

| 调用者和认证头 | 默认模式 | Native 模式 |
|---|---|---|
| 普通 Key 使用 `X-API-Key` | `ByUser(group, user)` | `ByGroup(group)`，由认证 Key 的 Team 确定 |
| Admin 使用 `X-API-Key` | 按创建者授权，Sandbox 使用 `ByUser("", user)` | 拒绝 |
| Admin 使用 `X-Admin-Token` | 拒绝 | 必须提供 `X-Team-ID`，使用 `ByGroup(targetGroup)` |

默认模式保留各接口既有的资源定位和权限规则，包括管理员查找本人 Sandbox 的跨 namespace 范围、卷和模板构建的系统 namespace 规则。Native 模式下，Admin 缺少有效目标 Team 时拒绝操作。创建、模板选择、快照克隆、卷名解析和后续管理均限定在选定 Group 内，同名资源不能跨组匹配。

### 分层与授权

- **API** 负责认证、Team 解析、开关和协议错误映射。传递真实调用者身份和中立的 `OwnerSelector`，两者用途独立。
- **Manager** 固定可信 Infra 和授权范围，在实际资源上核验归属和状态，向 API 提供已授权的视图。生命周期操作使用同一已授权实例。路由只可提示缓存同步。流量令牌签发前后均在原范围复核原实例，不能跨调用者、范围或 Sandbox 复用签发结果。
- **Infra** 按传入的范围查询、过滤、选择和操作资源，保留原实例保护。OpenKruise 将 Group 映射为 namespace，使用已有 owner 和资源索引。Infra 不读取 API Key 存储、认证头或 Native 开关。

`OwnerSelector` 是包含 `group` 和 `user` 的值类型。Group 在可信 Infra 内按名称匹配。`ByUser(group, user)` 要求非空 user 并精确匹配 owner，group 非空时还须匹配 Group。空 group 只用于既有跨组查找本人资源的场景。`ByGroup(group)` 要求非空 Group 并精确匹配，创建者不限。零值和无效范围不授权，不提供全局共享选择器。

列表先限定可见资源，再分页。按 ID 操作也执行同一授权规则。未授权时沿用对应资源的隐藏语义，例如 Sandbox 查询返回 404，删除返回 204 且不执行删除、撤路由或释放配额。列表不返回访问凭据。

### 共享资源与创建者

| 资源 | Native 模式下的行为 |
|---|---|
| Sandbox | 同 Group 内已交付的用户实例可以列出、查询、连接、暂停、恢复、调整、申请凭据、创建快照和删除。包括其他普通 Key、Admin 和 Kubernetes SandboxClaim 交付的实例。继续排除库存、内部构建和失败保留实例 |
| 用户快照 | 同 Group 可列出、克隆和删除，源 Sandbox 消失后仍按快照自身归属处理。内部休眠及模板构建 Checkpoint 不进入用户快照范围 |
| 卷 | 共享同 Group 已绑定且有 owner 标记的卷。可查询、按名挂载和删除。对已存在的同名受管卷沿用幂等语义，返回原卷且不改写 owner。未绑定或无 owner 的 PVC 不纳入共享 |

独立卷 API 仍受原开关控制。创建和克隆时按名称解析 `volumeMounts` 始终使用授权范围，保留既有 CSI 合并规则。能连接 Sandbox 的成员也能访问该实例已经挂载且运行环境允许访问的数据。

通过 E2B 创建资源时写入实际创建者的 Key ID。B 为 A 的 Sandbox 或 SandboxClaim 实例创建用户快照时，快照 owner 为 B。通过 `CreateCheckpointOptions.User` 传递创建者，Checkpoint 的 owner 标签与注解保持一致，来源信息仍指向原实例。C 从该快照克隆时，新 Sandbox 的 owner 为 C。已有资源不回填。

### 配额、存量与回退

创建和克隆 Sandbox 按实际创建 Key 准入和计量。删除获准后，Manager 从同一实例取得原 owner 和配额占用 ID，尝试释放原占用，不能用删除者的配额配置决定是否释放。没有对应占用时不扣其他账目。删除未获准或结果未知时不主动释放。保留既有撤销清理和对账机制。

本次仅 OpenKruise 实现 Native 模式。后端不支持按 Group 授权时，显式启用应拒绝启动。服务同一入口的副本须使用一致的模式。升级后默认仍按原规则访问资源，开启后存量同组资源立即共享，包括创建 Key 在升级前已被撤销的资源。撤销使旧凭据失效，不影响其他同组 Key 的访问。

沿用 Sandbox 存储协议和 Redis 账目，不增加 `owner-group` 字段或撤销 Key 归属表。关闭 Native 后，新请求恢复默认资源授权，管理 API 的扩展仍生效。已签发的运行时凭据按原生命周期失效。
