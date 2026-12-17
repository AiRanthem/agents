# 生效的用户决定

- 2026-10-20，会话 `bfa1920e-2676-4e3a-a8d9-70c449134a7b`：确认解决 #1083、#1084、#1085，选择最小修复，批准设计并授权独立评审。设计后续修订见 [spec.md](spec.md) 与批准记录。
- 2026-10-21，会话 `931f200a-68eb-4cb3-b377-5c39587f145a`：Pause 暂禁显式 memory，Snapshot 的 body memory 映射到持久化内容并让扩展头优先，使用 models 解析请求体。会话 `e933eec0-f2b0-46e5-8b79-c2eef79d1b20` 要求 Pause 拒绝首个 JSON 对象之后的尾随内容。
- 2026-10-21，会话 `f6ea19b0-7a10-413d-894f-d6772422bf5d`：本版支持快照 name，格式校验下沉 Infra，Infra 采用中性 Alias，列表以用户可见性选最新者。2026-10-22，会话 `3387366e-d695-4926-9dea-fc31e52a5491` 批准以 owner 为作用域，模板筛选按中性 `GetTemplate()`，从快照恢复的模板身份留待后续。SandboxSet 的 `spec.templateRef` 问题另行跟踪，已按授权创建 [Issue #1102](https://github.com/openkruise/agents/issues/1102)。
- 2026-11-10，会话 `01a1c4bb-498d-7843-8186-cebf503116cf`：用户批准保留旧快照 ID，名称查询选择该 owner 最新可见者，接受最终一致与存储增长。非法名称返回稳定错误并保留内部日志，新游标校验排序方向并兼容旧 token，template 拒绝 tag、去首尾空白、转小写。之后的 v7 游标批准来源见 [metadata.yaml](metadata.yaml)。
