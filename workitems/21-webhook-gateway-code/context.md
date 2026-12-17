# 当前上下文

- 本项仍需与父项共同收敛完整 Webhook 契约，待决事项见 [父项上下文](../2-feishu-wake-openclaw/context.md)。原正常下线覆盖、审查目标和结论见 [首轮审查](../2-feishu-wake-openclaw/records/design-review-20261104.md) 与 [第二轮审查](../2-feishu-wake-openclaw/records/design-review-20261104-r2.md)。
- 原始源码入口为 `/Users/sophon/Workspace/OKAWorkspace/agents`，项目本地绑定见 [仓库配置](../../.project/repositories.yaml)。实施前读取原始 AGENTS.md 及内部／外部代码隔离规则。开发基线、分支和工作树尚未选定；[下线核验](../../evidence/ack-gateway-webhook-shutdown.md) 中的镜像源码用于解释现有行为。
- 代码实际合并后，将提交身份、Pod 内管理接口及时间与返回语义交给 [ACK 编排工作项](../22-webhook-ack-orchestration/requirement.md)。启用新 hook 前须核对匹配镜像。
