# Native E2B API Key 独立设计评审 v1

2026-12-28，独立主审 `/root/design_v1`。**需要修改**，两项高优先级、一项中优先级。用户对 v1 的批准保留。以下建议尚未成为设计决定。

评审对象为项目提交 `8667bfac10f9930d632f5e634a9a5fdfce1da5cb` 的[需求](../requirement.md)、[设计 v1](../spec.md)和[设计决定](../decision.md)。依赖为 `sandbox-manager-multi-infra` 提交 `eb1c62f0f842949b83d439d000b1546aa83e856f` 的工作项 11 v41。下文源码行号指向[社区主干](https://github.com/openkruise/agents/tree/9c8aebf400d74a2ed2ffc126935f62e4450852aa)，同时对照了含第 6 片的参考树 `bdf36000bcba01161d7890827a9b28bec768606b`。主会话复核了下列调用路径和既有测试。

## 高 · 新实例实际挂载的卷可能超出 Team 范围

[设计第 48、65–68 行](../spec.md#共享资源与创建者)要求 Native 创建和克隆限定在目标组，明确约束了按名解析的 `volumeMounts`。现有系统还允许直接指定 CSI 卷，克隆也能继承快照里的挂载。

例如管理员在默认模式下为 `foo` 的 Sandbox 挂载系统命名空间的受管卷，创建快照后删除源实例。开启 Native 后，`foo` 的普通 Key 可以列出该快照并克隆。即使请求没有指定卷，克隆仍会恢复挂载配置，可能让新实例重新挂载系统卷。允许成员访问已有实例上挂载的数据，无法决定此次新挂载的权限。

- 管理员的普通来源可跨命名空间选择，卷名按系统命名空间解析。见 `pkg/servers/e2b/sandbox.go:104–110`、`pkg/servers/e2b/create.go:359–375,390–415`、`pkg/sandbox-manager/infra/sandboxcr/create.go:44–69`。
- `pkg/sandbox-manager/infra/sandboxcr/checkpoint_utils.go:26–38,71–87` 保留 CSI 配置，`clone.go:138–155,257–265,425,701` 恢复并执行挂载。`clone_test.go:528–540` 覆盖请求覆盖和快照继承。`pkg/utils/csiutils/storages_provider.go:58–79` 直接按 PV 名解析。

建议保留 CSI 合并顺序，在 Native 创建或克隆时对最终生效的受管卷统一核验目标命名空间、绑定状态和 owner 标记。明确越界时的处理，建议拒绝本次创建，保留同组正常继承。直接 CSI 路径早已存在，本次需解决的是新增 Team 共享后新实例的授权范围。

## 高 · 默认模式无法同时满足统一按创建者授权和原样兼容

[需求](../requirement.md#范围与验收)要求默认部署保留现有权限。[设计第 42–58 行](../spec.md#资源-api)同时规定默认使用严格匹配 owner 的 `ByUser`，列表和按 ID 操作采用同一范围。两种正常调用会得到不同结果。

| 默认模式下的操作 | 主干行为 | 一律按 owner 匹配的结果 |
|---|---|---|
| B 已知同命名空间 A 的普通快照 ID，使用它克隆 | 可克隆，B 不能列出或删除 A 的快照 | 克隆被拒绝 |
| 按 ID 查询本命名空间已绑定、无 owner 的 PVC | 可查到卷信息，不可列出或删除 | 查询变为 404 |

快照来源见 `pkg/sandbox-manager/infra/sandboxcr/create.go:134–150`、`clone.go:295–326`、`pkg/cache/cache.go:385–396,454–461`。对照 `pkg/servers/e2b/list.go:264–268` 和 `pkg/sandbox-manager/infra/sandboxcr/infra.go:379–381`。卷见同目录 `volume.go:122–132,171–195,216–221` 和 `volume_test.go:338–342,522–543`。

建议默认和回退模式保留这两处既有行为，将统一范围要求明确用于 Native。若要收紧默认权限，需明确接受兼容性变化。

## 中 · 管理员选择的目标 Team 缺少统一的有效性判据

[设计第 23–25、46–48、76 行](../spec.md#认证与目标-team)要求管理员显式选择有效 Team。删除最后一把 Key 后，Secret 会移除 Team 索引，MySQL 按名称仍可能查到 Team，两者的 Team 列表都只反映有 Key 的 Team。系统命名空间也可能从未有同名 Key。用存储记录判定有效性，会让管理员管理存量资源的能力取决于存储后端或是否还有活跃 Key。

见 `pkg/servers/e2b/keys/secret.go:315–342,706–740`、`keys/mysql.go:879–926`、`pkg/servers/e2b/volume.go:250–255` 和 `pkg/servers/e2b/template_build.go:208–215`。

建议 Native 资源请求以可信 Infra 中实际存在且可访问的 Namespace 判定目标，允许管理员显式填写系统命名空间名，不依赖活跃 Key。Team 和 Key 管理接口继续按各自权限工作。

## 其余覆盖与限制

审查覆盖两套路由、认证头与管理权限、Sandbox 列表和生命周期、BrowserUse、流量令牌、SandboxClaim 交付、存量与撤销、快照创建者、卷开关、按 Key 计量和回退。除上述问题外，调用者与授权范围分离、以原实例 owner 和占用 ID 释放配额可行。见 `pkg/sandbox-manager/traffic_token.go:78–83,117–123`、`api.go:86–101`、`quota/redis.go:297–317`。对照了 [E2B Projects](https://docs.e2b.dev/projects) 和 [OpenAPI](https://github.com/e2b-dev/E2B/blob/3b5bddd7d9c47439c782a8e32d32eaf6b977c5d4/spec/openapi.yml)，沿用已批准的 Team Name 与自部署管理约定。

实现时沿用工作项 11 的 Namespace 术语。快照列表、克隆、删除均须排除内部 Checkpoint。主干 `pkg/sandbox-manager/infra/types.go:250–255` 尚无 `CreateCheckpointOptions.User`，需要增加该输入并在写入时使用实际创建者，现有标签与注解可继续承载该值。

本次只读审查设计、源码和测试用例，未运行测试或验证集群。主干 `pkg/servers/e2b/routes.go:192–232` 仍预查 Sandbox 和卷。第 6 片的实际合入是独立的开发前置条件。
