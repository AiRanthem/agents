# 工作项 A 的设计决定

## 当前决定

2026-12-08，用户在 v1 独立评审后指示“按评审意见修订需求 A 的设计，保留失败沙箱的 404 约定，并修正两项文档表述”。该指令与下述既有 v1 批准共同覆盖[正式设计 v2](spec.md)：除解决评审发现外，不改变其他已批准行为。v2 由 Qoder 在本次修订会话中编写；该会话已成为实质作者，不能独立批准 v2。

- 修复范围限定为状态码。已认领、未标记失败保留但未就绪的沙箱在使用 `liveSandboxStates` 查找的六个接口上返回 409，`POST /sandboxes/{sandboxID}/timeout` 沿用该接口既有的“非 404 一律转 500”规则返回 500。
- 状态分类在 Manager 层：归属校验后，状态拒绝分支中的失败保留对象继续返回 `ErrorBadRequest`；只有未标记失败保留且实际状态为 `provisioning` 时才返回 `ErrorConflict`，其他被拒绝的状态继续返回 `ErrorBadRequest`。HTTP 状态映射留在 API 层，API 既有失败保留标签检查不变。
- 真实不存在、他人拥有、`dead`、`expired`、`creating`、`available`、保留失败和鉴权中间件路由未命中继续返回 404；读取结果不明或 ID 冲突继续返回 500。失败保留且处于 `provisioning` 的对象在 connect 和 timeout 上也保持 404，Delete 继续把其 404 当作成功返回 204。
- 不新增响应字段。响应体保持 `code`、`headers`、`message`、`request_id`，避免 E2B SDK 的 `GuestUnresponsiveException` 误映射。
- 不在服务端等待就绪，不引导 SDK 重试，不调整 `creating` 状态的可见性。409 的说明改用上游实际声明的通用 `Conflict` 响应；默认不重试的表述限定于本设计不带 `Should-Retry` 的 409 响应。

### v1 原始批准

2026-12-08，用户在收到完整设计摘要后回复“批准，按这个设计新建工作项 A-e2b-provisioning-status 并保存设计”。批准对象为正式设计 v1，作者为用户与 Qoder。

## 范围选择的来源

2026-12-08，用户在三个范围选项中选择“只修状态码”。另外两个选项是让 connect/resume 在服务端等待就绪，以及返回 503 或附带 `Should-Retry: true` 引导 SDK 重试。取舍理由记录在[正式设计 v1](spec.md)的备选方案与已知限制中。

## 待确认事项

Issue #296 仍指派给用户。贡献者 PRAteek-singHWY 于 2026-05-08 留言询问能否接手，尚未回复。该事项与设计无关，需要处理时另行授权。
