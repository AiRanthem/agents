# 工作项 9 上下文

2026-12-07，用户批准[正式设计 v2](spec.md)，采用 Lease 承载一次写入的幂等占用，确认撞名处理、同名重建后的缓存窗口和带删除前提的紧急操作。[决定](decision.md)记录批准来源。用户指定的 `gpt-6.2-astra / xhigh` 子代理在独立上下文审查 v2，结论为 changes-required。待明确同一创建轮次内失败尝试的删除与 404 的边界，以及 `Provisioning` 实例启用流量鉴权时的重试响应。[v2 独立评审](records/design-review-v2.md)绑定已审设计与源码基线。源码实现、集群验证和人工验收均尚未开始。

## 设计依据

- OpenKruise Agents 核查基线为 `e607a483c021fbb2ae4249743f13c07065a0a10f`。原生及 Kruise 路由先检查就绪和鉴权，再由同一创建入口选择模板领取或检查点克隆。SystemKubernetes 已为独立于 Sandbox 后端的系统能力提供 Kubernetes 客户端和缓存。[路由](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/routes.go#L45-L57) · [创建分流](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/create.go#L101-L135) · [系统侧 Kubernetes](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/system_kubernetes.go#L34-L54)
- SDK 把 key 作为请求头提交，快照也走同一个创建入口。上游在创建函数外进行幂等裁决。其官方实现采用 24 小时默认保留期、70 秒请求期限和 5 秒结果保存预算。本项目的 75 秒仅用于解释 Infra 报告的未知结果。[SDK](https://github.com/e2b-dev/E2B/blob/ee355b765ac0e884fbeaa69e4b44f4c7c58ed6b1/packages/python-sdk/e2b/sandbox_sync/sandbox_api.py#L224-L258) · [官方快照文档](https://docs.e2b.dev/sandbox/snapshots) · [上游幂等执行](https://github.com/e2b-dev/infra/blob/6820fbe2cb7a22bc1f44b0cc1743d71828431191/packages/api/internal/middleware/idempotency/executor.go#L66-L124) · [保留期](https://github.com/e2b-dev/infra/blob/6820fbe2cb7a22bc1f44b0cc1743d71828431191/packages/shared/pkg/featureflags/flags.go#L753)
- 现有 Claim 写入绑定后仍有后处理，API 还可能在网络策略创建失败时返回错误。响应转换能读出 Sandbox 的当前属性与 envd token；Gateway JWT 是本次签发的临时值。Clone 对结果不明的 Kubernetes Create 会停止本轮重试。[Claim 绑定](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/lifecycle/claim/engine.go#L324-L357) · [网络策略处理](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/create.go#L217-L234) · [流量令牌](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/infra/interface.go#L264-L275) · [Clone 回归用例](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/infra/sandboxcr/clone_test.go#L1352-L1364)
- 单集群内的记录数取决于保护窗口内新增的不同 key 数与清理积压。每轮正常产生一次记录创建和一次删除。1 万条是讨论时的容量算例，项目尚未验证吞吐上限或承诺默认最大记录数。[ACK 单集群容量限制](https://help.aliyun.com/zh/ack/product-overview/limits)

Qoder 的独立评审 pass 对应 [v1 审查对象](https://github.com/AiRanthem/agents/blob/9037fa77c8fe1add7bb547fc88f6ecadac081abe/workitems/9-e2b-create-idempotency/spec.md)和上述源码基线，[报告](records/design-review.md)保留已审范围及事实。两版共用 E2B 请求入口、Claim/Clone 同步建箱及后处理边界。v2 改变了存储资源、读写和回收权限、同名重建时的响应保证，并增加撞名响应及紧急删除约定。实际部署权限和同步窗口发生率尚待验证。创建源码工作树时按项目约定刷新上游，核对设计适用性。

## 子需求

[91-e2b-create-idempotency-proposal（单独提交 proposal 评审）](../91-e2b-create-idempotency-proposal/context.md) 承接正式设计 v1 的上游文档交付。[文档 PR #1322](https://github.com/openkruise/agents/pull/1322) 关联 Issue #1129，当前 proposal 内容对应 v1。v2 审查后再同步上游文档。
