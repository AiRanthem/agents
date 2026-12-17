# 当前上下文

- 依赖 [Gateway 代码](../21-webhook-gateway-code/metadata.yaml) 的实际合并交付；启用新 hook 前核验镜像包含匹配的 Pod 内管理接口。
- 仓库入口为 `/Users/sophon/Workspace/OKAWorkspace/ack-components`。目标分支、组件版本、镜像和验收环境尚未选定，尚未创建编排工作树。此前查看的 v0.6.14-release.1、v0.6.14-release.2 和 v0.6.15-release.1 为现状样本，见 [下线核验](../../evidence/ack-gateway-webhook-shutdown.md)。
- [首轮审查](../2-feishu-wake-openclaw/records/design-review-20261104.md) 和 [第二轮审查](../2-feishu-wake-openclaw/records/design-review-20261104-r2.md) 的通过范围为编排语义。前置交付若改变绝对截止、幂等、结果区分或本地访问语义，需复核受影响范围。实际编排与集成验证待完成。
