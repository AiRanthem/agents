# IM 自动唤醒

本项目关联 [OKAWorkspace](main-workspace.md)，管理 IM 消息触发已暂停 Sandbox 恢复的需求。用户要求同时支持 Webhook 和 WebSocket。两项是可独立交付和验收的并列需求，既有 ID 为 `2-feishu-wake-openclaw` 和 `3-websocket-wakeup`。共同的目标映射、授权、恢复及就绪能力可按各自契约复用。见 [业务约束](business-instructions.md) 和 [两种入口的能力边界](../evidence/im-wakeup-paths-and-capabilities.md)。

原工作项 `1-gateway-wakeup-lifecycle` 的需求由 OKA 日常开源开发工作项 `8-e2b-paused-retention` 承接。用户于 2026-12-04 确认原项结项，旧工作树已清理，未提交改动按用户决定丢弃。[原工作项结项记录](https://github.com/AiRanthem/agents/commit/18bd407ad35c28b3a4fe703d19151540874a093d)

[跨平台休眠调查](../evidence/im-platform-sandbox-sleep.md) 记录了排除 Signal 和 iMessage 后的 15 个平台。调查区分协议能力、插件实现和实际部署，覆盖 WebSocket、HTTP Webhook、HTTP 轮询及 IRC 原生 TCP/TLS。
