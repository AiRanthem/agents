# 项目业务约束

Webhook 与 WebSocket 是并列需求，各自沿用其获准的范围和兼容约束。共同能力的复用以实际源码交付为准。具体分工和验收义务见 [Webhook 需求](../workitems/2-feishu-wake-openclaw/requirement.md) 和 [WebSocket 需求](../workitems/3-websocket-wakeup/requirement.md)。

Webhook 的正常下线分析采用用户指定的固定 10 秒唤醒假设，核对实际 ack-components 编排和对应 Gateway 镜像源码。设计及实施前置见 [Webhook 决定](../workitems/2-feishu-wake-openclaw/decision.md) 和 [ACK 编排工作项](../workitems/22-webhook-ack-orchestration/requirement.md)。
