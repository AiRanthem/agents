# 需求 9 正式设计 v3 独立评审

2026-12-07，评审者 Qoder 在独立只读会话中审查。评审者未参与任何版本的设计创作；v2 的评审者是另一独立子代理 `lease_v2_review`，本次为新的独立评审，按 v3 实际内容重建了全部结论。用户授权本次评审及结果登记。

**结论为 Pass。** 未发现阻塞问题。Lease 占用、交付完成记录和 409／422 规则能够满足已批准的需求；启用交付标记和可见性规则前须先完成 Manager 网络策略编排，设计已将其列为本项前置条件。

## 覆盖与验证

- 复核 v2 两项阻塞发现的处理。失败的内部尝试 A 与成功交付 B 通过完成记录区分：只有 B 在全部后处理成功后追加有身份前提的完成写入，A 即使就绪或保留作诊断也缺少完成记录。写入匹配同一 Sandbox UID 和本次待交付状态，且对象未进入删除。重试在 B 交付前得到 409／422，交付后按 B 重建响应。Provisioning 交叉状态由“已交付且当前确实处于 Running 才在 List 中呈现 `running`”消除；开启流量鉴权时，重试须按现有 Running／Paused 条件取得 Gateway JWT 才返回完整 201。[后处理顺序](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/lifecycle/claim/engine.go#L415-L519) · [Clone 后处理](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/infra/sandboxcr/clone.go#L192-L277) · [失败尝试保留或清理](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/lifecycle/claim/engine.go#L526-L565) · [JWT 签发条件](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/traffic_token.go#L258-L273)
- 核查创建入口。`POST /sandboxes` 与 `POST /v2/sandboxes` 共用 `CreateSandbox`，`RegisterE2BRoute` 同时注册 `/kruise/api` 别名；就绪检查先于鉴权，鉴权先于业务处理。团队名即命名空间，缺失团队信息归入 admin；admin 团队、未携带团队信息的旧凭据及关闭鉴权时的匿名身份（复用 admin key ID）携带 `Idempotency-Key` 时返回 403，与设计一致。[路由](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/routes.go#L42-L94) · [团队解析](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/keys/utils.go#L25-L35) · [命名空间与匿名身份](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/sandbox.go#L106-L113)
- 核查 Lease 语义。Manager 先查 informer，未命中或到期时尝试同名 Create；只有 `AlreadyExists` 后才按名直读，读取失败、对象已回收或字段缺失返回普通 503，确认原文不同才返回撞名专用 503。删除使用 UID 和 `resourceVersion` 前提，从逻辑到期到物理删除之间返回可重试 503。Kubernetes 删除前提支持该用法。1 万条不同二元组的完整 SHA-256 撞名估算复算约为 4.3 × 10⁻⁷⁰，与设计一致。[Kubernetes 删除前提](https://kubernetes.io/docs/reference/kubernetes-api/definitions/preconditions-v1-meta/)
- 核查交付与可见性。完成标记在等待就绪、runtime 初始化、安全令牌、envd 令牌签发和 CSI 挂载之后写入；待交付实例从 List 过滤，Describe 与 Connect 按现有不可见实例口径处理，Connect 此时不改超时；Delete 与内部失败清理沿用现有路径，可匹配待交付资源。[List 过滤](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/list.go#L184-L205) · [Connect](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/pause_resume.go#L288-L345) · [可见状态](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/sandbox.go#L40-L57)
- 核查回收前置。Manager 复用现有 Lease 选主；失去主身份停止发起回收。Config Secret 经 configreload 分发，按对象创建时记录的期限判定，热更新仅作用于新轮次和新交付。[选主](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/leader.go#L124-L171) · [配置分发](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/configreload/controller.go#L73-L131)
- 核查上游兼容差异。上游要求完成请求重放原始状态码和响应体（含错误），以及安全失败后允许同 key 再尝试。设计把这两项列为兼容性差异，保留上游三个 `error_code` 和 `Should-Retry` 语义。Issue #1129 允许阶段性实现，该差异不构成阻塞。[上游 OpenAPI 固定版本](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/spec/openapi.yml#L5263-L5356) · [Issue #1129](https://github.com/openkruise/agents/issues/1129)
- 核查未覆盖例外。无 key 的新交付同样使用待交付期限和完成写入；`neverTimeout` 请求仍受 30 分钟待交付期限约束；进程退出遗留由期限回收覆盖；明确失败保留诊断实例的路径沿用既有 `reserve-failed-sandbox-for` 约定。

## 非阻塞发现与限制

- 启用交付标记和可见性规则以 Manager 网络策略编排为前提。设计已将其列为本项前置条件；实现验收需覆盖策略创建失败时不留完成记录、并清理已创建 Sandbox 的现有路径。
- 本次以源码、既有用例和上游规范的静态核查为依据。Go 测试、SDK 回放、集群实验、缓存窗口发生率和现网时钟偏差均未经本次运行验证。
- 本次评审未取得执行元数据中的模型标识，不声明具体评审模型。

| 审查对象 | 核验标识 |
| --- | --- |
| 项目候选提交 | `4a949da56ecbb1338688fb775f18417215baeded` |
| `requirement.md` SHA-256 | `fb16c9a811132d84cf54d9a50b73a156bd9f4e6cf536ae5ae80641b562ae4ef5` |
| `spec.md` v3 SHA-256 | `37035f2c7b0350060bda552ddffe3d9ab4820220236da3b3cf9b6e258cf97ff1` |
| Agents 源码基线 | `e607a483c021fbb2ae4249743f13c07065a0a10f` |
| E2B OpenAPI 核对版本 | `4811446c551f7d6f860043a3a079d70adb5a0301` |