# Native E2B API Key 独立设计复审 v2

2026-12-28，原独立主审 `/root/design_v1` 复审**通过**。评审对象为与本报告同一提交的[需求](../requirement.md)、[设计 v2](../spec.md)和[设计决定](../decision.md)。主会话核对了评审原文与下列源码依据。

复审对照 [v1 评审](design-review-v1.md)、[社区主干](https://github.com/openkruise/agents/tree/9c8aebf400d74a2ed2ffc126935f62e4450852aa)和多 Infra 工作项 11 v41（项目提交 `666b05bc69a959c7c9d6c71ca5b9f3467c5d828a`）。下文第 6 片指从 v41 提取后修订的本地源码树 `374c3fa1c4f43c0f077fdb4512545d936560ab4b`。

## 三个原场景

1. **卷挂载。** [共享范围](../spec.md#共享资源与创建者)限定 E2B 卷 API 和 `volumeMounts` 按名解析。直接 CSI 配置和快照继承保留原行为。即使源实例已删除，克隆仍可能重新挂载其他 Namespace 中 PVC 绑定的 PV。用户明确接受这一边界，不新增 PV 级鉴权。见主干 `pkg/servers/e2b/create.go:359–415`、`pkg/sandbox-manager/infra/sandboxcr/clone.go:138–155,425,701` 和同目录 `clone_test.go:528–540`。
2. **默认与回退。** [资源 API](../spec.md#资源-api)保留原查找范围内凭已知 ID 跨 Key 克隆用户快照的行为，列出和删除仍校验 owner。已绑定且无 owner 的 PVC 可按 ID 查询，不能列出、按名挂载或删除。可沿用原查找路径，无需放宽 `ByUser`。见主干 `pkg/cache/cache.go:385–396,454–461`、`pkg/servers/e2b/volume_test.go:636–675` 和第 6 片 `pkg/sandbox-manager/infra/sandboxcr/volume.go:129–148,183–225`。
3. **管理员目标。** Native 资源操作以明确指定的实际 Namespace 为准，系统 Namespace 和没有活跃 Key 的 Namespace 均可选择。第 6 片的 `NamespaceExists` 在指定 Infra 上区分存在、缺失和读取失败，仅确认存在时执行操作。无需查询 Team 存储记录，Team 和 Key 管理权限保持独立。见第 6 片 `pkg/sandbox-manager/api.go:266–272`、`pkg/sandbox-manager/infra/sandboxcr/infra.go:409–428`。

## 覆盖与限制

v41 的需求、设计和决定与前次评审时一致。复审检查了 Namespace 范围与其他路径的交互，沿用 v1 对双路由、认证和管理权限、Sandbox 交付和生命周期、凭据签发、快照创建者及按原 owner 释放配额的独立检查。未发现新的设计阻塞。

本次只读核对设计、源码和既有测试用例，未运行测试或验证集群。主干 `pkg/servers/e2b/routes.go:192–235` 仍预查 Sandbox 和卷。第 6 片在同文件第 165–192 行移除了预查，实际合入仍是[开发前置条件](../metadata.yaml)。
