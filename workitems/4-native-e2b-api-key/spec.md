---
design_version: 3
---

# Native E2B API Key 设计

## 摘要

`--native-e2b-api-key` 默认关闭。开启后，同一 Team 的 Key 可以共同管理用户资源，创建者身份和按 Key 计量的配额继续保留。OpenKruise 直接以资源所在的 Namespace 划分共享范围。管理 API 在两种模式下提供相同的认证入口和 Team 过滤能力。

## 背景

按创建 Key 授权时，换一把 Key 就可能失去对原有实例的管理能力。存量 Sandbox 已有资源位置和 owner，原生 SandboxClaim 交付的实例还可能以 Claim UID 为 owner。以 Namespace 表达共享范围，可以覆盖这些实例和创建 Key 已被删除的资源，无需枚举 Team 的 Key。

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
| 普通 Key 使用 `X-API-Key` | 沿用各接口权限，按创建者授权时使用 `ByUser(namespace, user)` | `ByNamespace(namespace)`，由认证 Key 的 Team 确定 |
| Admin 使用 `X-API-Key` | 沿用各接口权限，Sandbox 使用 `ByUser("", user)` | 拒绝 |
| Admin 使用 `X-Admin-Token` | 拒绝 | 必须提供 `X-Team-ID`，使用 `ByNamespace(targetNamespace)` |

默认模式及回退后保留各接口既有的资源定位和权限规则。管理员仍可跨 Namespace 查找本人的 Sandbox，也可跨 Namespace 选择普通模板或用户快照作为创建来源。管理员的卷和模板构建仍使用系统 Namespace。以下两条沿用各自的查找路径。

- 已知用户快照 ID 时，可以在原有来源查找范围内克隆其他 Key 的快照。普通 Key 的范围是本 Team 的 Namespace。列出和删除快照仍要求 owner 匹配。
- 在该接口原有 Namespace 内，可按卷 ID 查询已绑定但无 owner 的 PVC 的卷信息。该卷仍不可列出、通过 `volumeMounts` 按名挂载或删除。

Native 模式下，Admin 的 `X-Team-ID` 必须指向当前可信 Infra 中实际存在的 Namespace。系统 Namespace 同样适用，无需同名 Team 存储记录或活跃 Key。未指定、目标不存在或无法确认存在时均不执行资源操作。创建目标、模板选择、用户快照克隆来源、卷名解析和后续管理均限定在选定 Namespace 内，同名资源不能跨 Namespace 匹配。

### 分层与授权

- **API** 负责认证、Team 解析、开关和协议错误映射。`CheckApiKey` 只认证，不预查 Sandbox 或卷。API 将真实调用者身份和根据上表确定的中立 `OwnerSelector` 分开传递。
- **Manager** 固定可信 Infra 和授权范围，核验操作所需状态，向 API 提供已授权的视图。生命周期操作使用同一已授权实例。Manager 不重复比对查询结果的 owner，也不用调用者 ID 限制按 Namespace 共享的查询。
- **Infra** 按传入的范围过滤实际资源，保留原实例保护。OpenKruise 使用 Kubernetes Namespace、已有 owner 和资源索引。Infra 不读取 API Key 存储、认证头或 Native 开关。

`OwnerSelector` 将第 6 片用于归属过滤的 `Namespace` 和 `User` 合为一个值。Sandbox 单查 `GetSandbox` 和列表 `SelectSandboxes` 使用同一种选择器。`ByUser(namespace, user)` 要求非空 user 并精确匹配 owner，namespace 非空时还须匹配 Namespace。空 namespace 只用于既有跨 Namespace 查找本人资源的场景。只有显式使用 `ByNamespace(namespace)` 才按非空 Namespace 共享，创建者不限。零值、缺失 user 的 `ByUser` 和其他无效范围均不授权。

单查时，Infra 按 SandboxID 定位实例，保留身份冲突检查，按需刷新后对最终观测应用选择器。范围不符返回 `ErrSandboxNotFound`。OpenKruise 缓存未命中时，只有符合选择器且有 owner 的已交付用户实例路由可提示等待同步。同一 Namespace 内其他 Key 的路由在 Native 下也可提示等待。路由只提供同步和版本线索，不能授予访问权。

列表先限定可见资源，再分页。Native 模式下，按 ID 操作也执行同一授权规则。未授权时沿用对应资源的隐藏语义，例如 Sandbox 查询返回 404，删除返回 204 且不执行删除、撤路由或释放配额。列表不返回访问凭据。

流量令牌首查复用上述单查。签发前后，Infra 在原范围内复核同一实例，调用 Manager 的只读回调 `Validate`。回调用原选择器校验新观测的归属，并复核状态和令牌策略。任一次复核失败都不交付令牌。只有可信 Infra、实际调用者、选择器和 SandboxID 都相同的并发请求才可合并签发。

### 共享资源与创建者

| 资源 | Native 模式下的行为 |
|---|---|
| Sandbox | 同一 Namespace 内已交付的用户实例可以列出、查询、连接、暂停、恢复、调整、申请凭据、创建快照和删除。包括其他普通 Key、Admin 和 Kubernetes SandboxClaim 交付的实例。继续排除库存、内部构建和失败保留实例 |
| 用户快照 | 同一 Namespace 内可列出、克隆和删除，源 Sandbox 消失后仍按快照自身归属处理。内部休眠及模板构建 Checkpoint 不进入用户快照范围 |
| 卷 | 共享同一 Namespace 内已绑定且有 owner 标记的 PVC 对应的卷。可列出、查询、按名挂载和删除。对已存在的同名受管卷沿用幂等语义，返回原卷且不改写 owner。未绑定或无 owner 的 PVC 不纳入共享 |

独立卷 API 仍受原开关控制。创建卷沿用第 6 片的 `CreateVolume`，容量按 `ByteSize` 传递，StorageClass 由 OpenKruise 在创建时解析。同名卷的幂等判断在该路径内使用授权范围，新卷仍写入实际创建者。

E2B 卷 API 和创建、克隆时的 `volumeMounts` 按名解析均以 PVC 所在 Namespace 为范围。卷 ID 沿用 PV 名。两种模式均保留直接指定 CSI 挂载、请求合并和快照继承规则，不对最终挂载的 PV 新增 API Key 或 Team 鉴权。

因此，即使源 Sandbox 已删除，克隆历史快照仍可能重新挂载其他 Namespace 中 PVC 绑定的 PV。能连接 Sandbox 的成员也能访问该实例已经挂载且运行环境允许访问的数据。

通过 E2B 创建资源时写入实际创建者的 Key ID。B 为 A 的 Sandbox 或 SandboxClaim 实例创建用户快照时，快照 owner 为 B。新增 `CreateCheckpointOptions.User` 输入传递创建者，Checkpoint 的 owner 标签与注解保持一致，来源信息仍指向原实例。C 从该快照克隆时，新 Sandbox 的 owner 为 C。已有资源不回填。

### 配额、存量与回退

创建和克隆 Sandbox 按实际创建 Key 准入和计量。删除获准后，Manager 从同一实例取得原 owner 和配额占用 ID，尝试释放原占用，不能用删除者的配额配置决定是否释放。没有对应占用时不扣其他账目。删除未获准或结果未知时不主动释放。保留既有撤销清理和对账机制。

本次仅 OpenKruise 实现 Native 模式。后端不支持按 Namespace 授权时，显式启用应拒绝启动。服务同一入口的副本须使用一致的模式。升级后默认仍按原规则访问资源，开启后存量同组资源立即共享，包括创建 Key 在升级前已被撤销的资源。撤销使旧凭据失效，不影响其他同组 Key 的访问。

沿用 Sandbox 存储协议和 Redis 账目，不增加资源归属字段或撤销 Key 归属表。关闭 Native 后，新请求恢复默认资源授权，管理 API 的扩展仍生效。已签发的运行时凭据按原生命周期失效。
