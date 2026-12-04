# E2B Sandbox 创建幂等

调用方发送创建请求后可能收不到响应。即使第一次已经建好 Sandbox，现有接口仍会在重试时再次建箱。用户要求解决 [Issue #1129](https://github.com/openkruise/agents/issues/1129)，实现 SDK 已经可以发送的可选 `Idempotency-Key`。

覆盖 `POST /v2/sandboxes`、`POST /sandboxes` 及其 Kruise 创建入口。未传 key 的调用保留原有行为。Issue 要求团队范围去重，在保留期内对匹配请求重放首次状态码及响应体，包括错误；参数冲突和执行中返回不同的 409，结果未知返回 422。重试不延长保留期，到期后允许重新创建。跨 API 凭据重放涉及本仓库的 Sandbox 所有权，见[设计草案](spec.md)。

用户确定同团队仅首次 API key ID 可以重放，其他凭据命中时返回 403。带 Header 的请求先查后建，Manager 接受中立的幂等策略，sandboxcr 通过 SandboxClaim、请求参数摘要和 TTL 实现去重。用户提出一项本地差异：原 Sandbox 已确认删除时，保护期内的匹配重试返回 404 并说明 key 仍受保护。设计还需明确其他结果的重放及同一路由上的检查点创建。

本次交付为需求登记与设计探讨。源码交付、独立评审和人工验收尚未发生。
