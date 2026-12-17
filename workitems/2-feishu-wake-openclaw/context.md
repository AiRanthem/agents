# 当前上下文

- 继续明确飞书来源及企业范围、入口字段与 Secret 读取授权、异步任务的目标实例身份、换绑和轮换策略，以及关闭自动唤醒时新事件和已接收任务的处置。用户要求先解释企业范围、换绑和轮换的背景。见 [配置输入与 Gateway 权限缺口](../../evidence/feishu-webhook-config-and-retry.md) 和 [E2B 入口核验](../../evidence/feishu-e2b-webhook-entry.md)。
- 继续明确首期事件范围、内存容量、满载响应和上游重复事件合并。需核验实际目标应用的标准 HTTP 200 兼容性和验签时间窗，以及 E2B 公网 DNS/HTTPS 可达性。具体安装的唤醒等待覆盖值尚待核对。见 [OpenClaw 接收机制](../../evidence/openclaw-feishu-im-mechanism.md)。
- [首轮审查](records/design-review-20261104.md) 与 [第二轮审查](records/design-review-20261104-r2.md) 分别绑定其原始提交。有限失败处理、Kubernetes 配置责任、关闭入口行为的后续决定晚于第二轮目标，尚待独立复核。完整正式设计尚未形成。
- Gateway 代码与 ACK 编排按两个子任务推进，父项汇总集成验收。现有 90 秒与目标 120 秒终止预算的依据见 [下线核验](../../evidence/ack-gateway-webhook-shutdown.md)。
