# 工作项 9 上下文

2026-12-04，用户批准[正式设计 v1](spec.md)，审批依据见[决定](decision.md)。Qoder 在独立只读会话中完成设计评审，结论为 pass，未发现阻塞问题；用户随后授权登记为可实现状态并提交推送。[评审报告](records/design-review.md)记录实际对象、独立性、核查范围和实现约束。设计正文与版本未变，尚无本项源码工作树、实现、集群验证或人工验收；下一步等待源码实施授权。

## 设计依据

- OpenKruise Agents 核查基线为 `e607a483c021fbb2ae4249743f13c07065a0a10f`。原生及 Kruise 路由先检查就绪和鉴权，再由同一创建入口选择模板领取或检查点克隆。SystemKubernetes 已为独立于 Sandbox 后端的系统能力提供 Kubernetes 客户端和缓存。[路由](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/routes.go#L45-L57) · [创建分流](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/create.go#L101-L135) · [系统侧 Kubernetes](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/system_kubernetes.go#L34-L54)
- SDK 把 key 作为请求头提交，快照也走同一个创建入口。上游在创建函数外进行幂等裁决。其官方实现采用 24 小时默认保留期、70 秒请求期限和 5 秒结果保存预算。本项目的 75 秒仅用于解释 Infra 报告的未知结果。[SDK](https://github.com/e2b-dev/E2B/blob/ee355b765ac0e884fbeaa69e4b44f4c7c58ed6b1/packages/python-sdk/e2b/sandbox_sync/sandbox_api.py#L224-L258) · [官方快照文档](https://docs.e2b.dev/sandbox/snapshots) · [上游幂等执行](https://github.com/e2b-dev/infra/blob/6820fbe2cb7a22bc1f44b0cc1743d71828431191/packages/api/internal/middleware/idempotency/executor.go#L66-L124) · [保留期](https://github.com/e2b-dev/infra/blob/6820fbe2cb7a22bc1f44b0cc1743d71828431191/packages/shared/pkg/featureflags/flags.go#L753)
- 现有 Claim 写入绑定后仍有后处理，API 还可能在网络策略创建失败时返回错误。响应转换能读出 Sandbox 的当前属性与 envd token；Gateway JWT 是本次签发的临时值。Clone 对结果不明的 Kubernetes Create 会停止本轮重试。[Claim 绑定](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/lifecycle/claim/engine.go#L324-L357) · [网络策略处理](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/create.go#L217-L234) · [流量令牌](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/infra/interface.go#L264-L275) · [Clone 回归用例](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/infra/sandboxcr/clone_test.go#L1352-L1364)
- 单集群内的记录数取决于保护窗口内新增的不同 key 数与清理积压。每轮正常产生一次记录创建和一次删除。1 万条是讨论时的容量算例，项目尚未验证吞吐上限或承诺默认最大记录数。[ACK 单集群容量限制](https://help.aliyun.com/zh/ack/product-overview/limits)

本轮评审以批准的正文和上述源码基线为准；未运行实现或集群测试。源码基线变化时须核对设计适用性并复核受影响范围。旧稿可从项目提交 `af39c2a` 恢复。

## 子需求

[91-e2b-create-idempotency-proposal（单独提交 proposal 评审）](../91-e2b-create-idempotency-proposal/context.md) 承接正式设计 v1 的上游文档交付。英文 proposal 已按 `explain-design` 编写并通过独立内容审阅。[文档 PR #1322](https://github.com/openkruise/agents/pull/1322) 已开放，关联 Issue #1129，待上游维护者评审。
