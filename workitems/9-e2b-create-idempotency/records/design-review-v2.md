# 需求 9 正式设计 v2 独立评审

2026-12-07，独立子代理 `lease_v2_review` 使用 `gpt-6.2-astra / xhigh` 在全新只读会话中审查。审查者未参与任何版本的设计创作。用户明确指定模型和推理深度，并授权本次审查。

**结论为 Changes required。** Lease 可以保证同一轮只有一个请求取得建箱执行权。匹配重试还有两个阻塞问题。

## 阻塞发现

1. **高｜单次内部尝试被删除，无法证明本轮交付的实例已删除。** v2 按 Lease UID 关联 Claim 和 Clone 的绑定或创建结果。源码基线已有测试覆盖一次同步创建尝试先清理 A、再成功交付 B。若重试恰好落在 A 删除与 B 进入索引之间，A 的删除真实存在，但此时返回 404 并提示换 key，可能引导调用方另建 C，B 仍由首次请求交付。该时序发生在同一条 Lease 内。设计需要把 404 的证据绑定到本轮实际交付结果，明确失败尝试已删除、下一次尝试尚不可见时的响应。验收覆盖 A 删除、同 key 重试、B 可见的顺序。[v2 响应约定](https://github.com/AiRanthem/agents/blob/9e8029e8fa57b621b97c880cbcb79dd779e913ff/workitems/9-e2b-create-idempotency/spec.md#L44-L58) · [Clone 回归用例](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/infra/sandboxcr/clone_test.go#L1239-L1259) · [Claim 回归用例](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/infra/sandboxcr/claim_test.go#L2474-L2496)
2. **中｜已可见的 `Provisioning` 实例在开启流量鉴权时尚不满足 JWT 重签条件。** v2 要求可返回的实例得到 201，开启流量鉴权时按既有策略重签。现有 List 和 Describe 包含 `Provisioning`，而重签只接受 `Running` 和 `Paused`。普通冷启动就可能经过这个交叉状态。设计需要确定此时的响应和重签条件，验收覆盖实例就绪后用同一个 key 得到完整 201。[v2 响应表](https://github.com/AiRanthem/agents/blob/9e8029e8fa57b621b97c880cbcb79dd779e913ff/workitems/9-e2b-create-idempotency/spec.md#L48-L58) · [E2B 可见状态](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/sandbox.go#L40-L54) · [Sandbox 状态判定](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/utils/utils.go#L289-L306) · [JWT 重签条件](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/traffic_token.go#L258-L273)

## 非阻塞发现

v2 已约定日志保护 key 原文。实现验收需覆盖 Envoy ext-proc 兼容入口。开启详细日志时，现有代码会在区分控制面与 Sandbox 流量之前记录完整 Header，覆盖 `Idempotency-Key`。该路径适用设计中已有的脱敏要求。[日志级别](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/proxy/ext_proc.go#L41-L45) · [Header 记录位置](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/proxy/ext_proc.go#L98-L110)

## 覆盖与验证

- 核查四个创建入口、就绪与鉴权顺序、团队名和 API key ID、创建参数覆盖、envd token 与 Gateway JWT。`Extensions` 和 `SecurityRulesJSON` 带 `json:"-"`，摘要须按现有设计显式覆盖创建扩展。[路由](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/routes.go#L49-L52) · [别名](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/routes.go#L89-L94) · [请求模型](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/models/sandbox.go#L73-L96)
- 核查同名并发占用、写入结果不明、`AlreadyExists` 后按名读取、原文碰撞、主副本回收和紧急删除。缓存命中仅授予查询权，UID 和版本前提阻止旧删除命令误删新一轮。基线集群级 Lease 权限缺少 `delete`，新增权限可限定在专用命名空间。均匀分布假设下，1 万条完整 SHA‑256 记录的撞名概率复算约为 4.32 × 10⁻⁷⁰。[Kubernetes 删除前提](https://kubernetes.io/docs/reference/kubernetes-api/definitions/preconditions-v1-meta/) · [基线 RBAC](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/config/sandbox-manager/rbac.yaml#L39-L41)
- 保留已获批准的取舍，包括当前状态重建、每轮最多启动一次创建、75 秒未知结果判断、部分后处理完成前的可见性、容量提前回收和 Lease 同名重建后的缓存窗口。E2B 原始响应重放与安全失败后允许同 key 再尝试属于已记录的兼容性差异。[v2 批准记录](https://github.com/AiRanthem/agents/blob/9e8029e8fa57b621b97c880cbcb79dd779e913ff/workitems/9-e2b-create-idempotency/decision.md#L3-L8) · [Issue #1129](https://github.com/openkruise/agents/issues/1129) · [E2B OpenAPI](https://github.com/e2b-dev/E2B/blob/main/spec/openapi.yml#L5084-L5098)

两份文档指纹已从冻结提交复算。审查以源码、既有用例和上游规范的静态核查为依据。Go 测试、SDK 回放、集群实验和缓存窗口发生率均未经本次运行验证。

| 审查对象 | 核验标识 |
| --- | --- |
| 项目候选提交 | `9e8029e8fa57b621b97c880cbcb79dd779e913ff` |
| `requirement.md` SHA-256 | `9b5f7016cc7193a6b50d638be9aab57bdfc01d8973be143cb294f3401896d03f` |
| `spec.md` v2 SHA-256 | `26260325474cf3366ba2e8c832a2f8da1010af30630453b5d63770226c91da4b` |
| Agents 源码基线 | `e607a483c021fbb2ae4249743f13c07065a0a10f` |
